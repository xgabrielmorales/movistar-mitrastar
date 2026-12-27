from ipaddress import IPv4Address
from typing import Annotated

import typer

from cli.common.constants import MODIFY, READ
from cli.common.options import ApplyOption, parse_ip
from cli.common.output import show
from cli.common.session import change, query

app = typer.Typer(
    help="Equipo expuesto por completo a internet.",
    no_args_is_help=True,
)


@app.command(
    name="show",
    help="Muestra el equipo en la DMZ.",
    rich_help_panel=READ,
)
def show_dmz() -> None:
    show(
        item=query(
            operation=lambda router: router.dmz.get(),
        ),
    )


@app.command(
    name="on",
    help="Expone un equipo a internet.",
    rich_help_panel=MODIFY,
)
def enable_dmz(
    host: Annotated[
        IPv4Address,
        typer.Argument(
            parser=parse_ip,
            metavar="IP",
            help="Equipo que se expone.",
        ),
    ],
    apply: ApplyOption = False,
) -> None:
    change(
        operation=lambda router: router.dmz.enable(
            host=host,
        ),
        apply=apply,
    )


@app.command(
    name="off",
    help="Desactiva la DMZ.",
    rich_help_panel=MODIFY,
)
def disable_dmz(
    apply: ApplyOption = False,
) -> None:
    change(
        operation=lambda router: router.dmz.disable(),
        apply=apply,
    )
