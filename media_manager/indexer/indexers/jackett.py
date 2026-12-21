import concurrent
import concurrent.futures
import logging
import threading
import time
import xml.etree.ElementTree as ET
from collections.abc import Iterator
from concurrent.futures.thread import ThreadPoolExecutor
from dataclasses import dataclass

import requests

from media_manager.config import MediaManagerConfig
from media_manager.indexer.indexers.generic import GenericIndexer
from media_manager.indexer.indexers.torznab_mixin import TorznabMixin
from media_manager.indexer.schemas import IndexerQueryResult
from media_manager.movies.schemas import Movie
from media_manager.tv.schemas import Show

log = logging.getLogger(__name__)

_CAPABILITIES_CACHE_TTL_SECONDS = 3600
_CONFIGURED_INDEXERS_CACHE_TTL_SECONDS = 300
_capabilities_cache: dict[tuple[str, str, str], tuple[float, "IndexerInfo"]] = {}
_configured_indexers_cache: dict[tuple[str, str], tuple[float, list[str]]] = {}
_cache_lock = threading.Lock()
_CONNECT_TIMEOUT_SECONDS = 5.0


@dataclass
class IndexerInfo:
    supports_tv_search: bool
    supports_tv_search_tmdb: bool
    supports_tv_search_imdb: bool
    supports_tv_search_tvdb: bool
    supports_tv_search_season: bool
    supports_tv_search_episode: bool

    supports_movie_search: bool
    supports_movie_search_tmdb: bool
    supports_movie_search_imdb: bool
    supports_movie_search_tvdb: bool


def _parse_capabilities(
    tv_search: ET.Element | None, movie_search: ET.Element | None
) -> IndexerInfo:
    tv_search_available = (
        tv_search is not None and tv_search.attrib.get("available") == "yes"
    )
    movie_search_available = (
        movie_search is not None and movie_search.attrib.get("available") == "yes"
    )
    tv_search_capabilities = (
        tv_search.attrib.get("supportedParams", "").split(",")
        if tv_search_available and tv_search is not None
        else []
    )
    movie_search_capabilities = (
        movie_search.attrib.get("supportedParams", "").split(",")
        if movie_search_available and movie_search is not None
        else []
    )

    return IndexerInfo(
        supports_tv_search=tv_search_available,
        supports_tv_search_imdb="imdbid" in tv_search_capabilities,
        supports_tv_search_tmdb="tmdbid" in tv_search_capabilities,
        supports_tv_search_tvdb="tvdbid" in tv_search_capabilities,
        supports_tv_search_season="season" in tv_search_capabilities,
        supports_tv_search_episode="ep" in tv_search_capabilities,
        supports_movie_search=movie_search_available,
        supports_movie_search_imdb="imdbid" in movie_search_capabilities,
        supports_movie_search_tmdb="tmdbid" in movie_search_capabilities,
        supports_movie_search_tvdb="tvdbid" in movie_search_capabilities,
    )


