from ipaddress import IPv4Address
from typing import Annotated

import typer

from cli.common.constants import MODIFY, READ
from cli.common.options import ApplyOption, parse_ip
from cli.common.output import show
from cli.common.session import change, query

app = typer.Typer(
    help="DNS que el router reparte a los dispositivos.",
    no_args_is_help=True,
)


@app.command(
    name="show",
    help="Muestra los DNS actuales.",
    rich_help_panel=READ,
)
def show_dns() -> None:
    show(
        item=query(
            operation=lambda router: router.dns.get(),
        ),
    )


@app.command(
    name="set",
    help="Reparte los DNS que indiques.",
    rich_help_panel=MODIFY,
)
def set_dns(
    primary: Annotated[
        IPv4Address,
        typer.Argument(
            parser=parse_ip,
            metavar="PRIMARIO",
            help="DNS principal.",
        ),
    ],
    secondary: Annotated[
        IPv4Address | None,
        typer.Argument(
            parser=parse_ip,
            metavar="SECUNDARIO",
            help="DNS de respaldo.",
        ),
    ] = None,
    apply: ApplyOption = False,
) -> None:
    change(
        operation=lambda router: router.dns.set_servers(
            primary=primary,
            secondary=secondary,
        ),
        apply=apply,
    )


@app.command(
    name="isp",
    help="Reparte los DNS del proveedor.",
    rich_help_panel=MODIFY,
)
def use_isp_dns(
    apply: ApplyOption = False,
) -> None:
    change(
        operation=lambda router: router.dns.use_isp_servers(),
        apply=apply,
    )


@app.command(
    name="proxy",
    help="Reparte el propio router como DNS.",
    rich_help_panel=MODIFY,
)
def use_router_dns(
    apply: ApplyOption = False,
) -> None:
    change(
        operation=lambda router: router.dns.use_router_as_proxy(),
        apply=apply,
    )
