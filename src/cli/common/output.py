from collections.abc import Iterable, Sequence

import typer
from pydantic import BaseModel, TypeAdapter, ValidationError
from rich.console import Console
from rich.table import Table
from rich.text import Text

from cli.common.constants import (
    PYDANTIC_MESSAGE_PREFIX,
    SECRET_FIELDS,
    SECRET_MASK,
    SETTINGS_ENV_PREFIX,
)
from router import FormSubmission, RouterError, RouterSettings

console = Console()
progress = Console(
    stderr=True,
)


def show_submission(
    submission: FormSubmission,
) -> None:
    if submission.sent:
        console.print(
            "Cambio enviado.",
            style="bold green",
        )
    else:
        console.print(
            "Simulación: no se envió nada. Repite el comando con --apply para aplicarlo.",
            style="yellow",
        )
    typer.echo(
        message=f"POST {submission.path}",
    )
    for name, value in submission.fields.items():
        typer.echo(
            message=f"  {name} = {SECRET_MASK if name in SECRET_FIELDS and value else value}",
        )


def show(
    item: BaseModel,
) -> None:
    console.print_json(
        json=item.model_dump_json(),
    )


def show_list(
    items: Sequence[BaseModel],
    columns: Sequence[str],
    rows: Iterable[Sequence[object]],
    as_json: bool,
) -> None:
    if as_json:
        console.print_json(
            json=TypeAdapter(
                type=Sequence[BaseModel],
            )
            .dump_json(
                items,
                serialize_as_any=True,
            )
            .decode(),
        )
        return
    if not items:
        console.print("Ninguno.")
        return
    table = Table(*columns)
    for row in rows:
        table.add_row(
            *(
                Text(
                    text=str(
                        object=cell,
                    ),
                )
                for cell in row
            )
        )
    console.print(table)


def describe_error(
    error: RouterError | ValidationError,
) -> str:
    if isinstance(error, RouterError):
        return str(
            object=error,
        )
    is_settings_error = error.title == RouterSettings.__name__
    return "\n".join(
        ": ".join(
            [
                *(
                    f"{SETTINGS_ENV_PREFIX}{part}".upper()
                    if is_settings_error
                    else str(
                        object=part,
                    )
                    for part in detail["loc"][:1]
                ),
                detail["msg"].removeprefix(PYDANTIC_MESSAGE_PREFIX),
            ]
        )
        for detail in error.errors(
            include_input=False,
        )
    )
