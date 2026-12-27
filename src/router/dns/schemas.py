from enum import StrEnum
from ipaddress import IPv4Address
from typing import Self

from pydantic import model_validator

from router.common.schemas import RouterModel


class DnsMode(StrEnum):
    ISP = "0"
    MANUAL = "1"
    ROUTER_PROXY = "2"
    NONE = "3"


class DnsServer(RouterModel):
    mode: DnsMode
    address: IPv4Address | None = None

    @model_validator(
        mode="after",
    )
    def require_address_in_manual_mode(self) -> Self:
        if self.mode is DnsMode.MANUAL and (self.address is None or self.address.is_unspecified):
            ERROR_MSG = "Un DNS manual necesita una dirección IP."
            raise ValueError(ERROR_MSG)
        return self


class DnsConfig(RouterModel):
    primary: DnsServer
    secondary: DnsServer
