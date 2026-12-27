from enum import StrEnum
from ipaddress import IPv4Address
from typing import Self

from pydantic import model_validator

from router.common.schemas import Port, RouterModel


class Protocol(StrEnum):
    ALL = "ALL"
    TCP = "TCP"
    UDP = "UDP"


class PortRule(RouterModel):
    index: int
    name: str
    active: bool
    protocol: Protocol
    external_start: Port
    external_end: Port
    internal_start: Port
    internal_end: Port
    internal_ip: IPv4Address


class PortRuleRequest(RouterModel):
    external_start: Port
    external_end: Port
    internal_start: Port
    internal_end: Port
    internal_ip: IPv4Address
    protocol: Protocol

    @model_validator(
        mode="after",
    )
    def require_matching_ranges(self) -> Self:
        if self.external_end < self.external_start:
            ERROR_MSG = "El puerto externo final es menor que el inicial."
            raise ValueError(ERROR_MSG)
        if self.internal_end - self.internal_start != self.external_end - self.external_start:
            ERROR_MSG = "Los rangos externo e interno deben tener el mismo tamaño."
            raise ValueError(ERROR_MSG)
        return self

    def contains(
        self,
        port: int,
    ) -> bool:
        return self.external_start <= port <= self.external_end

    def overlaps(
        self,
        rule: PortRule,
    ) -> bool:
        return self.external_start <= rule.external_end and self.external_end >= rule.external_start
