import html
import re
from collections.abc import Mapping
from dataclasses import dataclass
from ipaddress import IPv4Address

from router.common.exceptions import UnexpectedPageError
from router.common.gateway import RouterGateway
from router.common.html import TableRows
from router.common.schemas import WifiBand, normalize_mac
from router.devices.constants import (
    CONNECTED_DEVICES_MARKER,
    CONNECTED_DEVICES_PATH,
    DEVICE_PATTERN,
    FRAME_PATTERN,
    STATION_COLUMNS,
    STATION_LIST_SUFFIXES,
)
from router.devices.schemas import ConnectedDevice, ConnectionType, WifiStation

CONNECTION_TYPES = {"wirelessFrame": ConnectionType.WIFI, "wiredFrame": ConnectionType.CABLE}
STATION_LIST_PATHS = {
    WifiBand.GHZ_2_4: "/cgi-bin/wlan_staionInfo_list",
    WifiBand.GHZ_5: "/cgi-bin/wlan5_staionInfo_list",
}


@dataclass(
    frozen=True,
)
class DevicesService:
    gateway: RouterGateway
    known_devices: Mapping[str, str]

    def list_connected(self) -> list[ConnectedDevice]:
        page = self.gateway.get_page(
            path=CONNECTED_DEVICES_PATH,
        )
        if CONNECTED_DEVICES_MARKER not in page:
            ERROR_MSG = "El router no devolvió la lista de dispositivos conectados."
            raise UnexpectedPageError(ERROR_MSG)

        parts = re.split(
            pattern=FRAME_PATTERN,
            string=page,
        )
        devices = [
            ConnectedDevice(
                name=self.known_devices.get(
                    normalize_mac(
                        value=mac,
                    )
                )
                or html.unescape(
                    s=name,
                ),
                ip=IPv4Address(
                    address=ip,
                ),
                mac=mac,
                connection=CONNECTION_TYPES[frame],
            )
            for frame, block in zip(
                parts[1::2],
                parts[2::2],
                strict=True,
            )
            for name, mac, ip in re.findall(
                pattern=DEVICE_PATTERN,
                string=block,
            )
        ]
        return sorted(
            devices,
            key=lambda device: device.ip,
        )

    def list_wifi_stations(self) -> list[WifiStation]:
        return [
            station
            for band in WifiBand
            for ssid_index in range(len(STATION_LIST_SUFFIXES))
            for station in self._list_stations(
                band=band,
                ssid_index=ssid_index,
            )
        ]

    def _list_stations(
        self,
        band: WifiBand,
        ssid_index: int,
    ) -> list[WifiStation]:
        path = f"{STATION_LIST_PATHS[band]}{STATION_LIST_SUFFIXES[ssid_index]}.cgi"
        rows = TableRows(
            page=self.gateway.get_page(
                path=path,
            ),
        ).rows
        return [
            WifiStation(
                band=band,
                ssid_index=ssid_index,
                mac=row[1],
                ip=row[2],
                rate_mbps=int(row[3]),
                rssi_dbm=int(row[4]),
                associated=row[5].lower() == "yes",
            )
            for row in rows
            if len(row) == STATION_COLUMNS and row[0].isdigit()
        ]
