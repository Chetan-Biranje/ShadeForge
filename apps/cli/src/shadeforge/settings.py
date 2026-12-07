import os
import tomllib
from pathlib import Path
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    ValidationError,
    field_validator,
    model_validator,
)

from .permissions import is_loopback


class SettingsError(Exception):
    pass


class Settings(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)

    provider: Literal["ollama", "openai"] = "ollama"
    base_url: HttpUrl = HttpUrl("http://127.0.0.1:11434")
    model: str = Field(min_length=1)
    api_key_env: str | None = Field(default=None, pattern=r"^[A-Za-z_][A-Za-z0-9_]*$")

    @field_validator("model")
    @classmethod
    def model_has_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("A model name is required")
        return value.strip()

    @field_validator("base_url")
    @classmethod
    def url_without_secrets(cls, value: HttpUrl) -> HttpUrl:
        if any(part is not None for part in (value.username, value.password, value.query,
                                             value.fragment)):
            raise ValueError("Use a base URL without user info, query or fragment")
        return value

    @model_validator(mode="after")
    def authenticated_connections_use_tls(self) -> "Settings":
        if self.api_key_env and self.base_url.scheme != "https" and not is_loopback(self.base_url.host):
            raise ValueError("Authenticated remote providers require HTTPS.")
        return self

    def api_key(self) -> str | None:
        if self.api_key_env is None:
            return None
        key = os.environ.get(self.api_key_env)
        if not key or not key.strip():
            raise SettingsError(f"Set the {self.api_key_env} environment variable.")
        return key


def config_path() -> Path:
    return Path.home() / ".shadeforge" / "config.toml"


def load_settings(path: Path) -> Settings:
    try:
        with path.open("rb") as handle:
            return Settings.model_validate(tomllib.load(handle))
    except FileNotFoundError:
        raise SettingsError("Config is missing. Run shadeforge config --init.") from None
    except ValidationError as error:
        fields = sorted({str(item["loc"][0]) for item in error.errors()
                         if item["loc"] and item["type"] != "extra_forbidden"})
        if any(not item["loc"] for item in error.errors()):
            raise SettingsError("Authenticated remote providers require HTTPS.") from None
        detail = ", ".join(fields)
        raise SettingsError(
            f"Invalid config fields: {detail}." if detail else "Config has unsupported fields."
        ) from None
    except (OSError, ValueError):
        raise SettingsError("Config could not be read as TOML.") from None
