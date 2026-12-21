from abc import ABC, abstractmethod
from collections.abc import Iterator

from media_manager.indexer.schemas import IndexerQueryResult
from media_manager.movies.schemas import Movie
from media_manager.tv.schemas import Show


class GenericIndexer(ABC):
    name: str

    def __init__(self, name: str) -> None:
        self.name = name

    @abstractmethod
    def search(self, query: str, is_tv: bool) -> list[IndexerQueryResult]:
        """
        Sends a search request to the Indexer and returns the results.

        :param query: A string representing the search query.
        :param is_tv: A boolean indicating whether the search is for TV shows (True) or movies (False).
        :return: A list of IndexerQueryResult objects representing the search results.
        """
        raise NotImplementedError()

    @abstractmethod
    def search_season(
        self, query: str, show: Show, season_number: int
    ) -> list[IndexerQueryResult]:
        """
        Sends a search request to the Indexer for a specific season and returns the results.

        :param query: A string representing the search query, used as a fallback for indexers that don't support TMDB/IMDB ID-based search.
        :param show: The show to search for.
        :param season_number: The season number to search for.
        :return: A list of IndexerQueryResult objects representing the search results.
        """
        raise NotImplementedError()

    @abstractmethod
    def search_movie(self, query: str, movie: Movie) -> list[IndexerQueryResult]:
        """
        Sends a search request to the Indexer for a specific movie and returns the results.

        :param movie: The movie to search for.
        :param query: A string representing the search query, used as a fallback for indexers that don't support TMDB/IMDB ID-based search.
        :return: A list of IndexerQueryResult objects representing the search results.
        """
        raise NotImplementedError()

    def search_stream(
        self, query: str, is_tv: bool
    ) -> Iterator[list[IndexerQueryResult]]:
        """
        Yield search results in batches as they become available.

        Indexers that can report results incrementally should override this;
        the default waits for the regular search and yields one batch.
        """
        yield self.search(query=query, is_tv=is_tv)

    def search_season_stream(
        self, query: str, show: Show, season_number: int
    ) -> Iterator[list[IndexerQueryResult]]:
        """
        Yield season search results in batches as they become available.
        """
        yield self.search_season(query=query, show=show, season_number=season_number)

    def search_movie_stream(
        self, query: str, movie: Movie
    ) -> Iterator[list[IndexerQueryResult]]:
        """
        Yield movie search results in batches as they become available.
        """
        yield self.search_movie(query=query, movie=movie)
