from pathlib import Path
from typing import Annotated

import typer

from cli.common.constants import MODIFY
from cli.common.options import ApplyOption
from cli.common.session import change

app = typer.Typer()


@app.command(
    help="Reinicia el router y corta la conexión.",
    rich_help_panel=MODIFY,
)
def reboot(
    apply: ApplyOption = False,
) -> None:
    change(
        operation=lambda router: router.system.reboot(),
        apply=apply,
    )


@app.command(
    help="Restaura una copia de seguridad del router.",
    rich_help_panel=MODIFY,
)
def restore(
    romfile: Annotated[
        Path,
        typer.Argument(
            exists=True,
            dir_okay=False,
            readable=True,
            help="Copia de seguridad.",
        ),
    ],
    apply: ApplyOption = False,
) -> None:
    change(
        operation=lambda router: router.system.restore_config(
            romfile=romfile,
        ),
        apply=apply,
    )
