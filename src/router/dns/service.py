from dataclasses import dataclass
from ipaddress import IPv4Address

from router.common.confirmation import confirm_change
from router.common.gateway import RouterGateway
from router.common.schemas import FormSubmission
from router.dns.constants import LAN_SETUP_PATH
from router.dns.exceptions import DhcpServerDisabledError
from router.dns.lan_form import LanForm
from router.dns.schemas import DnsConfig, DnsMode, DnsServer


@dataclass(
    frozen=True,
)
class DnsService:
    gateway: RouterGateway

    def get(self) -> DnsConfig:
        return self._read_form().read_dns()

    def set_servers(
        self,
        primary: IPv4Address,
        secondary: IPv4Address | None = None,
    ) -> FormSubmission:
        secondary_server = (
            DnsServer(
                mode=DnsMode.MANUAL,
                address=secondary,
            )
            if secondary
            else DnsServer(
                mode=DnsMode.NONE,
            )
        )
        return self.update(
            config=DnsConfig(
                primary=DnsServer(
                    mode=DnsMode.MANUAL,
                    address=primary,
                ),
                secondary=secondary_server,
            ),
        )

    def use_isp_servers(self) -> FormSubmission:
        return self.update(
            config=DnsConfig(
                primary=DnsServer(
                    mode=DnsMode.ISP,
                ),
                secondary=DnsServer(
                    mode=DnsMode.ISP,
                ),
            ),
        )

    def use_router_as_proxy(self) -> FormSubmission:
        return self.update(
            config=DnsConfig(
                primary=DnsServer(
                    mode=DnsMode.ROUTER_PROXY,
                ),
                secondary=DnsServer(
                    mode=DnsMode.NONE,
                ),
            ),
        )

    def update(
        self,
        config: DnsConfig,
    ) -> FormSubmission:
        form = self._read_form()
        if not form.dhcp_server_enabled:
            ERROR_MSG = "El servidor DHCP está apagado: el router no reparte DNS a los dispositivos."
            raise DhcpServerDisabledError(ERROR_MSG)

        submission = self.gateway.submit(
            path=LAN_SETUP_PATH,
            fields=form.fields_with_dns(
                dns=config,
            ),
        )
        if submission.sent:
            confirm_change(
                is_applied=lambda: self._matches(
                    expected=config,
                ),
                description="servidores DNS",
            )
        return submission

    def _read_form(self) -> LanForm:
        return LanForm(
            page=self.gateway.get_page(
                path=LAN_SETUP_PATH,
            ),
        )

    def _matches(
        self,
        expected: DnsConfig,
    ) -> bool:
        current = self.get()
        return all(
            actual.mode is wanted.mode and (wanted.mode is not DnsMode.MANUAL or actual.address == wanted.address)
            for actual, wanted in (
                (current.primary, expected.primary),
                (current.secondary, expected.secondary),
            )
        )
