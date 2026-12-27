from pathlib import Path
from typing import Annotated

import typer
from pydantic import SecretStr

from cli.common.constants import TOOLS
from cli.common.output import progress
from cli.common.session import query
from router.backup.crypto import decrypt, encrypt, require_key
from router.common.settings import BackupSettings

app = typer.Typer(
    help="Copia de seguridad del router: descargar, descifrar y recifrar.",
    no_args_is_help=True,
)

DestinationArgument = Annotated[
    Path,
    typer.Argument(
        dir_okay=False,
        writable=True,
        help="Fichero de salida.",
    ),
]
SourceArgument = Annotated[
    Path,
    typer.Argument(
        exists=True,
        dir_okay=False,
        readable=True,
        help="Fichero de entrada.",
    ),
]


def _backup_key() -> SecretStr:
    return require_key(
        key=BackupSettings.from_environment().backup_key,
    )


@app.command(
    name="save",
    help="Descarga el romfile.cfg cifrado del router.",
    rich_help_panel=TOOLS,
)
def save_backup(
    destination: DestinationArgument,
) -> None:
    romfile = query(
        operation=lambda router: router.backup.download(),
    )
    destination.write_bytes(data=romfile)
    progress.print(f"Guardado {len(romfile)} bytes en {destination}.")


@app.command(
    name="decrypt",
    help="Descifra un romfile.cfg a config.xml (sin conectarse al router).",
    rich_help_panel=TOOLS,
)
def decrypt_backup(
    source: SourceArgument,
    destination: DestinationArgument,
) -> None:
    config_xml = decrypt(
        romfile=source.read_bytes(),
        key=_backup_key(),
    )
    destination.write_bytes(data=config_xml)
    progress.print(f"Descifrado {len(config_xml)} bytes en {destination}.")


@app.command(
    name="encrypt",
    help="Recifra un config.xml a romfile.cfg para restaurarlo (sin conectarse al router).",
    rich_help_panel=TOOLS,
)
def encrypt_backup(
    source: SourceArgument,
    destination: DestinationArgument,
) -> None:
    romfile = encrypt(
        config_xml=source.read_bytes(),
        key=_backup_key(),
    )
    destination.write_bytes(data=romfile)
    progress.print(f"Cifrado {len(romfile)} bytes en {destination}.")
