from ipaddress import IPv4Address
from typing import Annotated

import typer

from cli.common.constants import MODIFY, READ
from cli.common.options import ApplyOption, parse_ip
from cli.common.output import progress, show
from cli.common.session import change, query

app = typer.Typer(
    help="Dirección IP del router en la LAN.",
    no_args_is_help=True,
)


@app.command(
    name="show",
    help="Muestra la IP y la máscara de la LAN.",
    rich_help_panel=READ,
)
def show_lan() -> None:
    show(
        item=query(
            operation=lambda router: router.lan.get(),
        ),
    )


@app.command(
    name="set",
    help="Cambia la IP del router en la LAN. Corta la conexión y cambia la IP de acceso.",
    rich_help_panel=MODIFY,
)
def set_lan(
    ip: Annotated[
        IPv4Address,
        typer.Argument(
            parser=parse_ip,
            metavar="IP",
            help="Nueva IP del router en la LAN.",
        ),
    ],
    netmask: Annotated[
        IPv4Address | None,
        typer.Option(
            parser=parse_ip,
            help="Máscara de red (por defecto 255.255.255.0).",
        ),
    ] = None,
    apply: ApplyOption = False,
) -> None:
    progress.print(
        f"Al aplicar, el router pasará a responder en {ip}: reconéctate a la red y "
        f"actualiza ROUTER_BASE_URL a https://{ip}:8000.",
        style="yellow",
    )
    change(
        operation=lambda router: router.lan.set_address(
            ip=ip,
            netmask=netmask,
        ),
        apply=apply,
    )
