import re
from typing import Annotated, Self

from pydantic import AfterValidator, Field, SecretStr, model_validator

from router.common.schemas import RouterModel, WifiBand
from router.wifi.constants import FORBIDDEN_PASSWORD, FORBIDDEN_SSID, MAX_SSID_BYTES


def validate_ssid(
    value: str,
) -> str:
    if not value or len(value.encode()) > MAX_SSID_BYTES:
        ERROR_MSG = f"El nombre WiFi debe ocupar entre 1 y {MAX_SSID_BYTES} bytes."
        raise ValueError(ERROR_MSG)
    if value != value.strip(" ") or "  " in value or value.lower() == FORBIDDEN_SSID or not value.isprintable():
        ERROR_MSG = "El router no acepta ese nombre WiFi."
        raise ValueError(ERROR_MSG)
    return value


def validate_password(
    value: SecretStr,
) -> SecretStr:
    password = value.get_secret_value()
    if (
        re.fullmatch(
            pattern=r"[\x20-\x7e]{8,63}",
            string=password,
        )
        is None
    ):
        ERROR_MSG = "La clave WiFi debe tener entre 8 y 63 caracteres ASCII."
        raise ValueError(ERROR_MSG)
    if password != password.strip(" ") or "  " in password or password == FORBIDDEN_PASSWORD:
        ERROR_MSG = "El router no acepta esa clave WiFi."
        raise ValueError(ERROR_MSG)
    return value


class WifiNetwork(RouterModel):
    band: WifiBand
    ssid: str
    password: SecretStr
    channel: int
    available_channels: list[int]
    security: str
    enabled: bool
    hidden: bool


class WifiUpdate(RouterModel):
    ssid: (
        Annotated[
            str,
            AfterValidator(
                func=validate_ssid,
            ),
        ]
        | None
    ) = None
    password: (
        Annotated[
            SecretStr,
            AfterValidator(
                func=validate_password,
            ),
        ]
        | None
    ) = None
    channel: (
        Annotated[
            int,
            Field(
                ge=0,
            ),
        ]
        | None
    ) = None
    enabled: bool | None = None
    hidden: bool | None = None

    @model_validator(
        mode="after",
    )
    def require_some_change(self) -> Self:
        if all(getattr(self, name) is None for name in type(self).model_fields):
            ERROR_MSG = "Indica al menos un cambio para la red WiFi."
            raise ValueError(ERROR_MSG)
        return self
