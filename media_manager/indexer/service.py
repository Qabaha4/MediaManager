import asyncio
import logging
import threading
from collections.abc import AsyncIterator, Callable, Iterator

from media_manager.config import MediaManagerConfig
from media_manager.indexer.indexers.generic import GenericIndexer
from media_manager.indexer.indexers.jackett import Jackett
from media_manager.indexer.indexers.prowlarr import Prowlarr
from media_manager.indexer.repository import IndexerRepository
from media_manager.indexer.schemas import IndexerQueryResult, IndexerQueryResultId
from media_manager.movies.schemas import Movie
from media_manager.torrent.utils import remove_special_chars_and_parentheses
from media_manager.tv.schemas import Show

log = logging.getLogger(__name__)

IndexerIteratorFactory = Callable[[GenericIndexer], Iterator[list[IndexerQueryResult]]]

# Never let a streaming search hang forever on a slow or unreachable indexer:
# once the deadline passes, finish the HTTP stream with the results we have.
_STREAM_DEADLINE_SECONDS = 5.0


class IndexerService:
    def __init__(self, indexer_repository: IndexerRepository) -> None:
        config = MediaManagerConfig()
        self.repository = indexer_repository
        self.indexers: list[GenericIndexer] = []

        if config.indexers.prowlarr.enabled:
            self.indexers.append(Prowlarr())
        if config.indexers.jackett.enabled:
            self.indexers.append(Jackett())

    async def get_result(self, result_id: IndexerQueryResultId) -> IndexerQueryResult:
        return await self.repository.get_result(result_id=result_id)

    async def _stream_from_indexers(
        self, iterator_factory: IndexerIteratorFactory
    ) -> AsyncIterator[list[IndexerQueryResult]]:
        """
        Run each indexer in its own thread and yield batches as they complete,
        so fast indexers are shown while slower ones are still searching.
        """
        if not self.indexers:
            return

        loop = asyncio.get_running_loop()
        queue: asyncio.Queue[tuple[str, list[IndexerQueryResult] | None]] = (
            asyncio.Queue()
        )
        stop_event = threading.Event()

        def enqueue(item: tuple[str, list[IndexerQueryResult] | None]) -> None:
            try:
                loop.call_soon_threadsafe(queue.put_nowait, item)
            except RuntimeError:
                # The request finished and its event loop is gone.
                pass

        def worker(indexer: GenericIndexer) -> None:
            iterator: Iterator[list[IndexerQueryResult]] | None = None
            try:
                iterator = iterator_factory(indexer)
                for batch in iterator:
                    if stop_event.is_set():
                        break
                    if batch:
                        enqueue(("batch", batch))
            except Exception:
                log.exception(
                    f"Indexer {indexer.__class__.__name__} failed during streaming search"
                )
            finally:
                close = getattr(iterator, "close", None)
                if callable(close):
                    try:
                        close()
                    except Exception:
                        log.exception("Closing indexer iterator failed")
                enqueue(("done", None))

        threads = [
            threading.Thread(target=worker, args=(indexer,), daemon=True)
            for indexer in self.indexers
        ]
        for thread in threads:
            thread.start()

        remaining = len(threads)
        deadline = asyncio.get_running_loop().time() + _STREAM_DEADLINE_SECONDS
        try:
            while remaining > 0:
                timeout = deadline - asyncio.get_running_loop().time()
                if timeout <= 0:
                    log.warning(
                        "Streaming search exceeded %.0fs deadline; finishing with partial results",
                        _STREAM_DEADLINE_SECONDS,
                    )
                    break
                try:
                    kind, payload = await asyncio.wait_for(queue.get(), timeout=timeout)
                except TimeoutError:
                    log.warning(
                        "Streaming search exceeded %.0fs deadline; finishing with partial results",
                        _STREAM_DEADLINE_SECONDS,
                    )
                    break
                if kind == "done":
                    remaining -= 1
                elif payload:
                    yield payload
        finally:
            stop_event.set()

    async def _stream_and_save(
        self, iterator_factory: IndexerIteratorFactory
    ) -> AsyncIterator[list[IndexerQueryResult]]:
        async for batch in self._stream_from_indexers(iterator_factory):
            try:
                await self.repository.save_results(batch)
            except Exception:
                log.exception("Failed to save indexer search results")
            yield batch

    async def search_stream(
        self, query: str, is_tv: bool
    ) -> AsyncIterator[list[IndexerQueryResult]]:
        """
        Stream search results for results using the indexers based on a query.
        """
        log.debug(f"Searching for: {query}")
        async for batch in self._stream_and_save(
            lambda indexer: indexer.search_stream(query, is_tv=is_tv)
        ):
            yield batch

    async def search(self, query: str, is_tv: bool) -> list[IndexerQueryResult]:
        """
        Search for results using the indexers based on a query.

        :param is_tv: Whether the search is for TV shows or movies.
        :param query: The search query, is used as a fallback in case indexers don't support e.g. TMDB ID based search.
        :return: A list of search results.
        """
        results: list[IndexerQueryResult] = []
        async for batch in self.search_stream(query=query, is_tv=is_tv):
            results.extend(batch)
        return results

    async def search_movie_stream(
        self, movie: Movie
    ) -> AsyncIterator[list[IndexerQueryResult]]:
        query = f"{movie.name} {movie.year}"
        query = remove_special_chars_and_parentheses(query)
        async for batch in self._stream_and_save(
            lambda indexer: indexer.search_movie_stream(query=query, movie=movie)
        ):
            yield batch

    async def search_movie(self, movie: Movie) -> list[IndexerQueryResult]:
        results: list[IndexerQueryResult] = []
        async for batch in self.search_movie_stream(movie=movie):
            results.extend(batch)
        return results

    async def search_season_stream(
        self, show: Show, season_number: int
    ) -> AsyncIterator[list[IndexerQueryResult]]:
        query = f"{show.name} {show.year} S{season_number:02d}"
        query = remove_special_chars_and_parentheses(query)
        async for batch in self._stream_and_save(
            lambda indexer: indexer.search_season_stream(
                query=query, show=show, season_number=season_number
            )
        ):
            yield batch

    async def search_season(
        self, show: Show, season_number: int
    ) -> list[IndexerQueryResult]:
        results: list[IndexerQueryResult] = []
        async for batch in self.search_season_stream(
            show=show, season_number=season_number
        ):
            results.extend(batch)
        return results
