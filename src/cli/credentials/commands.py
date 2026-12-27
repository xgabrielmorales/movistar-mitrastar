import json
from typing import Annotated

import typer
from pydantic import BaseModel, SecretStr
from rich.console import Console
from rich.table import Table

from cli.common.constants import SECRET_MASK, TOOLS
from cli.common.options import JsonOption
from cli.common.session import query
from router.backup.schemas import RouterCredentials

app = typer.Typer(
    help="Credenciales guardadas en el router, extraídas de su copia de seguridad.",
    no_args_is_help=True,
)
console = Console()

RevealOption = Annotated[
    bool,
    typer.Option(
        "--reveal",
        help="Muestra las contraseñas en claro en vez de enmascararlas.",
    ),
]


def _secret(
    value: SecretStr,
    reveal: bool,
) -> str:
    return value.get_secret_value() if reveal else SECRET_MASK


def _as_dict(
    credentials: RouterCredentials,
    reveal: bool,
) -> object:
    def convert(
        value: object,
    ) -> object:
        if isinstance(value, SecretStr):
            return _secret(value=value, reveal=reveal)
        if isinstance(value, list):
            return [convert(value=item) for item in value]
        if isinstance(value, BaseModel):
            return {name: convert(value=field) for name, field in value}
        return value

    return convert(value=credentials)


def _render(
    credentials: RouterCredentials,
    reveal: bool,
) -> None:
    accounts = Table(title="Cuentas locales (panel y SSH root)")
    for column in ("Usuario", "Contraseña", "Privilegio", "Activa"):
        accounts.add_column(column)
    for account in credentials.accounts:
        accounts.add_row(
            account.username,
            _secret(value=account.password, reveal=reveal),
            "superusuario" if account.superuser else "limitado",
            "sí" if account.enabled else "no",
        )
    console.print(accounts)

    console.print(
        f"\n[bold]PPPoE (internet)[/bold]\n"
        f"  usuario:    {credentials.pppoe.username}\n"
        f"  contraseña: {_secret(value=credentials.pppoe.password, reveal=reveal)}",
    )

    wifi = Table(title="WiFi")
    for column in ("SSID", "Clave"):
        wifi.add_column(column)
    for network in credentials.wifi:
        wifi.add_row(network.ssid, _secret(value=network.passphrase, reveal=reveal))
    console.print(wifi)

    console.print(
        f"\n[bold]GPON y soporte[/bold]\n"
        f"  PLOAM:    {_secret(value=credentials.gpon.ploam_password, reveal=reveal)}\n"
        f"  soporte:  {_secret(value=credentials.gpon.support_password, reveal=reveal)}",
    )

    console.print(
        f"\n[bold]ACS / TR-069[/bold]\n"
        f"  usuario:                 {credentials.acs.username}\n"
        f"  contraseña:              {_secret(value=credentials.acs.password, reveal=reveal)}\n"
        f"  ConnectionRequest user:  {credentials.acs.connection_request_username}\n"
        f"  ConnectionRequest pass:  "
        f"{_secret(value=credentials.acs.connection_request_password, reveal=reveal)}",
    )

    voip = Table(title=f"VoIP / SIP ({credentials.voip.domain})")
    for column in ("Número", "Usuario SIP", "Contraseña SIP"):
        voip.add_column(column)
    for line in credentials.voip.lines:
        voip.add_row(
            line.directory_number,
            line.auth_username,
            _secret(value=line.auth_password, reveal=reveal),
        )
    console.print(voip)
    console.print(
        f"  registrar/proxy: {credentials.voip.registrar} (outbound {credentials.voip.outbound_proxy})",
    )


@app.command(
    name="show",
    help="Descarga el backup y muestra todas las credenciales.",
    rich_help_panel=TOOLS,
)
def show_credentials(
    reveal: RevealOption = False,
    as_json: JsonOption = False,
) -> None:
    credentials = query(
        operation=lambda router: router.backup.credentials(),
    )
    if as_json:
        typer.echo(
            message=json.dumps(
                obj=_as_dict(credentials=credentials, reveal=reveal),
                ensure_ascii=False,
                indent=2,
            ),
        )
        return
    _render(credentials=credentials, reveal=reveal)