class Jackett(GenericIndexer, TorznabMixin):
    def __init__(self) -> None:
        """
        A subclass of GenericIndexer for interacting with the Jacket API.

        """
        super().__init__(name="jackett")
        config = MediaManagerConfig().indexers.jackett
        self.api_key = config.api_key
        self.url = config.url
        self.indexers = config.indexers
        self.timeout_seconds = config.timeout_seconds

    def search_stream(
        self, query: str, is_tv: bool
    ) -> Iterator[list[IndexerQueryResult]]:
        log.debug("Searching for " + query)
        params = {"q": query, "t": "tvsearch" if is_tv else "movie"}
        yield from self.__search_jackett_stream(params)

    def search(self, query: str, is_tv: bool) -> list[IndexerQueryResult]:
        log.debug("Searching for " + query)
        params = {"q": query, "t": "tvsearch" if is_tv else "movie"}
        return self.__search_jackett(params)

    def __search_jackett(self, params: dict) -> list[IndexerQueryResult]:
        responses: list[IndexerQueryResult] = []
        for batch in self.__search_jackett_stream(params):
            responses.extend(batch)
        return responses

    def __search_jackett_stream(
        self, params: dict
    ) -> Iterator[list[IndexerQueryResult]]:
        session = requests.Session()
        executor: ThreadPoolExecutor | None = None
        try:
            indexers = self.__resolve_indexers(session)
            if not indexers:
                return

            executor = ThreadPoolExecutor(max_workers=min(len(indexers), 16))
            futures = [
                executor.submit(self.get_torrents_by_indexer, indexer, params, session)
                for indexer in indexers
            ]

            for future in concurrent.futures.as_completed(futures):
                try:
                    result = future.result()
                except Exception:
                    log.exception("Searching failed")
                    continue
                if result:
                    yield result
        finally:
            if executor is not None:
                executor.shutdown(wait=False, cancel_futures=True)
            session.close()

    def __resolve_indexers(self, session: requests.Session) -> list[str]:
        configured = [indexer for indexer in self.indexers if indexer]
        if "all" not in configured:
            return configured

        resolved = [indexer for indexer in configured if indexer != "all"]
        for indexer in self.__discover_configured_indexers(session):
            if indexer not in resolved:
                resolved.append(indexer)
        # Fall back to the aggregate "all" indexer if discovery fails.
        return resolved or ["all"]

    def __discover_configured_indexers(self, session: requests.Session) -> list[str]:
        """
        Expand Jackett's aggregate "all" indexer into the individual configured
        indexers so results can be streamed as each one finishes.

        Capabilities returned by this endpoint are cached as well, avoiding a
        separate t=caps request per indexer on every search.
        """
        cache_key = (self.url, self.api_key)
        now = time.monotonic()
        with _cache_lock:
            cached = _configured_indexers_cache.get(cache_key)
            if (
                cached is not None
                and now - cached[0] < _CONFIGURED_INDEXERS_CACHE_TTL_SECONDS
            ):
                return list(cached[1])

        url = f"{self.url}/api/v2.0/indexers/all/results/torznab/api"
        indexers: list[str] = []
        try:
            response = session.get(
                url,
                params={
                    "apikey": self.api_key,
                    "t": "indexers",
                    "configured": "true",
                },
                timeout=(
                    min(_CONNECT_TIMEOUT_SECONDS, self.timeout_seconds),
                    min(self.timeout_seconds, 15),
                ),
            )
            if response.status_code != 200:
                log.warning(
                    "Cannot enumerate configured Jackett indexers, status code %s",
                    response.status_code,
                )
                return []
            xml_tree = ET.fromstring(response.text)  # noqa: S314  # trusted user controlled source
            elements = xml_tree.findall("indexer") or xml_tree.findall(".//indexer")
            for element in elements:
                indexer_id = element.attrib.get("id")
                configured = element.attrib.get("configured", "true").lower()
                if not indexer_id or configured not in {"true", "yes", "1"}:
                    continue
                indexers.append(indexer_id)
                caps = element.find("caps")
                if caps is not None:
                    tv_search = caps.find(".//tv-search")
                    movie_search = caps.find(".//movie-search")
                    if tv_search is not None or movie_search is not None:
                        info = _parse_capabilities(tv_search, movie_search)
                        with _cache_lock:
                            _capabilities_cache[
                                (self.url, self.api_key, indexer_id)
                            ] = (
                                time.monotonic(),
                                info,
                            )
        except Exception:
            log.warning(
                "Could not enumerate configured Jackett indexers; falling back to 'all'",
                exc_info=True,
            )
            return []

        if indexers:
            with _cache_lock:
                _configured_indexers_cache[cache_key] = (
                    time.monotonic(),
                    list(indexers),
                )
        return indexers

    def __get_search_capabilities(
        self, indexer: str, session: requests.Session
    ) -> IndexerInfo:
        cache_key = (self.url, self.api_key, indexer)
        now = time.monotonic()
        with _cache_lock:
            cached = _capabilities_cache.get(cache_key)
            if cached is not None and now - cached[0] < _CAPABILITIES_CACHE_TTL_SECONDS:
                return cached[1]

        url = (
            self.url
            + f"/api/v2.0/indexers/{indexer}/results/torznab/api?apikey={self.api_key}&t=caps"
        )
        response = session.get(
            url,
            timeout=(
                min(_CONNECT_TIMEOUT_SECONDS, self.timeout_seconds),
                self.timeout_seconds,
            ),
        )
        if response.status_code != 200:
            msg = f"Cannot get search capabilities for Indexer {indexer}"
            log.error(msg)
            raise RuntimeError(msg)

        xml = response.text
        xml_tree = ET.fromstring(xml)  # noqa: S314  # trusted source, since it is user controlled
        tv_search = xml_tree.find(".//tv-search")
        movie_search = xml_tree.find(".//movie-search")
        if tv_search is not None:
            log.debug(tv_search.attrib)
        if movie_search is not None:
            log.debug(movie_search.attrib)

        info = _parse_capabilities(tv_search, movie_search)
        with _cache_lock:
            _capabilities_cache[cache_key] = (time.monotonic(), info)
        return info

    def __get_optimal_query_parameters(
        self, indexer: str, session: requests.Session, params: dict
    ) -> dict[str, str]:
        query_params = {"apikey": self.api_key, "t": params["t"]}

        # Jackett's aggregate "all" indexer narrows the queried indexers down
        # to those that support every supplied identifier parameter. Passing
        # e.g. imdbid/tmdbid therefore silently drops every configured indexer
        # that only understands free-text queries (the typical case for
        # public trackers). Always search "all" by text instead.
        if indexer == "all":
            query_params["q"] = params["q"]
            if "season" in params:
                query_params["season"] = params["season"]
            if "ep" in params:
                query_params["ep"] = params["ep"]
            return query_params

        search_capabilities = self.__get_search_capabilities(
            indexer=indexer, session=session
        )
        if params["t"] == "tvsearch":
            if not search_capabilities.supports_tv_search:
                msg = f"Indexer {indexer} does not support TV search"
                raise RuntimeError(msg)
            if search_capabilities.supports_tv_search_season and "season" in params:
                query_params["season"] = params["season"]
            if search_capabilities.supports_tv_search_episode and "ep" in params:
                query_params["ep"] = params["ep"]
            if search_capabilities.supports_tv_search_imdb and "imdbid" in params:
                query_params["imdbid"] = params["imdbid"]
            elif search_capabilities.supports_tv_search_tvdb and "tvdbid" in params:
                query_params["tvdbid"] = params["tvdbid"]
            elif search_capabilities.supports_tv_search_tmdb and "tmdbid" in params:
                query_params["tmdbid"] = params["tmdbid"]
            else:
                query_params["q"] = params["q"]
        if params["t"] == "movie":
            if not search_capabilities.supports_movie_search:
                msg = f"Indexer {indexer} does not support Movie search"
                raise RuntimeError(msg)
            if search_capabilities.supports_movie_search_imdb and "imdbid" in params:
                query_params["imdbid"] = params["imdbid"]
            elif search_capabilities.supports_movie_search_tvdb and "tvdbid" in params:
                query_params["tvdbid"] = params["tvdbid"]
            elif search_capabilities.supports_movie_search_tmdb and "tmdbid" in params:
                query_params["tmdbid"] = params["tmdbid"]
            else:
                query_params["q"] = params["q"]
        return query_params

    def get_torrents_by_indexer(
        self, indexer: str, params: dict, session: requests.Session
    ) -> list[IndexerQueryResult]:
        url = f"{self.url}/api/v2.0/indexers/{indexer}/results/torznab/api"
        query_params = self.__get_optimal_query_parameters(
            indexer=indexer, session=session, params=params
        )
        response = session.get(
            url,
            timeout=(
                min(_CONNECT_TIMEOUT_SECONDS, self.timeout_seconds),
                self.timeout_seconds,
            ),
            params=query_params,
        )
        log.debug(f"Indexer {indexer} url: {response.url}")

        if response.status_code != 200:
            log.error(
                f"Jacket error with indexer {indexer}, error: {response.status_code}"
            )
            return []

        results = self.process_search_result(response.content)

        log.info(f"Indexer {indexer} returned {len(results)} results")
        return results

    def search_season_stream(
        self, query: str, show: Show, season_number: int
    ) -> Iterator[list[IndexerQueryResult]]:
        log.debug(f"Searching for season {season_number} of show {show.name}")
        params = {
            "t": "tvsearch",
            "season": season_number,
            "q": query,
        }
        if show.imdb_id:
            params["imdbid"] = show.imdb_id
        params[show.metadata_provider + "id"] = show.external_id
        yield from self.__search_jackett_stream(params=params)

    def search_season(
        self, query: str, show: Show, season_number: int
    ) -> list[IndexerQueryResult]:
        return [
            result
            for batch in self.search_season_stream(
                query=query, show=show, season_number=season_number
            )
            for result in batch
        ]

    def search_movie_stream(
        self, query: str, movie: Movie
    ) -> Iterator[list[IndexerQueryResult]]:
        log.debug(f"Searching for movie {movie.name}")
        params = {
            "t": "movie",
            "q": query,
        }
        if movie.imdb_id:
            params["imdbid"] = movie.imdb_id
        params[movie.metadata_provider + "id"] = movie.external_id
        yield from self.__search_jackett_stream(params=params)

    def search_movie(self, query: str, movie: Movie) -> list[IndexerQueryResult]:
        return [
            result
            for batch in self.search_movie_stream(query=query, movie=movie)
            for result in batch
        ]
