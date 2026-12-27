from ipaddress import IPv4Address, IPv4Network
from typing import Self

from pydantic import model_validator

from router.common.schemas import RouterModel
from router.lan.constants import DEFAULT_NETMASK, MAX_SUBNET_PREFIX


class LanConfig(RouterModel):
    ip: IPv4Address
    netmask: IPv4Address


class LanAddressRequest(RouterModel):
    ip: IPv4Address
    netmask: IPv4Address = IPv4Address(DEFAULT_NETMASK)

    @model_validator(
        mode="after",
    )
    def validate_host(self) -> Self:
        try:
            network = IPv4Network(
                address=f"{self.ip}/{self.netmask}",
                strict=False,
            )
        except ValueError as error:
            ERROR_MSG = f"Máscara de red inválida: {self.netmask}."
            raise ValueError(ERROR_MSG) from error
        if network.prefixlen > MAX_SUBNET_PREFIX:
            ERROR_MSG = "La subred es demasiado pequeña para alojar dispositivos."
            raise ValueError(ERROR_MSG)
        if self.ip in {network.network_address, network.broadcast_address}:
            ERROR_MSG = "La IP de la LAN no puede ser la dirección de red ni la de difusión."
            raise ValueError(ERROR_MSG)
        return self
