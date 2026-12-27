import time
from collections.abc import Callable

from router.common.constants import (
    CONFIRMATION_ATTEMPTS,
    CONFIRMATION_DELAY_SECONDS,
    REVERSION_WINDOW_SECONDS,
)
from router.common.exceptions import ChangeNotConfirmedError, ChangeRevertedError


def confirm_change(
    is_applied: Callable[[], bool],
    description: str,
) -> None:
    for _ in range(CONFIRMATION_ATTEMPTS):
        if is_applied():
            require_persistence(
                is_applied=is_applied,
                description=description,
            )
            return
        time.sleep(CONFIRMATION_DELAY_SECONDS)
    ERROR_MSG = f"El router recibió la petición, pero no refleja el cambio: {description}."
    raise ChangeNotConfirmedError(ERROR_MSG)


def require_persistence(
    is_applied: Callable[[], bool],
    description: str,
) -> None:
    time.sleep(REVERSION_WINDOW_SECONDS)
    if not is_applied():
        ERROR_MSG = f"El router aceptó el cambio y lo revirtió a los pocos segundos: {description}."
        raise ChangeRevertedError(ERROR_MSG)
