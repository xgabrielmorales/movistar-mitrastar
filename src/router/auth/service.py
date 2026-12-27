from dataclasses import dataclass, field

from pydantic import SecretStr

from router.auth.constants import (
    ADVANCED_PANEL_MARKER,
    ADVANCED_PANEL_PATH,
    LOGIN_PATH,
    LOGOUT_PATH,
    SESSION_ID_PATTERN,
)
from router.auth.exceptions import AuthenticationError
from router.auth.schemas import LoginForm
from router.common.html import find_required
from router.common.http import RouterHttp


@dataclass
class AuthService:
    http: RouterHttp
    password: SecretStr
    _logged_in: bool = field(
        default=False,
        init=False,
    )
    _rejected: bool = field(
        default=False,
        init=False,
    )

    def ensure_logged_in(self) -> None:
        if not self._logged_in:
            self.login()

    def renew(self) -> None:
        self._logged_in = False
        self.http.clear_cookies()
        self.login()

    def login(self) -> None:
        if self._rejected:
            ERROR_MSG = "El router ya rechazó esta contraseña; no se reintenta para evitar el bloqueo."
            raise AuthenticationError(ERROR_MSG)

        login_page = self.http.get(
            path=LOGIN_PATH,
        )
        session_id = find_required(
            pattern=SESSION_ID_PATTERN,
            page=login_page,
            description="el sid del login",
        )
        form = LoginForm.from_password(
            password=self.password,
            session_id=session_id,
        )
        self.http.post(
            path=LOGIN_PATH,
            fields=form.model_dump(),
        )

        if ADVANCED_PANEL_MARKER not in self.http.get(
            path=ADVANCED_PANEL_PATH,
        ):
            self._rejected = True
            ERROR_MSG = "Login rechazado. No reintentes enseguida: el router bloquea tras varios fallos."
            raise AuthenticationError(ERROR_MSG)
        self._logged_in = True

    def logout(self) -> None:
        if self._logged_in:
            self._logged_in = False
            self.http.get(
                path=LOGOUT_PATH,
            )
            self.http.clear_cookies()
