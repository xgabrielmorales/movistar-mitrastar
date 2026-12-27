from dataclasses import dataclass, field

from router.common.constants import UNSPECIFIED_IPV4
from router.common.html import HtmlForm, find_required
from router.dns.constants import (
    DHCP_DISABLED,
    DHCP_OPTION_240,
    DHCP_RELAY,
    DHCP_SERVER,
    ISP_DNS_PATTERN,
    OPTION_ATTRIBUTE_PATTERN,
    OPTION_ENABLED_PATTERN,
    OPTION_VALUE_PATTERN,
)
from router.dns.schemas import DnsConfig, DnsMode, DnsServer


@dataclass
class LanForm:
    page: str = field(
        repr=False,
    )
    _form: HtmlForm = field(
        init=False,
        repr=False,
    )

    def __post_init__(self) -> None:
        self._form = HtmlForm(
            page=self.page,
        )

    @property
    def dhcp_server_enabled(self) -> bool:
        return self._dhcp_mode() == DHCP_SERVER

    def current_dhcp_mode(self) -> str:
        return self._dhcp_mode()

    def read_lan_address(self) -> tuple[str, str]:
        return (
            self._form.value(name="uiViewIPAddr"),
            self._form.value(name="uiViewNetMask"),
        )

    def current_pool_size(self) -> int:
        return int(self._form.value(name="PoolSize") or "0")

    def current_lease_seconds(self) -> int:
        return int(self._form.value(name="dhcp_LeaseTime") or "0")

    def read_dns(self) -> DnsConfig:
        return DnsConfig(
            primary=self._read_server(
                select="MLG_DNSServer1_LANSetup",
                field="PrimaryDns",
                position="First",
            ),
            secondary=self._read_server(
                select="MLG_DNSServer2_LANSetup",
                field="SecondDns",
                position="Second",
            ),
        )

    def fields_with_dns(
        self,
        dns: DnsConfig,
    ) -> dict[str, str]:
        return self.submission_fields(
            dns=dns,
            dhcp_mode=self._dhcp_mode(),
        )

    def submission_fields(
        self,
        dns: DnsConfig,
        dhcp_mode: str,
        pool: tuple[str, str, str] | None = None,
        lan_ip: str | None = None,
        lan_netmask: str | None = None,
    ) -> dict[str, str]:
        effective_ip = lan_ip if lan_ip is not None else self._form.value(name="uiViewIPAddr")
        effective_netmask = (
            lan_netmask if lan_netmask is not None else self._form.value(name="uiViewNetMask")
        )
        primary = self._address(
            server=dns.primary,
            position="First",
            lan_ip=effective_ip,
        )
        secondary = self._address(
            server=dns.secondary,
            position="Second",
            lan_ip=effective_ip,
        )
        fields = {
            **self._form.values("lanFlag", "lan_VC", "lan_RIP", "lan_RIP_Dir", "lan_Multicast"),
            "uiViewIPAddr": effective_ip,
            "uiViewNetMask": effective_netmask,
            "dhcpFlag": "0",
            "igmp_snoop_act_h": self._flag(
                radio="igmp_snoop_act",
            ),
            "igmp_quickleave_act_h": self._flag(
                radio="igmp_quickleave_act",
            ),
            "dhcpTypeRadio": dhcp_mode,
            "StartIp": UNSPECIFIED_IPV4,
            "PoolSize": "0",
            "CommitFirwall": "0",
            "dhcp_LeaseTime": "0",
            "PrimaryDns": UNSPECIFIED_IPV4,
            "SecondDns": UNSPECIFIED_IPV4,
            "ServerIp": "0",
            "MLG_DNSServer1_LANSetup": dns.primary.mode.value,
            "MLG_DNSServer2_LANSetup": dns.secondary.mode.value,
            **self._conditional_pool(
                number="",
                suffix="",
                primary=primary,
                secondary=secondary,
            ),
            **self._conditional_pool(
                number="2",
                suffix="_2",
                primary=primary,
                secondary=secondary,
            ),
        }
        if dhcp_mode == DHCP_SERVER:
            fields |= (
                self._form.values("StartIp", "PoolSize", "dhcp_LeaseTime")
                if pool is None
                else dict(zip(("StartIp", "PoolSize", "dhcp_LeaseTime"), pool, strict=True))
            )
            fields |= {"PrimaryDns": primary, "SecondDns": secondary}
        elif dhcp_mode == DHCP_RELAY:
            fields["ServerIp"] = self._form.value(
                name="ServerIp",
            )
        return fields

    def _dhcp_mode(self) -> str:
        return (
            self._form.value(
                name="dhcpTypeRadio",
            )
            or DHCP_DISABLED
        )

    def _flag(
        self,
        radio: str,
    ) -> str:
        return (
            "1"
            if self._form.is_checked(
                name=radio,
                position=1,
            )
            else "0"
        )

    def _read_server(
        self,
        select: str,
        field: str,
        position: str,
    ) -> DnsServer:
        mode = DnsMode(
            value=self._form.value(
                name=select,
            ),
        )
        address = (
            self._form.value(
                name=field,
            )
            if mode is DnsMode.MANUAL
            else self._automatic_address(
                mode=mode,
                position=position,
                lan_ip=self._form.value(name="uiViewIPAddr"),
            )
        )
        return DnsServer.model_validate(
            obj={"mode": mode, "address": address},
        )

    def _address(
        self,
        server: DnsServer,
        position: str,
        lan_ip: str,
    ) -> str:
        if server.mode is DnsMode.MANUAL:
            return str(
                object=server.address,
            )
        return self._automatic_address(
            mode=server.mode,
            position=position,
            lan_ip=lan_ip,
        )

    def _automatic_address(
        self,
        mode: DnsMode,
        position: str,
        lan_ip: str,
    ) -> str:
        if mode is DnsMode.ISP:
            address = find_required(
                pattern=ISP_DNS_PATTERN.format(
                    position=position,
                ),
                page=self.page,
                description="el DNS del proveedor",
            )
            return (
                address
                if address not in {"", "N/A", "no attribute information"}
                else UNSPECIFIED_IPV4
            )
        return lan_ip if mode is DnsMode.ROUTER_PROXY else UNSPECIFIED_IPV4

    def _conditional_pool(
        self,
        number: str,
        suffix: str,
        primary: str,
        secondary: str,
    ) -> dict[str, str]:
        source = f"ConSer{number}"
        target = f"conser{number}"
        enabled = self._form.is_checked(
            name=f"dhcp{source}TypeRadio",
            position=1,
        )
        fields = {
            f"dhcp{source}Active": "Yes" if enabled else "No",
            **{
                f"{target}{name}": UNSPECIFIED_IPV4
                for name in ("Start", "End", "SubMask", "Gateway", "DNS1", "DNS2")
            },
            f"{target}Otp60": "0",
            f"{target}Otp60Type": self._form.value(
                name=f"{source}Opt60Type",
            )
            or "0",
            f"{target}VendorIdEx": self._form.value(
                name=f"{source}VendorIdExRadio",
            )
            or "0",
            f"dhcpOption240Active{suffix}": self._option_state(
                radio=f"dhcpOption240Radio{suffix}",
            ),
            f"dhcpOption240Tag{suffix}": DHCP_OPTION_240,
            f"dhcpOption240Value{suffix}": self._encoded_option(
                field=f"dhcpOption240Value{suffix}",
            ),
            f"option240attrid{suffix}": find_required(
                pattern=OPTION_ATTRIBUTE_PATTERN.format(
                    field=f"option240attrid{suffix}",
                ),
                page=self.page,
                description="el atributo de la opción DHCP 240",
            ),
        }
        if enabled:
            fields |= {
                f"{target}Start": self._form.value(
                    name=f"{source}Start",
                ),
                f"{target}End": self._form.value(
                    name=f"{source}End",
                ),
                f"{target}SubMask": self._form.value(
                    name=f"{source}SubnetMask",
                ),
                f"{target}Gateway": self._form.value(
                    name=f"{source}Gateway",
                ),
                f"{target}DNS1": self._pool_dns(
                    field=f"{source}DNS1",
                    inherited=primary,
                ),
                f"{target}DNS2": self._pool_dns(
                    field=f"{source}DNS2",
                    inherited=secondary,
                ),
                f"{target}Otp60": self._form.value(
                    name=f"{source}Opt60",
                ),
                f"dhcpOption77Active{suffix}": self._option_state(
                    radio=f"dhcpOption77Radio{suffix}",
                ),
                f"{target}Otp77": self._encoded_option(
                    field=f"{source}Opt77",
                ),
            }
        return fields

    def _pool_dns(
        self,
        field: str,
        inherited: str,
    ) -> str:
        return (
            inherited
            if self._form.is_disabled(
                name=field,
            )
            else self._form.value(
                name=field,
            )
        )

    def _option_state(
        self,
        radio: str,
    ) -> str:
        state = find_required(
            pattern=OPTION_ENABLED_PATTERN.format(
                radio=radio,
            ),
            page=self.page,
            description=f"el estado de {radio}",
        )
        return "Yes" if state == "Yes" else "No"

    def _encoded_option(
        self,
        field: str,
    ) -> str:
        return find_required(
            pattern=OPTION_VALUE_PATTERN.format(
                field=field,
            ),
            page=self.page,
            description=f"el valor de {field}",
        )
