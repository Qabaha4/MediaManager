import uuid
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from media_manager.torrent.models import Quality


class MediaTranslation(BaseModel):
    name: str
    overview: str = ""
    year: int | None = None
    has_poster: bool = False


class BaseMedia(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(default_factory=uuid.uuid4)
    name: str
    overview: str
    year: int | None
    external_id: int
    metadata_provider: str
    library: str = "Default"
    original_language: str | None = None
    metadata_language: str | None = None
    metadata_translations: dict[str, MediaTranslation] = Field(default_factory=dict)
    imdb_id: str | None = None

    @field_validator("metadata_translations", mode="before")
    @classmethod
    def _default_metadata_translations(cls, value: object) -> object:
        return value or {}


class BaseMediaFile(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    quality: Quality
    torrent_id: UUID | None = None
    file_path_suffix: str


class PublicMediaFile(BaseMediaFile):
    downloaded: bool = False
    imported: bool = False
