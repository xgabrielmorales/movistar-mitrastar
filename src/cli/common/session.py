from collections.abc import Callable

from cli.common.output import progress, show_submission
from router import FormSubmission, RouterClient, RouterSettings


def query[Result](
    operation: Callable[[RouterClient], Result],
    dry_run: bool = True,
) -> Result:
    settings = RouterSettings.from_environment()
    with (
        progress.status(
            status="Hablando con el router…",
        ),
        RouterClient(
            settings=settings,
            dry_run=dry_run,
        ) as router,
    ):
        return operation(router)


def change(
    operation: Callable[[RouterClient], FormSubmission],
    apply: bool,
) -> None:
    show_submission(
        submission=query(
            operation=operation,
            dry_run=not apply,
        ),
    )
