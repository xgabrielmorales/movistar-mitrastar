from dataclasses import dataclass

from router.common.gateway import RouterGateway
from router.common.schemas import FormSubmission, WifiBand
from router.wifi.constants import SUPPORTED_SECURITY_MODES
from router.wifi.exceptions import DuplicateSsidError, InvalidChannelError, UnsupportedSecurityModeError
from router.wifi.forms import Wifi5Form, Wifi24Form, WifiForm
from router.wifi.schemas import WifiNetwork, WifiUpdate

FORMS: dict[WifiBand, type[WifiForm]] = {WifiBand.GHZ_2_4: Wifi24Form, WifiBand.GHZ_5: Wifi5Form}


@dataclass(
    frozen=True,
)
class WifiService:
    gateway: RouterGateway

    def get(
        self,
        band: WifiBand,
    ) -> WifiNetwork:
        return self._read_form(
            band=band,
        ).read()

    def update(
        self,
        band: WifiBand,
        changes: WifiUpdate,
    ) -> FormSubmission:
        form = self._read_form(
            band=band,
        )
        requested = {name: value for name, value in changes if value is not None}
        network = form.read().model_copy(
            update=requested,
        )
        self._validate(
            network=network,
            form=form,
        )
        return self.gateway.submit(
            path=form.path,
            fields=form.fields(
                network=network,
            ),
            drops_connection=True,
        )

    def _read_form(
        self,
        band: WifiBand,
    ) -> WifiForm:
        form_type = FORMS[band]
        return form_type(
            page=self.gateway.get_page(
                path=f"{form_type.path}?SSID_INDEX=0",
            ),
        )

    @staticmethod
    def _validate(
        network: WifiNetwork,
        form: WifiForm,
    ) -> None:
        if network.security not in SUPPORTED_SECURITY_MODES:
            ERROR_MSG = f"El SDK no modifica redes con seguridad {network.security!r}."
            raise UnsupportedSecurityModeError(ERROR_MSG)
        if network.channel not in network.available_channels:
            ERROR_MSG = f"Canal {network.channel} no disponible; opciones: {network.available_channels}."
            raise InvalidChannelError(ERROR_MSG)
        if network.ssid in form.other_ssids():
            ERROR_MSG = f"Otra red del router ya se llama {network.ssid!r}."
            raise DuplicateSsidError(ERROR_MSG)
