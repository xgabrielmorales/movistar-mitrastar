from contextlib import suppress
from dataclasses import dataclass, field
from types import TracebackType
from typing import Self

from router.auth.service import AuthService
from router.backup.service import BackupService
from router.common.exceptions import RouterConnectionError
from router.common.gateway import RouterGateway
from router.common.http import RouterHttp
from router.common.settings import RouterSettings
from router.devices.service import DevicesService
from router.dhcp.service import DhcpService
from router.dmz.service import DmzService
from router.dns.service import DnsService
from router.lan.service import LanService
from router.mac_filter.service import MacFilterService
from router.opah.service import OpahService
from router.overview.service import OverviewService
from router.port_forwarding.service import PortForwardingService
from router.static_dhcp.service import StaticDhcpService
from router.status.service import StatusService
from router.system.service import SystemService
from router.wan.service import WanService
from router.wifi.service import WifiService


@dataclass
class RouterClient:
    settings: RouterSettings
    dry_run: bool = False
    _http: RouterHttp = field(
        init=False,
        repr=False,
    )
    _auth: AuthService = field(
        init=False,
        repr=False,
    )
    devices: DevicesService = field(
        init=False,
        repr=False,
    )
    status: StatusService = field(
        init=False,
        repr=False,
    )
    dns: DnsService = field(
        init=False,
        repr=False,
    )
    dhcp: DhcpService = field(
        init=False,
        repr=False,
    )
    lan: LanService = field(
        init=False,
        repr=False,
    )
    static_dhcp: StaticDhcpService = field(
        init=False,
        repr=False,
    )
    port_forwarding: PortForwardingService = field(
        init=False,
        repr=False,
    )
    dmz: DmzService = field(
        init=False,
        repr=False,
    )
    mac_filter: MacFilterService = field(
        init=False,
        repr=False,
    )
    wifi: WifiService = field(
        init=False,
        repr=False,
    )
    wan: WanService = field(
        init=False,
        repr=False,
    )
    system: SystemService = field(
        init=False,
        repr=False,
    )
    backup: BackupService = field(
        init=False,
        repr=False,
    )
    opah: OpahService = field(
        init=False,
        repr=False,
    )
    overview: OverviewService = field(
        init=False,
        repr=False,
    )

    def __post_init__(self) -> None:
        self._http = RouterHttp(
            base_url=self.settings.base_url,
            certificate_sha256=self.settings.certificate_sha256,
        )
        self._auth = AuthService(
            http=self._http,
            password=self.settings.password,
        )
        gateway = RouterGateway(
            http=self._http,
            authenticator=self._auth,
            dry_run=self.dry_run,
        )

        self.devices = DevicesService(
            gateway=gateway,
            known_devices=self.settings.known_devices,
        )
        self.status = StatusService(
            gateway=gateway,
        )
        self.dns = DnsService(
            gateway=gateway,
        )
        self.dhcp = DhcpService(
            gateway=gateway,
        )
        self.lan = LanService(
            gateway=gateway,
        )
        self.static_dhcp = StaticDhcpService(
            gateway=gateway,
        )
        self.port_forwarding = PortForwardingService(
            gateway=gateway,
        )
        self.dmz = DmzService(
            gateway=gateway,
        )
        self.mac_filter = MacFilterService(
            gateway=gateway,
        )
        self.wifi = WifiService(
            gateway=gateway,
        )
        self.wan = WanService(
            gateway=gateway,
        )
        self.system = SystemService(
            gateway=gateway,
        )
        self.backup = BackupService(
            gateway=gateway,
            key=self.settings.backup_key,
        )
        self.opah = OpahService(
            backup=self.backup,
            system=self.system,
        )
        self.overview = OverviewService(
            gateway=gateway,
            status=self.status,
            wan=self.wan,
            dns=self.dns,
            static_dhcp=self.static_dhcp,
            port_forwarding=self.port_forwarding,
            dmz=self.dmz,
            wifi=self.wifi,
            devices=self.devices,
        )

    def __enter__(self) -> Self:
        self._auth.login()
        return self

    def __exit__(
        self,
        exception_type: type[BaseException] | None,
        exception: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.close()

    def close(self) -> None:
        with suppress(RouterConnectionError):
            self._auth.logout()
        self._http.close()
