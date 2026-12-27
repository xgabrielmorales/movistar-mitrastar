from typing import Annotated

import typer
from pydantic import SecretStr

from cli.common.constants import MODIFY, READ
from cli.common.options import ApplyOption, BandArgument
from cli.common.output import show
from cli.common.session import change, query
from router.wifi.schemas import WifiUpdate

app = typer.Typer(
    help="Red WiFi principal de cada banda.",
    no_args_is_help=True,
)


@app.command(
    name="show",
    help="Muestra la red de una banda.",
    rich_help_panel=READ,
)
def show_wifi(
    band: BandArgument,
) -> None:
    show(
        item=query(
            operation=lambda router: router.wifi.get(
                band=band,
            ),
        ),
    )


@app.command(
    name="set",
    help="Cambia nombre, clave, canal o visibilidad.",
    rich_help_panel=MODIFY,
)
def set_wifi(
    band: BandArgument,
    ssid: Annotated[
        str | None,
        typer.Option(
            help="Nombre de la red.",
        ),
    ] = None,
    channel: Annotated[
        int | None,
        typer.Option(
            min=0,
            help="Canal; 0 es automático.",
        ),
    ] = None,
    change_password: Annotated[
        bool,
        typer.Option(
            "--change-password",
            help="Pide una clave nueva.",
        ),
    ] = False,
    enabled: Annotated[
        bool | None,
        typer.Option(
            help="Enciende o apaga la red.",
        ),
    ] = None,
    hidden: Annotated[
        bool | None,
        typer.Option(
            help="Oculta o muestra el nombre.",
        ),
    ] = None,
    apply: ApplyOption = False,
) -> None:
    password = (
        SecretStr(
            secret_value=typer.prompt(
                text="Nueva clave WiFi",
                hide_input=True,
                confirmation_prompt="Repite la clave",
            ),
        )
        if change_password
        else None
    )
    changes = WifiUpdate(
        ssid=ssid,
        password=password,
        channel=channel,
        enabled=enabled,
        hidden=hidden,
    )
    change(
        operation=lambda router: router.wifi.update(
            band=band,
            changes=changes,
        ),
        apply=apply,
    )
