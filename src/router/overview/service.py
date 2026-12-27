from dataclasses import dataclass
from ipaddress import IPv4Address
from itertools import chain

from router.common.gateway import RouterGateway
from router.common.html import ElementTexts, HtmlForm, TableRows, is_icon_active
from router.common.schemas import WifiBand
from router.devices.service import DevicesService
from router.dhcp.schemas import DhcpMode
from router.dmz.service import DmzService
from router.dns.service import DnsService
from router.mac_filter.schemas import MacFilterMode
from router.mac_filter.service import FILTER_PATHS
from router.overview.constants import (
    DOS_PROTECTION_PATH,
    FIREWALL_PATH,
    LAN_SETUP_PATH,
    NAT_PATH,
    SIP_ALG_PATH,
    UPNP_COLUMNS,
    UPNP_MAPPINGS_PATH,
    UPNP_PATH,
)
from router.overview.findings import (
    network_findings,
    port_findings,
    security_findings,
    wifi_findings,
)
from router.overview.schemas import (
    AdditionalWifi,
    DhcpOverview,
    RouterOverview,
    SecurityOverview,
    UpnpMapping,
    WifiOverview,
)
from router.port_forwarding.service import PortForwardingService
from router.static_dhcp.service import StaticDhcpService
from router.status.service import StatusService
from router.wan.service import WanService
from router.wifi.service import WifiService

WPS_PATHS = {
    WifiBand.GHZ_2_4: "/cgi-bin/wlan_wps.cgi?SSID_INDEX=0",
    WifiBand.GHZ_5: "/cgi-bin/wlan5_wps.cgi?SSID_INDEX=0",
}
ADDITIONAL_WIFI_PATHS = {
    WifiBand.GHZ_2_4: "/cgi-bin/wlan_moreAP.cgi",
    WifiBand.GHZ_5: "/cgi-bin/wlan5_moreAP.cgi",
}
ADDITIONAL_WIFI_ID_PREFIXES = {WifiBand.GHZ_2_4: "", WifiBand.GHZ_5: "5G_"}
ADDITIONAL_WIFI_POSITIONS = (1, 2)


@dataclass(
    frozen=True,
)
class OverviewService:
    gateway: RouterGateway
    status: StatusService
    wan: WanService
    dns: DnsService
    static_dhcp: StaticDhcpService
    port_forwarding: PortForwardingService
    dmz: DmzService
    wifi: WifiService
    devices: DevicesService

    def get(self) -> RouterOverview:
        status = self.status.get()
        wan = self.wan.get()
        dhcp = self._read_dhcp()
        wifi = [
            self._read_wifi(
                band=band,
            )
            for band in WifiBand
        ]
        additional_wifi = [
            network
            for band in WifiBand
            for network in self._read_additional_wifi(
                band=band,
            )
        ]
        port_rules = self.port_forwarding.list_rules()
        security = self._read_security()
        return RouterOverview(
            status=status,
            wan=wan,
            dhcp=dhcp,
            dns=self.dns.get(),
            wifi=wifi,
            additional_wifi=additional_wifi,
            port_rules=port_rules,
            security=security,
            connected_devices=self.devices.list_connected(),
            findings=list(
                chain(
                    security_findings(
                        security=security,
                    ),
                    wifi_findings(
                        networks=wifi,
                        additional=additional_wifi,
                    ),
                    port_findings(
                        rules=port_rules,
                        dhcp=dhcp,
                    ),
                    network_findings(
                        wan=wan,
                        wan_ip=status.wan_ip,
                        dhcp=dhcp,
                    ),
                )
            ),
        )

    def _read_form(
        self,
        path: str,
    ) -> HtmlForm:
        return HtmlForm(
            page=self.gateway.get_page(
                path=path,
            ),
        )

    def _read_dhcp(self) -> DhcpOverview:
        form = self._read_form(
            path=LAN_SETUP_PATH,
        )
        first_ip = IPv4Address(
            address=form.value(
                name="StartIp",
            ),
        )
        return DhcpOverview(
            mode=DhcpMode(
                value=form.value(
                    name="dhcpTypeRadio",
                )
                or DhcpMode.DISABLED,
            ),
            first_ip=first_ip,
            last_ip=first_ip
            + max(
                int(
                    form.value(
                        name="PoolSize",
                    )
                )
                - 1,
                0,
            ),
            lease_seconds=int(
                form.value(
                    name="dhcp_LeaseTime",
                )
            ),
            static_dhcp_enabled=self.static_dhcp.is_enabled(),
            static_leases=self.static_dhcp.list_leases(),
        )

    def _read_wifi(
        self,
        band: WifiBand,
    ) -> WifiOverview:
        network = self.wifi.get(
            band=band,
        )
        mac_filter = self._read_form(
            path=FILTER_PATHS[band],
        ).value(
            name="FltMacMode0",
        )
        return WifiOverview(
            band=band,
            ssid=network.ssid,
            enabled=network.enabled,
            hidden=network.hidden,
            security=network.security,
            configured_channel=network.channel,
            wps_enabled=self._read_form(
                path=WPS_PATHS[band],
            ).is_checked(
                name="wps_state",
            ),
            mac_filter=MacFilterMode(
                value=mac_filter or MacFilterMode.DISABLED,
            ),
        )

    def _read_additional_wifi(
        self,
        band: WifiBand,
    ) -> list[AdditionalWifi]:
        page = self.gateway.get_page(
            path=ADDITIONAL_WIFI_PATHS[band],
        )
        texts = ElementTexts(
            page=page,
        ).texts
        prefix = ADDITIONAL_WIFI_ID_PREFIXES[band]
        return [
            AdditionalWifi(
                band=band,
                ssid=texts[f"SSID_MoreAP_{prefix}{position}"],
                enabled=is_icon_active(
                    page=page,
                    icon_id=f"Active_status_icon_{prefix}{position}",
                ),
                security=texts.get(f"AuthMode_MoreAP_{prefix}{position}", ""),
            )
            for position in ADDITIONAL_WIFI_POSITIONS
            if f"SSID_MoreAP_{prefix}{position}" in texts
        ]

    def _read_security(self) -> SecurityOverview:
        return SecurityOverview(
            firewall_enabled=self._read_form(
                path=FIREWALL_PATH,
            ).is_checked(
                name="firewallRadio",
            ),
            dos_protection_enabled=self._read_form(
                path=DOS_PROTECTION_PATH,
            ).is_checked(
                name="firewallDosRadio",
            ),
            dmz=self.dmz.get(),
            upnp_enabled=self._read_form(
                path=UPNP_PATH,
            ).is_checked(
                name="enblUpnp",
            ),
            upnp_mappings=self._read_upnp_mappings(),
            nat_loopback_enabled=self._read_form(
                path=NAT_PATH,
            ).is_checked(
                name="natLoopback",
            ),
            sip_alg_enabled=self._read_form(
                path=SIP_ALG_PATH,
            ).is_checked(
                name="ALG_SIP",
            ),
        )

    def _read_upnp_mappings(self) -> list[UpnpMapping]:
        rows = TableRows(
            page=self.gateway.get_page(
                path=UPNP_MAPPINGS_PATH,
            ),
        ).rows
        return [
            UpnpMapping(
                external_port=row[1],
                internal_port=row[2],
                client_ip=row[3],
                protocol=row[4],
            )
            for row in rows
            if len(row) == UPNP_COLUMNS and row[0].isdigit()
        ]
