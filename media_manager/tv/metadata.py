import logging

from media_manager.common.service import BaseMetadataService
from media_manager.metadataProvider.abstract_metadata_provider import (
    AbstractMetadataProvider,
)
from media_manager.metadataProvider.schemas import MetaDataProviderSearchResult
from media_manager.metadataProvider.tmdb import TmdbMetadataProvider
from media_manager.metadataProvider.tvdb import TvdbMetadataProvider
from media_manager.tv.repository import TvRepository
from media_manager.tv.schemas import (
    Episode,
    EpisodeId,
    EpisodeTranslation,
    Season,
    SeasonId,
    SeasonTranslation,
    Show,
)

log = logging.getLogger(__name__)


class TvMetadataService(BaseMetadataService[Show, Show]):
    def __init__(self, tv_repository: TvRepository) -> None:
        super().__init__(repository=tv_repository)
        self.tv_repository = tv_repository

    async def add_show(
        self,
        external_id: int,
        metadata_provider: AbstractMetadataProvider,
        language: str | None = None,
    ) -> Show:
        return await self.add_media_base(
            external_id=external_id,
            metadata_provider=metadata_provider,
            get_metadata_func=metadata_provider.get_show_metadata,
            save_func=self.tv_repository.save_show,
            download_poster_func=metadata_provider.download_show_poster_image,
            language=language,
        )

    def _apply_related_translations(
        self, media: Show, fetched: dict[str, Show]
    ) -> None:
        for season in media.seasons:
            season_translations: dict[str, SeasonTranslation] = {}
            episode_translations: dict[int, dict[str, EpisodeTranslation]] = {}
            for language, localized_show in fetched.items():
                localized_season = next(
                    (
                        candidate
                        for candidate in localized_show.seasons
                        if candidate.external_id == season.external_id
                    ),
                    None,
                )
                if localized_season is None:
                    continue
                season_translations[language] = SeasonTranslation(
                    name=localized_season.name,
                    overview=localized_season.overview,
                )
                localized_episodes = {
                    episode.external_id: episode
                    for episode in localized_season.episodes
                }
                for episode in season.episodes:
                    localized_episode = localized_episodes.get(episode.external_id)
                    if localized_episode is None:
                        continue
                    episode_translations.setdefault(episode.external_id, {})[
                        language
                    ] = EpisodeTranslation(
                        title=localized_episode.title,
                        overview=localized_episode.overview,
                    )
            season.metadata_translations = season_translations
            for episode in season.episodes:
                episode.metadata_translations = episode_translations.get(
                    episode.external_id, {}
                )

    @staticmethod
    def _collect_related_translations(
        fetched_shows: dict[str, Show],
    ) -> tuple[dict[int, dict[str, dict]], dict[int, dict[str, dict]]]:
        season_updates: dict[int, dict[str, dict]] = {}
        episode_updates: dict[int, dict[str, dict]] = {}
        for language, fetched_show in fetched_shows.items():
            for season in fetched_show.seasons:
                season_updates.setdefault(season.external_id, {})[language] = {
                    "name": season.name,
                    "overview": season.overview,
                }
                for episode in season.episodes:
                    episode_updates.setdefault(episode.external_id, {})[language] = {
                        "title": episode.title,
                        "overview": episode.overview,
                    }
        return season_updates, episode_updates

    async def search_for_show(
        self,
        query: str,
        metadata_provider: AbstractMetadataProvider,
        language: str | None = None,
    ) -> list[MetaDataProviderSearchResult]:
        return await self.search_for_media_base(
            query=query,
            metadata_provider=metadata_provider,
            search_func=metadata_provider.search_show,
            get_by_external_id_func=self.tv_repository.get_show_by_external_id,
            language=language,
        )

    async def get_popular_shows(
        self,
        metadata_provider: AbstractMetadataProvider,
        language: str | None = None,
    ) -> list[MetaDataProviderSearchResult]:
        return await self.get_popular_media_base(
            metadata_provider=metadata_provider,
            search_func=metadata_provider.search_show,
            language=language,
        )

    async def update_show_metadata(
        self,
        db_show: Show,
        metadata_provider: AbstractMetadataProvider,
        language: str | None = None,
    ) -> Show | None:
        """
        Updates the metadata of a show.

        English is always kept as the base language for the show, its seasons
        and its episodes. Additional languages are stored in
        ``metadata_translations`` on each record and merged with existing
        translations so nothing gets overwritten.
        """
        log.debug(f"Found show: {db_show.name} for metadata update.")
        supports_translations = getattr(
            metadata_provider, "supports_localized_metadata", False
        )
        existing_translations = self._serialize_translations(
            db_show.metadata_translations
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
        fresh_english: Show | None = None
        fetched_shows: dict[str, Show] = {}

        for target_language in target_languages:
            fresh_show_data = await metadata_provider.get_show_metadata(
                show_id=db_show.external_id, language=target_language
            )
            if not fresh_show_data:
                log.warning(f"Could not fetch fresh metadata for show {db_show.name}")
                if language:
                    return db_show
                continue

            fetched_shows[target_language] = fresh_show_data
            poster_source = fresh_show_data.model_copy(update={"id": db_show.id})
            poster_downloaded = await metadata_provider.download_show_poster_image(
                show=poster_source, language=target_language
            )
            merged_translations[target_language] = {
                "name": fresh_show_data.name,
                "overview": fresh_show_data.overview,
                "year": fresh_show_data.year,
                "has_poster": bool(poster_downloaded),
            }
            if target_language == "en":
                fresh_english = fresh_show_data

        if not merged_translations or not fetched_shows:
            return db_show

        season_updates, episode_updates = self._collect_related_translations(
            fetched_shows
        )
        existing_seasons = {season.external_id: season for season in db_show.seasons}
        fresh_english_seasons = (
            {season.external_id: season for season in fresh_english.seasons}
            if fresh_english is not None
            else {}
        )

        # Add seasons/episodes discovered in the English base data.
        if fresh_english is not None:
            for fresh_season in fresh_english.seasons:
                existing_season = existing_seasons.get(fresh_season.external_id)
                if existing_season is not None:
                    existing_episode_ids = {
                        episode.external_id for episode in existing_season.episodes
                    }
                    for fresh_episode in fresh_season.episodes:
                        if fresh_episode.external_id in existing_episode_ids:
                            continue
                        episode_schema = Episode(
                            id=EpisodeId(fresh_episode.id),
                            number=fresh_episode.number,
                            external_id=fresh_episode.external_id,
                            title=fresh_episode.title,
                            overview=fresh_episode.overview,
                            air_date=fresh_episode.air_date,
                            metadata_translations={
                                language: EpisodeTranslation(**translation)
                                for language, translation in episode_updates.get(
                                    fresh_episode.external_id, {}
                                ).items()
                            },
                        )
                        await self.tv_repository.add_episode_to_season(
                            season_id=existing_season.id,
                            episode_data=episode_schema,
                        )
                else:
                    season_schema = Season(
                        id=SeasonId(fresh_season.id),
                        number=fresh_season.number,
                        name=fresh_season.name,
                        overview=fresh_season.overview,
                        external_id=fresh_season.external_id,
                        metadata_translations={
                            language: SeasonTranslation(**translation)
                            for language, translation in season_updates.get(
                                fresh_season.external_id, {}
                            ).items()
                        },
                        episodes=[
                            Episode(
                                id=EpisodeId(ep_data.id),
                                number=ep_data.number,
                                external_id=ep_data.external_id,
                                title=ep_data.title,
                                overview=ep_data.overview,
                                air_date=ep_data.air_date,
                                metadata_translations={
                                    language: EpisodeTranslation(**translation)
                                    for language, translation in episode_updates.get(
                                        ep_data.external_id, {}
                                    ).items()
                                },
                            )
                            for ep_data in fresh_season.episodes
                        ],
                    )
                    await self.tv_repository.add_season_to_show(
                        show_id=db_show.id, season_data=season_schema
                    )

        # Refresh base English fields and merge localized season/episode data.
        for existing_season in db_show.seasons:
            fresh_en_season = fresh_english_seasons.get(existing_season.external_id)
            merged_season_translations = self._serialize_translations(
                existing_season.metadata_translations
            )
            merged_season_translations.update(
                season_updates.get(existing_season.external_id, {})
            )
            await self.tv_repository.update_season_attributes(
                season_id=existing_season.id,
                name=fresh_en_season.name if fresh_en_season else None,
                overview=fresh_en_season.overview if fresh_en_season else None,
                metadata_translations=merged_season_translations or None,
            )

            fresh_en_episodes = (
                {episode.external_id: episode for episode in fresh_en_season.episodes}
                if fresh_en_season
                else {}
            )
            for existing_episode in existing_season.episodes:
                fresh_en_episode = fresh_en_episodes.get(existing_episode.external_id)
                merged_episode_translations = self._serialize_translations(
                    existing_episode.metadata_translations
                )
                merged_episode_translations.update(
                    episode_updates.get(existing_episode.external_id, {})
                )
                await self.tv_repository.update_episode_attributes(
                    episode_id=existing_episode.id,
                    title=fresh_en_episode.title if fresh_en_episode else None,
                    overview=fresh_en_episode.overview if fresh_en_episode else None,
                    air_date=fresh_en_episode.air_date if fresh_en_episode else None,
                    metadata_translations=merged_episode_translations or None,
                )

        english_translation = merged_translations.get("en")
        await self.tv_repository.update_show_attributes(
            show_id=db_show.id,
            name=english_translation["name"] if english_translation else None,
            overview=english_translation["overview"] if english_translation else None,
            year=english_translation["year"] if english_translation else None,
            ended=fresh_english.ended if fresh_english else None,
            continuous_download=(
                db_show.continuous_download
                if fresh_english and fresh_english.ended is False
                else (False if fresh_english is not None else None)
            ),
            imdb_id=fresh_english.imdb_id if fresh_english else None,
            metadata_language="en",
            metadata_translations=merged_translations,
        )
        return await self.tv_repository.get_show_by_id(show_id=db_show.id)

    async def update_all_non_ended_shows_metadata(self) -> None:
        async def get_non_ended_shows() -> list[Show]:
            return [
                show for show in await self.tv_repository.get_shows() if not show.ended
            ]

        await self.update_all_metadata_base(
            get_all_to_update_func=get_non_ended_shows,
            update_single_func=self.update_show_metadata,
            tmdb_provider_class=TmdbMetadataProvider,
            tvdb_provider_class=TvdbMetadataProvider,
            media_type_name="tv show",
        )
