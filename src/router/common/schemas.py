import re
from enum import StrEnum
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, Field


class RouterModel(BaseModel):
    model_config = ConfigDict(
        frozen=True,
        extra="forbid",
    )


def normalize_mac(
    value: str,
) -> str:
    digits = re.sub(
        pattern=r"[:\-.]",
        repl="",
        string=value,
    ).upper()
    if (
        re.fullmatch(
            pattern=r"[0-9A-F]{12}",
            string=digits,
        )
        is None
    ):
        ERROR_MSG = f"Dirección MAC inválida: {value!r}"
        raise ValueError(ERROR_MSG)
    return ":".join(digits[index : index + 2] for index in range(0, 12, 2))


def normalize_device_mac(
    value: str,
) -> str:
    mac = normalize_mac(
        value=value,
    )
    if mac in {"00:00:00:00:00:00", "FF:FF:FF:FF:FF:FF"}:
        ERROR_MSG = f"La MAC {mac} no identifica a un dispositivo."
        raise ValueError(ERROR_MSG)
    return mac


type MacAddress = Annotated[
    str,
    AfterValidator(
        func=normalize_mac,
    ),
]
type DeviceMacAddress = Annotated[
    str,
    AfterValidator(
        func=normalize_device_mac,
    ),
]
type Port = Annotated[
    int,
    Field(
        ge=1,
        le=65535,
    ),
]


class WifiBand(StrEnum):
    GHZ_2_4 = "2.4GHz"
    GHZ_5 = "5GHz"


class FormSubmission(RouterModel):
    path: str
    fields: dict[str, str] = Field(
        repr=False,
    )
    sent: bool
