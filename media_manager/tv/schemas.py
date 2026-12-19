import typing
import uuid
from datetime import date
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from media_manager.common.schemas import BaseMedia, BaseMediaFile, MediaTranslation
from media_manager.torrent.models import Quality
from media_manager.torrent.schemas import TorrentId, TorrentStatus

ShowId = typing.NewType("ShowId", UUID)
SeasonId = typing.NewType("SeasonId", UUID)
EpisodeId = typing.NewType("EpisodeId", UUID)

SeasonNumber = typing.NewType("SeasonNumber", int)
EpisodeNumber = typing.NewType("EpisodeNumber", int)


class SeasonTranslation(BaseModel):
    name: str = ""
    overview: str = ""


class EpisodeTranslation(BaseModel):
    title: str = ""
    overview: str | None = None


class Episode(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: EpisodeId = Field(default_factory=lambda: EpisodeId(uuid.uuid4()))
    number: EpisodeNumber
    external_id: int
    title: str
    overview: str | None = None
    air_date: date | None = None
    metadata_translations: dict[str, EpisodeTranslation] = Field(default_factory=dict)

    @field_validator("metadata_translations", mode="before")
    @classmethod
    def _default_metadata_translations(cls, value: object) -> object:
        return value or {}


class Season(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: SeasonId = Field(default_factory=lambda: SeasonId(uuid.uuid4()))
    number: SeasonNumber

    name: str
    overview: str

    external_id: int
    metadata_translations: dict[str, SeasonTranslation] = Field(default_factory=dict)

    episodes: list[Episode]

    @field_validator("metadata_translations", mode="before")
    @classmethod
    def _default_metadata_translations(cls, value: object) -> object:
        return value or {}


class Show(BaseMedia):
    id: ShowId = Field(default_factory=lambda: ShowId(uuid.uuid4()))

    ended: bool = False
    continuous_download: bool = False

    seasons: list[Season]


class EpisodeFile(BaseMediaFile):
    episode_id: EpisodeId


class PublicEpisodeFile(EpisodeFile):
    downloaded: bool = False


class RichSeasonTorrent(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    torrent_id: TorrentId
    torrent_title: str
    status: TorrentStatus
    quality: Quality
    imported: bool
    usenet: bool

    file_path_suffix: str
    seasons: list[SeasonNumber]
    episodes: list[EpisodeNumber]


class RichShowTorrent(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    show_id: ShowId
    name: str
    year: int | None
    metadata_provider: str
    metadata_translations: dict[str, MediaTranslation] = Field(default_factory=dict)
    torrents: list[RichSeasonTorrent]


class PublicEpisode(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: EpisodeId
    number: EpisodeNumber

    downloaded: bool = False
    title: str
    overview: str | None = None
    air_date: date | None = None

    external_id: int
    metadata_translations: dict[str, EpisodeTranslation] = Field(default_factory=dict)

    @field_validator("metadata_translations", mode="before")
    @classmethod
    def _default_metadata_translations(cls, value: object) -> object:
        return value or {}


class PublicSeason(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: SeasonId
    number: SeasonNumber

    downloaded: bool = False
    name: str
    overview: str

    external_id: int
    metadata_translations: dict[str, SeasonTranslation] = Field(default_factory=dict)

    episodes: list[PublicEpisode]

    @field_validator("metadata_translations", mode="before")
    @classmethod
    def _default_metadata_translations(cls, value: object) -> object:
        return value or {}


class PublicShow(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: ShowId

    name: str
    overview: str
    year: int | None

    external_id: int
    metadata_provider: str

    ended: bool = False
    continuous_download: bool = False
    library: str
    metadata_language: str | None = None
    metadata_translations: dict[str, MediaTranslation] = Field(default_factory=dict)

    seasons: list[PublicSeason]

    @field_validator("metadata_translations", mode="before")
    @classmethod
    def _default_metadata_translations(cls, value: object) -> object:
        return value or {}
