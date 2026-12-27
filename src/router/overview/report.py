from collections.abc import Iterator

from router.dns.schemas import DnsMode, DnsServer
from router.mac_filter.schemas import MacFilterMode
from router.overview.schemas import RouterOverview

DNS_MODE_NAMES = {
    DnsMode.ISP: "del proveedor",
    DnsMode.MANUAL: "manual",
    DnsMode.ROUTER_PROXY: "el propio router",
    DnsMode.NONE: "ninguno",
}


def render_report(
    overview: RouterOverview,
) -> str:
    sections = {
        "ROUTER": router_lines(
            overview=overview,
        ),
        "WAN": wan_lines(
            overview=overview,
        ),
        "LAN Y DHCP": lan_lines(
            overview=overview,
        ),
        "WIFI": wifi_lines(
            overview=overview,
        ),
        "PUERTOS ABIERTOS": port_lines(
            overview=overview,
        ),
        "SEGURIDAD": security_lines(
            overview=overview,
        ),
        f"DISPOSITIVOS CONECTADOS ({len(overview.connected_devices)})": device_lines(
            overview=overview,
        ),
        "AVISOS": finding_lines(
            overview=overview,
        ),
    }
    return "\n\n".join(
        "\n".join([title, *(f"  {line}" for line in lines)])
        for title, lines in ((title, list(lines) or ["ninguno"]) for title, lines in sections.items())
    )


def on_off(
    value: bool,
) -> str:
    return "activado" if value else "desactivado"


def describe_dns(
    server: DnsServer,
) -> str:
    mode = DNS_MODE_NAMES[server.mode]
    return mode if server.address is None or server.mode is DnsMode.NONE else f"{server.address} ({mode})"


def router_lines(
    overview: RouterOverview,
) -> Iterator[str]:
    status = overview.status
    yield f"Modelo:          {status.model}"
    yield f"Firmware:        {status.firmware}"
    yield f"MAC:             {status.mac}"
    yield f"Encendido hace:  {status.uptime}"
    yield f"Hora:            {status.router_time}"
    yield f"CPU / memoria:   {status.cpu_usage} / {status.memory_usage}"


def wan_lines(
    overview: RouterOverview,
) -> Iterator[str]:
    yield f"Modo:            {overview.wan.mode.name.lower()}"
    yield f"Encapsulado:     {overview.wan.encapsulation} (VLAN {overview.wan.vlan_id}, MTU {overview.wan.mtu})"
    yield f"IP / puerta:     {overview.status.wan_ip} / {overview.status.wan_gateway}"
    yield f"DNS proveedor:   {overview.status.wan_primary_dns}, {overview.status.wan_secondary_dns}"
    yield f"PPPoE activo:    {overview.status.pppoe_uptime}"


def lan_lines(
    overview: RouterOverview,
) -> Iterator[str]:
    dhcp = overview.dhcp
    yield f"IP del router:   {overview.status.lan_ip} / {overview.status.lan_netmask}"
    yield f"DHCP:            {dhcp.mode.name.lower()}, {dhcp.first_ip} - {dhcp.last_ip}, {dhcp.lease_seconds} s"
    yield f"DNS entregados:  {describe_dns(server=overview.dns.primary)}, {describe_dns(server=overview.dns.secondary)}"
    yield f"IP estáticas:    {on_off(value=dhcp.static_dhcp_enabled)}, {len(dhcp.static_leases)} asignadas"
    for lease in dhcp.static_leases:
        yield f"  {lease.ip}  {lease.mac}  {on_off(value=lease.active)}"
    for port in overview.status.lan_ports:
        yield f"Puerto LAN{port.port}:     {port.status} {port.rate}"


def wifi_lines(
    overview: RouterOverview,
) -> Iterator[str]:
    for network in overview.wifi:
        channel = (
            str(
                object=network.configured_channel,
            )
            if network.configured_channel
            else "automático"
        )
        yield (
            f"{network.band}  {network.ssid}: {on_off(value=network.enabled)}, {network.security}, canal {channel}, "
            f"{'oculta' if network.hidden else 'visible'}, WPS {on_off(value=network.wps_enabled)}"
        )
        if network.mac_filter is not MacFilterMode.DISABLED:
            yield f"  filtro MAC: {network.mac_filter.name.lower()}"
    for additional in overview.additional_wifi:
        yield f"{additional.band}  {additional.ssid}: {on_off(value=additional.enabled)}, {additional.security} (adicional)"


def port_lines(
    overview: RouterOverview,
) -> Iterator[str]:
    for rule in overview.port_rules:
        yield (
            f"{rule.protocol} {rule.external_start}-{rule.external_end} -> "
            f"{rule.internal_ip}:{rule.internal_start}-{rule.internal_end}  {on_off(value=rule.active)}"
        )
    for mapping in overview.security.upnp_mappings:
        yield f"UPnP {mapping.protocol} {mapping.external_port} -> {mapping.client_ip}:{mapping.internal_port}"


def security_lines(
    overview: RouterOverview,
) -> Iterator[str]:
    security = overview.security
    yield f"Cortafuegos:     {on_off(value=security.firewall_enabled)}"
    yield f"Protección DoS:  {on_off(value=security.dos_protection_enabled)}"
    yield f"DMZ:             {security.dmz.host or 'desactivada'}"
    yield f"UPnP:            {on_off(value=security.upnp_enabled)}"
    yield f"NAT loopback:    {on_off(value=security.nat_loopback_enabled)}"
    yield f"SIP ALG:         {on_off(value=security.sip_alg_enabled)}"


def device_lines(
    overview: RouterOverview,
) -> Iterator[str]:
    for device in overview.connected_devices:
        yield f"{str(object=device.ip):<15} {device.mac}  {device.connection:<6} {device.name}"


def finding_lines(
    overview: RouterOverview,
) -> Iterator[str]:
    for finding in overview.findings:
        yield f"[{finding.severity}] {finding.message}"
