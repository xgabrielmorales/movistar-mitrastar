from collections.abc import Iterator
from ipaddress import AddressValueError, IPv4Address

from router.dhcp.schemas import DhcpMode
from router.overview.constants import CARRIER_NAT_NETWORK, SENSITIVE_PORTS, WEAK_SECURITY_MODES
from router.overview.schemas import (
    AdditionalWifi,
    DhcpOverview,
    Finding,
    SecurityOverview,
    Severity,
    WifiOverview,
)
from router.port_forwarding.schemas import PortRule
from router.static_dhcp.constants import MAX_LEASES
from router.wan.schemas import WanConfig, WanMode


def security_findings(
    security: SecurityOverview,
) -> Iterator[Finding]:
    if not security.firewall_enabled:
        yield Finding(
            severity=Severity.HIGH,
            message="El cortafuegos está desactivado.",
        )
    if security.dmz.enabled:
        yield Finding(
            severity=Severity.HIGH,
            message=f"La DMZ expone a {security.dmz.host} por completo a internet.",
        )
    if not security.dos_protection_enabled:
        yield Finding(
            severity=Severity.MEDIUM,
            message="La protección contra ataques DoS está desactivada.",
        )
    if security.upnp_enabled:
        yield Finding(
            severity=Severity.MEDIUM,
            message="UPnP está activo: cualquier dispositivo de la red puede abrir puertos.",
        )


def wifi_findings(
    networks: list[WifiOverview],
    additional: list[AdditionalWifi],
) -> Iterator[Finding]:
    every_network: list[WifiOverview | AdditionalWifi] = [*networks, *additional]
    for candidate in every_network:
        if candidate.enabled and candidate.security in WEAK_SECURITY_MODES:
            yield Finding(
                severity=Severity.HIGH,
                message=f"La red {candidate.ssid!r} usa seguridad débil: {candidate.security}.",
            )
    for network in networks:
        if network.enabled and network.wps_enabled:
            yield Finding(
                severity=Severity.MEDIUM,
                message=f"WPS está activo en {network.ssid!r}.",
            )


def port_findings(
    rules: list[PortRule],
    dhcp: DhcpOverview,
) -> Iterator[Finding]:
    reserved_ips = (
        {lease.ip for lease in dhcp.static_leases if lease.active}
        if dhcp.static_dhcp_enabled
        else set()
    )
    dynamic_targets = {
        rule.internal_ip
        for rule in rules
        if rule.active
        and dhcp.mode is DhcpMode.SERVER
        and dhcp.first_ip <= rule.internal_ip <= dhcp.last_ip
        and rule.internal_ip not in reserved_ips
    }
    for ip in sorted(dynamic_targets):
        yield Finding(
            severity=Severity.MEDIUM,
            message=f"Hay puertos abiertos hacia {ip}, que no tiene IP estática y podría cambiar de dispositivo.",
        )
    for rule in rules:
        for port, service in SENSITIVE_PORTS.items():
            if rule.active and rule.internal_start <= port <= rule.internal_end:
                yield Finding(
                    severity=Severity.HIGH,
                    message=f"{service} de {rule.internal_ip} está expuesto a internet.",
                )


def network_findings(
    wan: WanConfig,
    wan_ip: str,
    dhcp: DhcpOverview,
) -> Iterator[Finding]:
    if wan.mode is WanMode.MONOPUESTO:
        yield Finding(
            severity=Severity.INFO,
            message="El router está en monopuesto: no hace NAT.",
        )
    if is_shared_address(
        address=wan_ip,
    ):
        yield Finding(
            severity=Severity.INFO,
            message=f"La IP WAN {wan_ip} no es pública: los puertos abiertos no serán accesibles desde internet.",
        )
    if len(dhcp.static_leases) >= MAX_LEASES:
        yield Finding(
            severity=Severity.INFO,
            message=f"Se usan las {MAX_LEASES} IP estáticas disponibles.",
        )


def is_shared_address(
    address: str,
) -> bool:
    try:
        ip = IPv4Address(
            address=address,
        )
    except AddressValueError:
        return False
    return ip in CARRIER_NAT_NETWORK or (ip.is_private and not ip.is_unspecified)
