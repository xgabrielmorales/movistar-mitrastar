from dataclasses import dataclass
from ipaddress import IPv4Address

from router.common.confirmation import confirm_change
from router.common.constants import UNSPECIFIED_IPV4
from router.common.gateway import RouterGateway
from router.common.html import HtmlForm
from router.common.schemas import FormSubmission
from router.dmz.constants import DMZ_PAGE_PATH, DMZ_PATH
from router.dmz.schemas import DmzConfig


@dataclass(
    frozen=True,
)
class DmzService:
    gateway: RouterGateway

    def get(self) -> DmzConfig:
        address = self._read_form().value(
            name="dmzHostIP",
        )
        return DmzConfig(
            host=None
            if address in {"", UNSPECIFIED_IPV4}
            else IPv4Address(
                address=address,
            ),
        )

    def enable(
        self,
        host: IPv4Address,
    ) -> FormSubmission:
        return self._update(
            config=DmzConfig(
                host=host,
            ),
        )

    def disable(self) -> FormSubmission:
        return self._update(
            config=DmzConfig(
                host=None,
            ),
        )

    def _read_form(self) -> HtmlForm:
        return HtmlForm(
            page=self.gateway.get_page(
                path=DMZ_PAGE_PATH,
            ),
        )

    def _update(
        self,
        config: DmzConfig,
    ) -> FormSubmission:
        submission = self.gateway.submit(
            path=DMZ_PATH,
            fields={
                "reloadFlag": "1",
                "dmzFlag": "1",
                "dmz_active": "Yes" if config.enabled else "No",
                "dmzHostIP": str(
                    object=config.host or UNSPECIFIED_IPV4,
                ),
                "dmz_index": self._read_form().value(
                    name="DMZ_Index",
                ),
            },
        )
        if submission.sent:
            confirm_change(
                is_applied=lambda: self.get() == config,
                description="DMZ",
            )
        return submission
