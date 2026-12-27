from typing import Self

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

from router.common.schemas import MacAddress


class BackupSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="ROUTER_",
        env_file=".env",
        extra="ignore",
        frozen=True,
        hide_input_in_errors=True,
    )

    backup_key: SecretStr | None = None

    @classmethod
    def from_environment(cls) -> Self:
        return cls.model_validate(
            obj={},
        )


class RouterSettings(BackupSettings):
    base_url: str = "https://192.168.1.1:8000"
    password: SecretStr = Field(
        min_length=1,
        max_length=64,
    )
    certificate_sha256: str | None = Field(
        default=None,
        pattern=r"^([0-9A-Fa-f]{2}:?){32}$",
    )
    known_devices: dict[MacAddress, str] = Field(
        default_factory=dict,
    )
