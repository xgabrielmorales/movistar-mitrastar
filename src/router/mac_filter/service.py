import re
from collections.abc import Callable
from dataclasses import dataclass

from router.common.confirmation import confirm_change
from router.common.gateway import RouterGateway
from router.common.html import HtmlForm
from router.common.schemas import FormSubmission, WifiBand, normalize_device_mac, normalize_mac
from router.mac_filter.constants import (
    ACTION_ADD,
    ACTION_DELETE,
    ACTION_SELECT_SSID,
    ACTION_SET_MODE,
    MAC_LIST_PATH,
    MAC_PATTERN,
    MAX_MACS,
)
from router.mac_filter.exceptions import (
    EmptyAllowListError,
    MacAlreadyFilteredError,
    MacFilterLimitError,
    MacNotFilteredError,
)
from router.mac_filter.schemas import MacFilter, MacFilterMode, MacFilterTarget

FILTER_PATHS = {
    WifiBand.GHZ_2_4: "/cgi-bin/wlan_MACAuthentication.cgi",
    WifiBand.GHZ_5: "/cgi-bin/wlan5_MACAuthentication.cgi",
}


@dataclass(
    frozen=True,
)
class MacFilterService:
    gateway: RouterGateway

    def get(
        self,
        target: MacFilterTarget,
    ) -> MacFilter:
        path = FILTER_PATHS[target.band]
        form = HtmlForm(
            page=self.gateway.get_page(
                path=path,
            ),
        )
        mode = MacFilterMode(
            value=form.value(
                name=f"FltMacMode{target.ssid_index}",
            )
            or MacFilterMode.DISABLED,
        )
        self.gateway.select(
            path=path,
            fields={
                "wlSsidIdx": str(
                    object=target.ssid_index,
                ),
                "wlanWEPFlag": ACTION_SELECT_SSID,
            },
        )
        page = self.gateway.get_page(
            path=MAC_LIST_PATH.format(
                mode=mode.value,
            ),
        )
        macs = dict.fromkeys(
            normalize_mac(
                value=mac,
            )
            for mac in re.findall(
                pattern=MAC_PATTERN,
                string=page,
            )
        )
        return MacFilter(
            target=target,
            mode=mode,
            macs=list(macs),
        )

    def set_mode(
        self,
        target: MacFilterTarget,
        mode: MacFilterMode,
    ) -> FormSubmission:
        if (
            mode is MacFilterMode.ALLOW
            and not self.get(
                target=target,
            ).macs
        ):
            ERROR_MSG = "Con la lista vacía, el modo ALLOW dejaría a todos los dispositivos sin WiFi."
            raise EmptyAllowListError(ERROR_MSG)
        return self._submit(
            target=target,
            fields={"wlFltMacMode": mode.value, "wlanWEPFlag": ACTION_SET_MODE, "disableWPS": "1"},
            is_applied=lambda current: current.mode is mode,
        )

    def add(
        self,
        target: MacFilterTarget,
        mac: str,
    ) -> FormSubmission:
        address = normalize_device_mac(
            value=mac,
        )
        current = self.get(
            target=target,
        )
        if address in current.macs:
            ERROR_MSG = f"{address} ya está en el filtro."
            raise MacAlreadyFilteredError(ERROR_MSG)
        if len(current.macs) >= MAX_MACS:
            ERROR_MSG = f"El filtro admite como máximo {MAX_MACS} direcciones."
            raise MacFilterLimitError(ERROR_MSG)
        return self._submit(
            target=target,
            fields={"wlanWEPFlag": ACTION_ADD, "MACAddr": address},
            is_applied=lambda updated: address in updated.macs,
        )

    def remove(
        self,
        target: MacFilterTarget,
        mac: str,
    ) -> FormSubmission:
        address = normalize_device_mac(
            value=mac,
        )
        current = self.get(
            target=target,
        )
        if address not in current.macs:
            ERROR_MSG = f"{address} no está en el filtro."
            raise MacNotFilteredError(ERROR_MSG)
        empties_allow_list = current.mode is MacFilterMode.ALLOW and target.ssid_index == 0 and len(current.macs) == 1
        return self._submit(
            target=target,
            fields={
                "delMAC": address,
                "wlanWEPFlag": ACTION_DELETE,
                "disableWPS": "0" if empties_allow_list else "1",
            },
            is_applied=lambda updated: address not in updated.macs,
        )

    def _submit(
        self,
        target: MacFilterTarget,
        fields: dict[str, str],
        is_applied: Callable[[MacFilter], bool],
    ) -> FormSubmission:
        submission = self.gateway.submit(
            path=FILTER_PATHS[target.band],
            fields={
                "saveflag": "1",
                "wlSsidIdx": str(
                    object=target.ssid_index,
                ),
                **fields,
            },
        )
        if submission.sent:
            confirm_change(
                is_applied=lambda: is_applied(
                    self.get(
                        target=target,
                    )
                ),
                description="filtro MAC",
            )
        return submission
