"""Public appearance/theme settings.

Admins can pick a color preset, an optional custom accent color and a corner
radius. The settings live in the ``[appearance]`` section of ``config.toml``
and are exposed publicly so every client can apply the same theme.
"""

import re

from fastapi import APIRouter
from pydantic import BaseModel, Field, field_validator

from media_manager.config import MediaManagerConfig

APPEARANCE_PRESETS = frozenset(
    {
        "screening-room",
        "midnight",
        "emerald",
        "rosewood",
        "violet",
        "slate",
    }
)
DEFAULT_PRESET = "screening-room"
DEFAULT_RADIUS = 0.75
MIN_RADIUS = 0.0
MAX_RADIUS = 1.5
_HEX_COLOR = re.compile(r"^#[0-9a-fA-F]{6}$")
_HEX_SHORT = re.compile(r"^#[0-9a-fA-F]{3}$")


class AppearancePublic(BaseModel):
    preset: str
    accent: str
    radius: float


class AppearanceUpdate(BaseModel):
    preset: str = DEFAULT_PRESET
    accent: str = ""
    radius: float = Field(default=DEFAULT_RADIUS, ge=MIN_RADIUS, le=MAX_RADIUS)

    @field_validator("preset")
    @classmethod
    def _validate_preset(cls, value: str) -> str:
        value = value.strip()
        if value not in APPEARANCE_PRESETS:
            msg = f"Unknown appearance preset: {value}"
            raise ValueError(msg)
        return value

    @field_validator("accent")
    @classmethod
    def _validate_accent(cls, value: str) -> str:
        value = value.strip().lower()
        if not value:
            return ""
        if _HEX_SHORT.fullmatch(value):
            value = "#" + "".join(char * 2 for char in value[1:])
        if not _HEX_COLOR.fullmatch(value):
            msg = "Accent color must be a hex color such as #c07a2c"
            raise ValueError(msg)
        return value


def current_appearance() -> AppearancePublic:
    cfg = MediaManagerConfig().appearance
    preset = cfg.preset if cfg.preset in APPEARANCE_PRESETS else DEFAULT_PRESET
    accent = cfg.accent.strip().lower()
    if _HEX_SHORT.fullmatch(accent):
        accent = "#" + "".join(char * 2 for char in accent[1:])
    if not _HEX_COLOR.fullmatch(accent):
        accent = ""
    radius = min(max(float(cfg.radius), MIN_RADIUS), MAX_RADIUS)
    return AppearancePublic(preset=preset, accent=accent, radius=radius)


router = APIRouter()


@router.get("/theme")
def get_theme() -> AppearancePublic:
    return current_appearance()
