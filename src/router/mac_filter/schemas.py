from enum import StrEnum
from typing import Annotated

from pydantic import Field

from router.common.schemas import MacAddress, RouterModel, WifiBand

type SsidIndex = Annotated[
    int,
    Field(
        ge=0,
        le=2,
    ),
]


class MacFilterMode(StrEnum):
    DISABLED = "0"
    DENY = "1"
    ALLOW = "2"


class MacFilterTarget(RouterModel):
    band: WifiBand
    ssid_index: SsidIndex = 0


class MacFilter(RouterModel):
    target: MacFilterTarget
    mode: MacFilterMode
    macs: list[MacAddress]
