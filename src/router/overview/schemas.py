from enum import StrEnum
from ipaddress import IPv4Address

from router.common.schemas import RouterModel, WifiBand
from router.devices.schemas import ConnectedDevice
from router.dhcp.schemas import DhcpMode
from router.dmz.schemas import DmzConfig
from router.dns.schemas import DnsConfig
from router.mac_filter.schemas import MacFilterMode
from router.port_forwarding.schemas import PortRule
from router.static_dhcp.schemas import StaticLease
from router.status.schemas import RouterStatus
from router.wan.schemas import WanConfig


class DhcpOverview(RouterModel):
    mode: DhcpMode
    first_ip: IPv4Address
    last_ip: IPv4Address
    lease_seconds: int
    static_dhcp_enabled: bool
    static_leases: list[StaticLease]


class WifiOverview(RouterModel):
    band: WifiBand
    ssid: str
    enabled: bool
    hidden: bool
    security: str
    configured_channel: int
    wps_enabled: bool
    mac_filter: MacFilterMode


class AdditionalWifi(RouterModel):
    band: WifiBand
    ssid: str
    enabled: bool
    security: str


class UpnpMapping(RouterModel):
    external_port: str
    internal_port: str
    client_ip: str
    protocol: str


class SecurityOverview(RouterModel):
    firewall_enabled: bool
    dos_protection_enabled: bool
    dmz: DmzConfig
    upnp_enabled: bool
    upnp_mappings: list[UpnpMapping]
    nat_loopback_enabled: bool
    sip_alg_enabled: bool


class Severity(StrEnum):
    HIGH = "ALTA"
    MEDIUM = "MEDIA"
    INFO = "INFO"


class Finding(RouterModel):
    severity: Severity
    message: str


class RouterOverview(RouterModel):
    status: RouterStatus
    wan: WanConfig
    dhcp: DhcpOverview
    dns: DnsConfig
    wifi: list[WifiOverview]
    additional_wifi: list[AdditionalWifi]
    port_rules: list[PortRule]
    security: SecurityOverview
    connected_devices: list[ConnectedDevice]
    findings: list[Finding]
