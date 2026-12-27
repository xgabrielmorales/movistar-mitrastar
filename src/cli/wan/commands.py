from typing import Annotated

import typer
from pydantic import SecretStr

from cli.common.constants import MODIFY, READ
from cli.common.options import ApplyOption
from cli.common.output import show
from cli.common.session import change, query
from cli.wan.constants import DEFAULT_PPPOE_MTU, MAX_PPPOE_MTU, MIN_PPPOE_MTU
from router.wan.schemas import PppoeCredentials

app = typer.Typer(
    help="Conexión a internet: monopuesto o multipuesto.",
    no_args_is_help=True,
)


@app.command(
    name="show",
    help="Muestra el modo y los datos PPPoE.",
    rich_help_panel=READ,
)
def show_wan() -> None:
    show(
        item=query(
            operation=lambda router: router.wan.get(),
        ),
    )


@app.command(
    help="Deja el router como puente: sin internet hasta que otro equipo inicie PPPoE.",
    rich_help_panel=MODIFY,
)
def monopuesto(
    apply: ApplyOption = False,
) -> None:
    change(
        operation=lambda router: router.wan.enable_monopuesto(),
        apply=apply,
    )


@app.command(
    help="Devuelve PPPoE y NAT al router; pide las credenciales.",
    rich_help_panel=MODIFY,
)
def multipuesto(
    mtu: Annotated[
        int,
        typer.Option(
            min=MIN_PPPOE_MTU,
            max=MAX_PPPOE_MTU,
            help="MTU de la sesión PPPoE.",
        ),
    ] = DEFAULT_PPPOE_MTU,
    mru: Annotated[
        int,
        typer.Option(
            min=MIN_PPPOE_MTU,
            max=MAX_PPPOE_MTU,
            help="MRU de la sesión PPPoE.",
        ),
    ] = DEFAULT_PPPOE_MTU,
    apply: ApplyOption = False,
) -> None:
    credentials = PppoeCredentials(
        username=typer.prompt(
            text="Usuario PPPoE",
        ),
        password=SecretStr(
            secret_value=typer.prompt(
                text="Contraseña PPPoE",
                hide_input=True,
            ),
        ),
        mtu=mtu,
        mru=mru,
    )
    change(
        operation=lambda router: router.wan.enable_multipuesto(
            credentials=credentials,
        ),
        apply=apply,
    )
