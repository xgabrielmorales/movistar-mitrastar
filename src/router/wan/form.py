from dataclasses import dataclass, field

from router.common.html import HtmlForm, find_required
from router.wan.constants import (
    BRIDGE_ENCAPSULATION,
    BRIDGE_MTU,
    CURRENT_ENCAPSULATION_PATTERN,
    CURRENT_MRU_PATTERN,
    CURRENT_MTU_PATTERN,
    NAT_DISABLED,
    NAT_ENABLED,
)
from router.wan.schemas import PppoeCredentials, WanConfig, WanConnection, WanMode

COPIED_FIELDS = (
    "TypeValue",
    "TransModeValue",
    "RN_IPAddr",
    "RN_Subnet",
    "RN_Gateway",
    "RN_PrimaryDns",
    "RN_SecondaryDns",
    "option77value",
    "wan_IPv6Addr",
    "wan_IPv6Prefix",
    "wan_IPv6DefGw",
    "wan_IPv6DNS1",
    "wan_IPv6DNS2",
    "ipVerRadio",
    "RN_IPv6Default_WAN_H",
    "RN_UserName",
    "RN_Password",
    "RN_ServiceName",
    "RN_TimeOut",
    "RN_PPPAuth",
    "Wan_Priority",
    "Wan_VID",
    "RN_Active_H",
    "RN_Default_WAN_H",
    "RN_Name",
    "wan_QOS",
    "wan_PCR",
    "wan_SCR",
    "wan_MBS",
    "RN_AdvformSaveFlag",
    "RN_QoS",
    "RN_PeakRate",
    "RN_SustainRate",
    "RN_BurstSize",
    "RN_RIPDirection",
    "RN_RIPVersion",
    "RN_MVLAN",
    "RN_MLDproxy",
    "DHCP_VendorClass",
    "WAN_PPP_PASS",
    "NATTypeSetIndex",
)


@dataclass
class WanForm:
    page: str = field(
        repr=False,
    )
    connection: WanConnection
    _form: HtmlForm = field(
        init=False,
        repr=False,
    )

    def __post_init__(self) -> None:
        self._form = HtmlForm(
            page=self.page,
        )

    def read(self) -> WanConfig:
        return WanConfig(
            mode=WanMode(
                value=self._form.value(
                    name="RN_Mode",
                ),
            ),
            encapsulation=find_required(
                pattern=CURRENT_ENCAPSULATION_PATTERN,
                page=self.page,
                description="el encapsulado WAN",
            ),
            pppoe_username=self._form.value(
                name="RN_UserName",
            ),
            vlan_id=int(
                self._form.value(
                    name="Wan_VID",
                )
            ),
            mtu=int(
                find_required(
                    pattern=CURRENT_MTU_PATTERN,
                    page=self.page,
                    description="el MTU",
                )
                or 0
            ),
        )

    def monopuesto_fields(self) -> dict[str, str]:
        return self._common_fields() | {
            "RN_ModeFlag": WanMode.MONOPUESTO.value,
            "wanTypeRadio": "3",
            "RN_EncapFlag": "0",
            "ipv6Flag": "0",
            "wan_ENCAP": BRIDGE_ENCAPSULATION,
            "RN_MTU": BRIDGE_MTU,
            "RN_MRU": self._current_mru(),
            "RN_SelNAT": NAT_DISABLED,
        }

    def multipuesto_fields(
        self,
        credentials: PppoeCredentials,
    ) -> dict[str, str]:
        return self._common_fields() | {
            "RN_ModeFlag": WanMode.MULTIPUESTO.value,
            "wanTypeRadio": "2",
            "RN_EncapFlag": "1",
            "ipv6Flag": self._form.value(
                name="ipVerRadio",
            ),
            "wan_ENCAP": "PPPoE",
            "RN_UserName": credentials.username,
            "RN_Password": credentials.password.get_secret_value(),
            "RN_MTU": str(
                object=credentials.mtu,
            ),
            "RN_MRU": str(
                object=credentials.mru,
            ),
            "RN_SelNAT": NAT_ENABLED,
        }

    def _current_mru(self) -> str:
        return find_required(
            pattern=CURRENT_MRU_PATTERN,
            page=self.page,
            description="el MRU",
        )

    def _common_fields(self) -> dict[str, str]:
        form = self._form
        multicast = form.value(
            name="RN_Multicast",
        )
        uses_static_ip = form.is_checked(
            name="RN_IP",
            position=1,
        )
        return {
            **form.values(*COPIED_FIELDS),
            "wanType": self.connection.wan_type,
            "wanIA": self.connection.wan_ia,
            "RN_WANGPONformSaveFlag": "1",
            "wanTypeFlag": "No",
            "RN_IPbtn": "Static" if uses_static_ip else "DHCP",
            "RN_DNSbtn": "UserDefined"
            if form.is_checked(
                name="RN_DNS",
                position=1,
            )
            else "FromISP",
            "wan_PPPGetIP": "Static" if uses_static_ip else "Dynamic",
            "option77TypeRadio": "1"
            if form.is_checked(
                name="option77TypeRadio",
                position=1,
            )
            else "0",
            "Ipv6DyStRadio": "0"
            if form.is_checked(
                name="Ipv6DyStRadio",
            )
            else "1",
            "PPPIPv6PDRadio": "1"
            if form.is_checked(
                name="PPPIPv6PDRadio",
            )
            else "0",
            "DynIPv6EnableRadio": "DHCP"
            if form.is_checked(
                name="DynIPv6EnableRadio",
            )
            else "SLAAC",
            "PPPIPv6ModeRadio": "DHCP"
            if form.is_checked(
                name="PPPIPv6ModeRadio",
            )
            else "SLAAC",
            "RN_ConnNail": "AlwaysOn"
            if form.is_checked(
                name="RN_ConnNail",
            )
            else "OnDemand",
            "VLANEnableFlag": "1"
            if form.is_checked(
                name="Enable_VLAN",
            )
            else "0",
            "RN_Multicast": "No" if multicast == "No" else "Yes",
            "Proxy_version": "" if multicast == "No" else multicast,
            "FullSetIndex": "0",
            "RADVDEnable": "off",
        }
