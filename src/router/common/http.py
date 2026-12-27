import ssl
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

import requests
from requests.adapters import HTTPAdapter

from router.common.certificate import fetch_certificate_sha256
from router.common.constants import REQUEST_TIMEOUT_SECONDS, UPLOAD_TIMEOUT_SECONDS
from router.common.exceptions import RouterConnectionError


@dataclass(
    eq=False,
)
class PinnedCertificateAdapter(HTTPAdapter):
    certificate_sha256: str

    def __post_init__(self) -> None:
        super().__init__()

    def init_poolmanager(
        self,
        connections: int,
        maxsize: int,
        block: bool = False,
        **pool_kwargs: Any,
    ) -> None:
        context = ssl.create_default_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
        context.options |= ssl.OP_IGNORE_UNEXPECTED_EOF
        super().init_poolmanager(
            connections=connections,
            maxsize=maxsize,
            block=block,
            ssl_context=context,
            assert_fingerprint=self.certificate_sha256,
            **pool_kwargs,
        )


@dataclass(
    frozen=True,
)
class RouterHttp:
    base_url: str
    certificate_sha256: str | None = None
    _session: requests.Session = field(
        default_factory=requests.Session,
        init=False,
        repr=False,
    )

    def __post_init__(self) -> None:
        self._session.trust_env = False
        self._session.verify = False
        self._session.mount(
            prefix="https://",
            adapter=PinnedCertificateAdapter(
                certificate_sha256=self.certificate_sha256
                or fetch_certificate_sha256(
                    base_url=self.base_url,
                ),
            ),
        )

    def get(
        self,
        path: str,
    ) -> str:
        return self._request(
            method="GET",
            path=path,
            fields=None,
        )

    def post(
        self,
        path: str,
        fields: Mapping[str, str],
    ) -> str:
        return self._request(
            method="POST",
            path=path,
            fields=fields,
        )

    def get_bytes(
        self,
        path: str,
    ) -> bytes:
        try:
            response = self._session.get(
                url=f"{self.base_url.rstrip('/')}{path}",
                timeout=UPLOAD_TIMEOUT_SECONDS,
            )
            response.raise_for_status()
        except requests.exceptions.SSLError as error:
            ERROR_MSG = "Falló la conexión TLS: el certificado del router cambió o no es válido."
            raise RouterConnectionError(ERROR_MSG) from error
        except requests.RequestException as error:
            ERROR_MSG = f"Falló la descarga de {path}: {type(error).__name__}"
            raise RouterConnectionError(ERROR_MSG) from error
        return response.content

    def post_multipart(
        self,
        path: str,
        fields: Mapping[str, str],
        file_field: str,
        filename: str,
        content: bytes,
    ) -> str:
        try:
            response = self._session.post(
                url=f"{self.base_url.rstrip('/')}{path}",
                data=list(fields.items()),
                files={file_field: (filename, content, "application/octet-stream")},
                timeout=UPLOAD_TIMEOUT_SECONDS,
            )
            response.raise_for_status()
        except requests.exceptions.SSLError as error:
            ERROR_MSG = "Falló la conexión TLS: el certificado del router cambió o no es válido."
            raise RouterConnectionError(ERROR_MSG) from error
        except requests.RequestException as error:
            ERROR_MSG = f"Falló la subida a {path}: {type(error).__name__}"
            raise RouterConnectionError(ERROR_MSG) from error
        return response.content.decode(
            encoding="utf-8",
            errors="replace",
        )

    def clear_cookies(self) -> None:
        self._session.cookies.clear()

    def close(self) -> None:
        self._session.close()

    def _request(
        self,
        method: str,
        path: str,
        fields: Mapping[str, str] | None,
    ) -> str:
        try:
            response = self._session.request(
                method=method,
                url=f"{self.base_url.rstrip('/')}{path}",
                data=fields,
                timeout=REQUEST_TIMEOUT_SECONDS,
            )
            response.raise_for_status()
        except requests.exceptions.SSLError as error:
            ERROR_MSG = "Falló la conexión TLS: el certificado del router cambió o no es válido."
            raise RouterConnectionError(ERROR_MSG) from error
        except requests.RequestException as error:
            ERROR_MSG = f"Falló {method} {path}: {type(error).__name__}"
            raise RouterConnectionError(ERROR_MSG) from error
        return response.content.decode(
            encoding="utf-8",
            errors="replace",
        )
