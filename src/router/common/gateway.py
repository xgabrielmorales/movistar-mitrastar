import re
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Protocol

from router.common.constants import LOGIN_REDIRECT_MAX_LENGTH, LOGIN_REDIRECT_PATTERN
from router.common.exceptions import AccessDeniedError, RouterConnectionError
from router.common.http import RouterHttp
from router.common.schemas import FormSubmission


class SessionAuthenticator(Protocol):
    def ensure_logged_in(self) -> None: ...

    def renew(self) -> None: ...


def is_login_redirect(
    body: str,
) -> bool:
    return (
        len(body) < LOGIN_REDIRECT_MAX_LENGTH
        and re.search(
            pattern=LOGIN_REDIRECT_PATTERN,
            string=body,
        )
        is not None
    )


@dataclass(
    frozen=True,
)
class RouterGateway:
    http: RouterHttp
    authenticator: SessionAuthenticator
    dry_run: bool

    def get_page(
        self,
        path: str,
    ) -> str:
        return self._send(
            path=path,
            fields=None,
        )

    def select(
        self,
        path: str,
        fields: Mapping[str, str],
    ) -> str:
        return self._send(
            path=path,
            fields=fields,
        )

    def submit(
        self,
        path: str,
        fields: Mapping[str, str],
        drops_connection: bool = False,
    ) -> FormSubmission:
        if not self.dry_run:
            try:
                self._send(
                    path=path,
                    fields=fields,
                )
            except RouterConnectionError:
                if not drops_connection:
                    raise
        return FormSubmission(
            path=path,
            fields=dict(fields),
            sent=not self.dry_run,
        )

    def download(
        self,
        trigger_path: str,
        trigger_fields: Mapping[str, str],
        file_path: str,
    ) -> bytes:
        self._send(
            path=trigger_path,
            fields=trigger_fields,
        )
        return self.http.get_bytes(
            path=file_path,
        )

    def submit_file(
        self,
        path: str,
        fields: Mapping[str, str],
        file_field: str,
        filename: str,
        content: bytes,
        drops_connection: bool = True,
    ) -> FormSubmission:
        if not self.dry_run:
            self.authenticator.ensure_logged_in()
            try:
                self.http.post_multipart(
                    path=path,
                    fields=fields,
                    file_field=file_field,
                    filename=filename,
                    content=content,
                )
            except RouterConnectionError:
                if not drops_connection:
                    raise
        return FormSubmission(
            path=path,
            fields=dict(fields),
            sent=not self.dry_run,
        )

    def _send(
        self,
        path: str,
        fields: Mapping[str, str] | None,
    ) -> str:
        self.authenticator.ensure_logged_in()
        body = self._send_once(
            path=path,
            fields=fields,
        )
        if not is_login_redirect(
            body=body,
        ):
            return body

        self.authenticator.renew()
        body = self._send_once(
            path=path,
            fields=fields,
        )
        if is_login_redirect(
            body=body,
        ):
            ERROR_MSG = f"El usuario no tiene permiso para {path}."
            raise AccessDeniedError(ERROR_MSG)
        return body

    def _send_once(
        self,
        path: str,
        fields: Mapping[str, str] | None,
    ) -> str:
        return (
            self.http.get(
                path=path,
            )
            if fields is None
            else self.http.post(
                path=path,
                fields=fields,
            )
        )
