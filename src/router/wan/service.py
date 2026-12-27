import re
from dataclasses import dataclass

from router.common.gateway import RouterGateway
from router.common.html import ElementTexts
from router.common.schemas import FormSubmission
from router.wan.constants import (
    CONNECTION_NAME_PATTERN,
    CONNECTIONS_PATH,
    EDIT_ARGUMENTS_PATTERN,
    EDIT_FORM_PATH,
    INTERNET_CONNECTION,
)
from router.wan.exceptions import WanConnectionNotFoundError, WanModeAlreadyActiveError
from router.wan.form import WanForm
from router.wan.schemas import PppoeCredentials, WanConfig, WanConnection, WanMode


@dataclass(
    frozen=True,
)
class WanService:
    gateway: RouterGateway

    def get(self) -> WanConfig:
        return self._read_form().read()

    def enable_monopuesto(self) -> FormSubmission:
        form = self._read_form()
        self._require_change(
            form=form,
            mode=WanMode.MONOPUESTO,
        )
        return self._submit(
            fields=form.monopuesto_fields(),
        )

    def enable_multipuesto(
        self,
        credentials: PppoeCredentials,
    ) -> FormSubmission:
        form = self._read_form()
        self._require_change(
            form=form,
            mode=WanMode.MULTIPUESTO,
        )
        return self._submit(
            fields=form.multipuesto_fields(
                credentials=credentials,
            ),
        )

    def _submit(
        self,
        fields: dict[str, str],
    ) -> FormSubmission:
        return self.gateway.submit(
            path=CONNECTIONS_PATH,
            fields=fields,
            drops_connection=True,
        )

    def _read_form(self) -> WanForm:
        connection = self._find_internet_connection()
        path = EDIT_FORM_PATH.format(
            wan_type=connection.wan_type,
            wan_ia=connection.wan_ia,
        )
        return WanForm(
            page=self.gateway.get_page(
                path=path,
            ),
            connection=connection,
        )

    def _find_internet_connection(self) -> WanConnection:
        page = self.gateway.get_page(
            path=CONNECTIONS_PATH,
        )
        texts = ElementTexts(
            page=page,
        ).texts
        for position in re.findall(
            pattern=CONNECTION_NAME_PATTERN,
            string=page,
        ):
            arguments = re.search(
                pattern=EDIT_ARGUMENTS_PATTERN.format(
                    position=position,
                ),
                string=page,
            )
            if texts[f"MLG_GPONWanName_{position}"] == INTERNET_CONNECTION and arguments is not None:
                wan_type, *identifiers = arguments.groups()
                return WanConnection(
                    name=INTERNET_CONNECTION,
                    wan_type=wan_type,
                    wan_ia=",".join(identifiers),
                )
        ERROR_MSG = f"El router no tiene una conexión WAN llamada {INTERNET_CONNECTION!r}."
        raise WanConnectionNotFoundError(ERROR_MSG)

    @staticmethod
    def _require_change(
        form: WanForm,
        mode: WanMode,
    ) -> None:
        if form.read().mode is mode:
            ERROR_MSG = f"El router ya está en modo {mode.name.lower()}."
            raise WanModeAlreadyActiveError(ERROR_MSG)
