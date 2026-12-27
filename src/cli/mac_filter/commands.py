from typing import Annotated

import typer

from cli.common.constants import MODIFY, READ
from cli.common.options import ApplyOption, BandArgument, MacArgument, SsidIndexOption
from cli.common.output import show
from cli.common.session import change, query
from cli.mac_filter.schemas import MacModeName
from router.mac_filter.schemas import MacFilterMode, MacFilterTarget

app = typer.Typer(
    help="Filtro de dispositivos WiFi por MAC.",
    no_args_is_help=True,
)


@app.command(
    name="show",
    help="Muestra el modo y las direcciones.",
    rich_help_panel=READ,
)
def show_mac_filter(
    band: BandArgument,
    ssid_index: SsidIndexOption = 0,
) -> None:
    target = MacFilterTarget(
        band=band,
        ssid_index=ssid_index,
    )
    show(
        item=query(
            operation=lambda router: router.mac_filter.get(
                target=target,
            ),
        ),
    )


@app.command(
    name="add",
    help="Añade un dispositivo a la lista.",
    rich_help_panel=MODIFY,
)
def add_mac(
    band: BandArgument,
    mac: MacArgument,
    ssid_index: SsidIndexOption = 0,
    apply: ApplyOption = False,
) -> None:
    target = MacFilterTarget(
        band=band,
        ssid_index=ssid_index,
    )
    change(
        operation=lambda router: router.mac_filter.add(
            target=target,
            mac=mac,
        ),
        apply=apply,
    )


@app.command(
    name="remove",
    help="Quita un dispositivo de la lista.",
    rich_help_panel=MODIFY,
)
def remove_mac(
    band: BandArgument,
    mac: MacArgument,
    ssid_index: SsidIndexOption = 0,
    apply: ApplyOption = False,
) -> None:
    target = MacFilterTarget(
        band=band,
        ssid_index=ssid_index,
    )
    change(
        operation=lambda router: router.mac_filter.remove(
            target=target,
            mac=mac,
        ),
        apply=apply,
    )


@app.command(
    name="mode",
    help="Desactiva el filtro, bloquea la lista o admite solo la lista.",
    rich_help_panel=MODIFY,
)
def set_mac_mode(
    band: BandArgument,
    mode: Annotated[
        MacModeName,
        typer.Argument(
            case_sensitive=False,
            help="Qué hacer con la lista.",
        ),
    ],
    ssid_index: SsidIndexOption = 0,
    apply: ApplyOption = False,
) -> None:
    target = MacFilterTarget(
        band=band,
        ssid_index=ssid_index,
    )
    change(
        operation=lambda router: router.mac_filter.set_mode(
            target=target,
            mode=MacFilterMode[mode.name],
        ),
        apply=apply,
    )
