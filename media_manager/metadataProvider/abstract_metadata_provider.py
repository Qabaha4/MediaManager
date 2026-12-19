import logging
from abc import ABC, abstractmethod

from media_manager.config import MediaManagerConfig
from media_manager.metadataProvider.schemas import MetaDataProviderSearchResult
from media_manager.movies.schemas import Movie
from media_manager.tv.schemas import Show

log = logging.getLogger(__name__)


class AbstractMetadataProvider(ABC):
    storage_path = MediaManagerConfig().misc.image_directory
    supports_localized_metadata: bool = False

    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    async def get_show_metadata(
        self, show_id: int, language: str | None = None
    ) -> Show:
        raise NotImplementedError()

    @abstractmethod
    async def get_movie_metadata(
        self, movie_id: int, language: str | None = None
    ) -> Movie:
        raise NotImplementedError()

    @abstractmethod
    async def search_show(
        self, query: str | None = None, language: str | None = None
    ) -> list[MetaDataProviderSearchResult]:
        raise NotImplementedError()

    @abstractmethod
    async def search_movie(
        self, query: str | None = None, language: str | None = None
    ) -> list[MetaDataProviderSearchResult]:
        raise NotImplementedError()

    @abstractmethod
    async def download_show_poster_image(
        self, show: Show, language: str | None = None
    ) -> bool:
        """
        Downloads the poster image for a show.
        :param show: The show to download the poster image for.
        :param language: Optional language code for the localized poster.
        :return: True if the image was downloaded successfully, False otherwise.
        """
        raise NotImplementedError()

    @abstractmethod
    async def download_movie_poster_image(
        self, movie: Movie, language: str | None = None
    ) -> bool:
        """
        Downloads the poster image for a movie.
        :param movie: The movie to download the poster image for.
        :param language: Optional language code for the localized poster.
        :return: True if the image was downloaded successfully, False otherwise.
        """
        raise NotImplementedError()
