from enum import StrEnum
from ipaddress import IPv4Address

from router.common.schemas import MacAddress, RouterModel, WifiBand


class ConnectionType(StrEnum):
    WIFI = "Wi-Fi"
    CABLE = "Cable"


class ConnectedDevice(RouterModel):
    name: str
    ip: IPv4Address
    mac: MacAddress
    connection: ConnectionType


class WifiStation(RouterModel):
    band: WifiBand
    ssid_index: int
    mac: MacAddress
    ip: str
    rate_mbps: int
    rssi_dbm: int
    associated: bool
