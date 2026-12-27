from enum import StrEnum
from ipaddress import IPv4Address
from typing import Annotated

from pydantic import Field

from router.common.schemas import RouterModel
from router.dhcp.constants import (
    DEFAULT_FIRST_IP,
    DEFAULT_LEASE_SECONDS,
    DEFAULT_POOL_SIZE,
    MAX_POOL_SIZE,
)


class DhcpMode(StrEnum):
    DISABLED = "0"
    SERVER = "1"
    RELAY = "2"


class DhcpConfig(RouterModel):
    mode: DhcpMode
    first_ip: IPv4Address
    last_ip: IPv4Address
    lease_seconds: int


class DhcpPool(RouterModel):
    first_ip: IPv4Address = IPv4Address(DEFAULT_FIRST_IP)
    size: Annotated[
        int,
        Field(
            ge=1,
            le=MAX_POOL_SIZE,
        ),
    ] = DEFAULT_POOL_SIZE
    lease_seconds: Annotated[
        int,
        Field(
            ge=60,
        ),
    ] = DEFAULT_LEASE_SECONDS
