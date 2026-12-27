from enum import StrEnum
from typing import Annotated

from pydantic import Field, SecretStr

from router.common.schemas import RouterModel

type PppoeMtu = Annotated[
    int,
    Field(
        ge=128,
        le=1492,
    ),
]


class WanMode(StrEnum):
    MULTIPUESTO = "0"
    MONOPUESTO = "1"


class WanConnection(RouterModel):
    name: str
    wan_type: str
    wan_ia: str


class WanConfig(RouterModel):
    mode: WanMode
    encapsulation: str
    pppoe_username: str
    vlan_id: int
    mtu: int


class PppoeCredentials(RouterModel):
    username: str = Field(
        min_length=1,
        pattern=r"^\S+$",
    )
    password: SecretStr = Field(
        min_length=1,
    )
    mtu: PppoeMtu = 1480
    mru: PppoeMtu = 1480
