from dataclasses import dataclass
from ipaddress import IPv4Address

from router.common.confirmation import confirm_change
from router.common.constants import UNSPECIFIED_IPV4
from router.common.gateway import RouterGateway
from router.common.html import HtmlForm
from router.common.schemas import FormSubmission
from router.dhcp.schemas import DhcpConfig, DhcpMode, DhcpPool
from router.dns.constants import DHCP_DISABLED, DHCP_SERVER, LAN_SETUP_PATH
from router.dns.lan_form import LanForm


@dataclass(
    frozen=True,
)
class DhcpService:
    gateway: RouterGateway

    def get(self) -> DhcpConfig:
        form = HtmlForm(
            page=self.gateway.get_page(
                path=LAN_SETUP_PATH,
            ),
        )
        first_ip = IPv4Address(
            address=form.value(
                name="StartIp",
            )
            or UNSPECIFIED_IPV4,
        )
        size = int(
            form.value(
                name="PoolSize",
            )
            or "0"
        )
        return DhcpConfig(
            mode=DhcpMode(
                value=form.value(
                    name="dhcpTypeRadio",
                )
                or DHCP_DISABLED,
            ),
            first_ip=first_ip,
            last_ip=first_ip + max(size - 1, 0),
            lease_seconds=int(
                form.value(
                    name="dhcp_LeaseTime",
                )
                or "0"
            ),
        )

    def enable(
        self,
        pool: DhcpPool | None = None,
    ) -> FormSubmission:
        settings = pool if pool is not None else DhcpPool()
        return self._apply(
            mode=DHCP_SERVER,
            pool=(
                str(object=settings.first_ip),
                str(object=settings.size),
                str(object=settings.lease_seconds),
            ),
        )

    def disable(self) -> FormSubmission:
        return self._apply(
            mode=DHCP_DISABLED,
            pool=None,
        )

    def _apply(
        self,
        mode: str,
        pool: tuple[str, str, str] | None,
    ) -> FormSubmission:
        form = LanForm(
            page=self.gateway.get_page(
                path=LAN_SETUP_PATH,
            ),
        )
        submission = self.gateway.submit(
            path=LAN_SETUP_PATH,
            fields=form.submission_fields(
                dns=form.read_dns(),
                dhcp_mode=mode,
                pool=pool,
            ),
        )
        if submission.sent:
            confirm_change(
                is_applied=lambda: self.get().mode.value == mode,
                description="servidor DHCP",
            )
        return submission
