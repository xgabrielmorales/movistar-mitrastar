from dataclasses import dataclass
from ipaddress import IPv4Address, IPv4Network

from router.common.gateway import RouterGateway
from router.common.schemas import FormSubmission
from router.dhcp.constants import DEFAULT_POOL_SIZE
from router.dns.constants import DHCP_SERVER, LAN_SETUP_PATH
from router.dns.lan_form import LanForm
from router.lan.exceptions import LanPoolError
from router.lan.schemas import LanAddressRequest, LanConfig


@dataclass(
    frozen=True,
)
class LanService:
    gateway: RouterGateway

    def get(self) -> LanConfig:
        ip, netmask = self._read_form().read_lan_address()
        return LanConfig(
            ip=IPv4Address(address=ip),
            netmask=IPv4Address(address=netmask),
        )

    def set_address(
        self,
        ip: IPv4Address,
        netmask: IPv4Address | None = None,
    ) -> FormSubmission:
        request = (
            LanAddressRequest(ip=ip)
            if netmask is None
            else LanAddressRequest(ip=ip, netmask=netmask)
        )
        form = self._read_form()
        dhcp_mode = form.current_dhcp_mode()
        pool = self._pool(request=request, form=form) if dhcp_mode == DHCP_SERVER else None
        return self.gateway.submit(
            path=LAN_SETUP_PATH,
            fields=form.submission_fields(
                dns=form.read_dns(),
                dhcp_mode=dhcp_mode,
                pool=pool,
                lan_ip=str(object=request.ip),
                lan_netmask=str(object=request.netmask),
            ),
            drops_connection=True,
        )

    def _read_form(self) -> LanForm:
        return LanForm(
            page=self.gateway.get_page(
                path=LAN_SETUP_PATH,
            ),
        )

    @staticmethod
    def _pool(
        request: LanAddressRequest,
        form: LanForm,
    ) -> tuple[str, str, str]:
        network = IPv4Network(
            address=f"{request.ip}/{request.netmask}",
            strict=False,
        )
        start = request.ip + 1
        size = form.current_pool_size() or DEFAULT_POOL_SIZE
        last = start + size - 1
        first_host = network.network_address + 1
        last_host = network.broadcast_address - 1
        if not (first_host <= start <= last <= last_host):
            ERROR_MSG = (
                "El pool DHCP actual no cabe en la nueva subred. "
                "Apaga el DHCP antes de cambiar la LAN o reduce el rango."
            )
            raise LanPoolError(ERROR_MSG)
        return (
            str(object=start),
            str(object=size),
            str(object=form.current_lease_seconds()),
        )
