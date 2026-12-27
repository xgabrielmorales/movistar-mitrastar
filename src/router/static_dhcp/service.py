import re
from dataclasses import dataclass
from ipaddress import IPv4Address, IPv4Interface

from router.common.confirmation import confirm_change
from router.common.gateway import RouterGateway
from router.common.html import ElementTexts, HtmlForm, is_icon_active
from router.common.schemas import FormSubmission, normalize_device_mac
from router.static_dhcp.constants import (
    LEASE_LIST_PATH,
    LEASE_POSITION_PATTERN,
    MAX_LEASES,
    NEW_LEASE_FORM_PATH,
    NO_ENTRY,
    STATIC_DHCP_PATH,
)
from router.static_dhcp.exceptions import (
    StaticLeaseConflictError,
    StaticLeaseLimitError,
    StaticLeaseNotFoundError,
)
from router.static_dhcp.schemas import LanNetwork, StaticLease, StaticLeaseRequest


@dataclass(
    frozen=True,
)
class StaticDhcpService:
    gateway: RouterGateway

    def list_leases(self) -> list[StaticLease]:
        page = self.gateway.get_page(
            path=LEASE_LIST_PATH,
        )
        texts = ElementTexts(
            page=page,
        ).texts
        return [
            StaticLease(
                position=int(position),
                mac=texts[f"StaticDHCP_MACAddr_value_{position}"],
                ip=IPv4Address(
                    address=texts[f"StaticDHCP_IPAddr_value_{position}"],
                ),
                active=is_icon_active(
                    page=page,
                    icon_id=f"StaticDHCP_Status_icon_{position}",
                ),
            )
            for position in re.findall(
                pattern=LEASE_POSITION_PATTERN,
                string=page,
            )
        ]

    def is_enabled(self) -> bool:
        return HtmlForm(
            page=self.gateway.get_page(
                path=STATIC_DHCP_PATH,
            ),
        ).is_checked(
            name="staticCheckbox",
        )

    def set_enabled(
        self,
        enabled: bool,
    ) -> FormSubmission:
        submission = self.gateway.submit(
            path=STATIC_DHCP_PATH,
            fields={"staticDhcpEnable": "1" if enabled else "0", "delnum": NO_ENTRY},
        )
        if submission.sent:
            confirm_change(
                is_applied=lambda: self.is_enabled() is enabled,
                description="estado del DHCP estático",
            )
        return submission

    def assign(
        self,
        mac: str,
        ip: IPv4Address,
        active: bool = True,
    ) -> FormSubmission:
        request = StaticLeaseRequest(
            mac=mac,
            ip=ip,
            active=active,
        )
        leases = self.list_leases()
        existing = next((lease for lease in leases if lease.mac == request.mac), None)
        form = HtmlForm(
            page=self.gateway.get_page(
                path=NEW_LEASE_FORM_PATH,
            ),
        )
        self._validate(
            request=request,
            leases=leases,
            existing=existing,
            form=form,
        )

        fields = {
            "editFlag": "0" if existing is None else "1",
            "addFlag": "1" if existing is None else "0",
            "editNum": ""
            if existing is None
            else str(
                object=existing.position,
            ),
            "delnum": NO_ENTRY,
            "active": "1" if request.active else "0",
            "IpAddr": str(
                object=request.ip,
            ),
            "MACAddr": request.mac,
        }
        if existing is None:
            fields["emptyEntry"] = form.value(
                name="emptyEntry",
            )

        submission = self.gateway.submit(
            path=STATIC_DHCP_PATH,
            fields=fields,
        )
        if submission.sent:
            confirm_change(
                is_applied=lambda: any(
                    (lease.mac, lease.ip, lease.active) == (request.mac, request.ip, request.active)
                    for lease in self.list_leases()
                ),
                description=f"IP estática {request.ip} para {request.mac}",
            )
        return submission

    def remove(
        self,
        mac: str,
    ) -> FormSubmission:
        target = normalize_device_mac(
            value=mac,
        )
        lease = next((lease for lease in self.list_leases() if lease.mac == target), None)
        if lease is None:
            ERROR_MSG = f"No hay una IP estática asignada a {target}."
            raise StaticLeaseNotFoundError(ERROR_MSG)

        submission = self.gateway.submit(
            path=STATIC_DHCP_PATH,
            fields={
                "addFlag": "0",
                "editFlag": "0",
                "delnum": str(
                    object=lease.position,
                ),
            },
        )
        if submission.sent:
            confirm_change(
                is_applied=lambda: all(lease.mac != target for lease in self.list_leases()),
                description=f"borrado de la IP estática de {target}",
            )
        return submission

    def _validate(
        self,
        request: StaticLeaseRequest,
        leases: list[StaticLease],
        existing: StaticLease | None,
        form: HtmlForm,
    ) -> None:
        network = LanNetwork(
            router=IPv4Interface(
                address=f"{form.value(name='uiViewIPAddr')}/{form.value(name='uiViewNetMask')}",
            ),
        )
        if not network.accepts(
            ip=request.ip,
        ):
            ERROR_MSG = f"{request.ip} no es una IP utilizable en la red {network.router.network}."
            raise StaticLeaseConflictError(ERROR_MSG)
        if any(lease.ip == request.ip and lease.mac != request.mac for lease in leases):
            ERROR_MSG = f"La IP {request.ip} ya está reservada para otro dispositivo."
            raise StaticLeaseConflictError(ERROR_MSG)
        if existing is None and len(leases) >= MAX_LEASES:
            ERROR_MSG = f"El router admite como máximo {MAX_LEASES} IP estáticas."
            raise StaticLeaseLimitError(ERROR_MSG)
