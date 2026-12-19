import logging

from media_manager.common.service import BaseMetadataService
from media_manager.metadataProvider.abstract_metadata_provider import (
    AbstractMetadataProvider,
)
from media_manager.metadataProvider.schemas import MetaDataProviderSearchResult
from media_manager.metadataProvider.tmdb import TmdbMetadataProvider
from media_manager.metadataProvider.tvdb import TvdbMetadataProvider
from media_manager.movies.repository import MovieRepository
from media_manager.movies.schemas import Movie

log = logging.getLogger(__name__)


class MovieMetadataService(BaseMetadataService[Movie, Movie]):
    def __init__(self, movie_repository: MovieRepository) -> None:
        super().__init__(repository=movie_repository)
        self.movie_repository = movie_repository

    async def add_movie(
        self,
        external_id: int,
        metadata_provider: AbstractMetadataProvider,
        language: str | None = None,
    ) -> Movie:
        return await self.add_media_base(
            external_id=external_id,
            metadata_provider=metadata_provider,
            get_metadata_func=metadata_provider.get_movie_metadata,
            save_func=self.movie_repository.save_movie,
            download_poster_func=metadata_provider.download_movie_poster_image,
            language=language,
        )

    async def search_for_movie(
        self,
        query: str,
        metadata_provider: AbstractMetadataProvider,
        language: str | None = None,
    ) -> list[MetaDataProviderSearchResult]:
        return await self.search_for_media_base(
            query=query,
            metadata_provider=metadata_provider,
            search_func=metadata_provider.search_movie,
            get_by_external_id_func=self.movie_repository.get_movie_by_external_id,
            language=language,
        )

    async def get_popular_movies(
        self,
        metadata_provider: AbstractMetadataProvider,
        language: str | None = None,
    ) -> list[MetaDataProviderSearchResult]:
        return await self.get_popular_media_base(
            metadata_provider=metadata_provider,
            search_func=metadata_provider.search_movie,
            language=language,
        )

    async def update_movie_metadata(
        self,
        db_movie: Movie,
        metadata_provider: AbstractMetadataProvider,
        language: str | None = None,
    ) -> Movie | None:
        """
        Updates the metadata of a movie.

        English is always kept as the base language. Any additional requested
        language is stored alongside it in ``metadata_translations`` so that
        switching the UI language can use the stored data without refetching.
        """
        log.debug(f"Found movie: {db_movie.name} for metadata update.")
        supports_translations = getattr(
            metadata_provider, "supports_localized_metadata", False
        )
        existing_translations = self._serialize_translations(
            db_movie.metadata_translations
        )

        if language:
            target_languages = [language]
            if supports_translations and not existing_translations and language != "en":
                # Backfill the English base translation for legacy records too.
                target_languages = ["en", language]
        else:
            target_languages = list(existing_translations.keys()) or ["en"]

        if not supports_translations:
            target_languages = ["en"]
        target_languages = list(dict.fromkeys(target_languages))

        merged_translations = dict(existing_translations)
        fresh_english: Movie | None = None

        for target_language in target_languages:
            fresh_movie_data = await metadata_provider.get_movie_metadata(
                movie_id=db_movie.external_id,
                language=target_language,
            )
            if not fresh_movie_data:
                log.warning(
                    f"Could not fetch fresh metadata for movie: {db_movie.name}"
                )
                if language:
                    return None
                continue

            poster_source = fresh_movie_data.model_copy(update={"id": db_movie.id})
            poster_downloaded = await metadata_provider.download_movie_poster_image(
                movie=poster_source, language=target_language
            )
            merged_translations[target_language] = {
                "name": fresh_movie_data.name,
                "overview": fresh_movie_data.overview,
                "year": fresh_movie_data.year,
                "has_poster": bool(poster_downloaded),
            }
            if target_language == "en":
                fresh_english = fresh_movie_data

        if not merged_translations:
            return None

        english_translation = merged_translations.get("en")
        await self.movie_repository.update_movie_attributes(
            movie_id=db_movie.id,
            name=english_translation["name"] if english_translation else None,
            overview=english_translation["overview"] if english_translation else None,
            year=english_translation["year"] if english_translation else None,
            imdb_id=fresh_english.imdb_id if fresh_english else None,
            metadata_language="en",
            metadata_translations=merged_translations,
        )
        return await self.movie_repository.get_movie_by_id(db_movie.id)

    async def update_all_metadata(self) -> None:
        await self.update_all_metadata_base(
            get_all_to_update_func=self.movie_repository.get_movies,
            update_single_func=self.update_movie_metadata,
            tmdb_provider_class=TmdbMetadataProvider,
            tvdb_provider_class=TvdbMetadataProvider,
            media_type_name="movie",
        )
