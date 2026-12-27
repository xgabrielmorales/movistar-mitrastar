from ipaddress import IPv4Address
from typing import Annotated

import typer

from cli.common.constants import MODIFY, READ
from cli.common.options import ApplyOption, parse_ip
from cli.common.output import show
from cli.common.session import change, query
from router.dhcp.constants import MAX_POOL_SIZE
from router.dhcp.schemas import DhcpPool

app = typer.Typer(
    help="Servidor DHCP que reparte IP a los dispositivos.",
    no_args_is_help=True,
)


@app.command(
    name="show",
    help="Muestra el estado y el rango del servidor DHCP.",
    rich_help_panel=READ,
)
def show_dhcp() -> None:
    show(
        item=query(
            operation=lambda router: router.dhcp.get(),
        ),
    )


@app.command(
    name="enable",
    help="Enciende el servidor DHCP (valores de fábrica por defecto).",
    rich_help_panel=MODIFY,
)
def enable_dhcp(
    first_ip: Annotated[
        IPv4Address | None,
        typer.Option(
            parser=parse_ip,
            help="Primera IP del rango (por defecto 10.10.10.2).",
        ),
    ] = None,
    size: Annotated[
        int | None,
        typer.Option(
            min=1,
            max=MAX_POOL_SIZE,
            help="Número de direcciones del rango (por defecto 100).",
        ),
    ] = None,
    lease_seconds: Annotated[
        int | None,
        typer.Option(
            min=60,
            help="Duración de la concesión en segundos (por defecto 86400).",
        ),
    ] = None,
    apply: ApplyOption = False,
) -> None:
    overrides = {
        name: value
        for name, value in (
            ("first_ip", first_ip),
            ("size", size),
            ("lease_seconds", lease_seconds),
        )
        if value is not None
    }
    change(
        operation=lambda router: router.dhcp.enable(
            pool=DhcpPool.model_validate(
                obj=overrides,
            ),
        ),
        apply=apply,
    )


@app.command(
    name="disable",
    help="Apaga el servidor DHCP (el router deja de repartir IP).",
    rich_help_panel=MODIFY,
)
def disable_dhcp(
    apply: ApplyOption = False,
) -> None:
    change(
        operation=lambda router: router.dhcp.disable(),
        apply=apply,
    )
