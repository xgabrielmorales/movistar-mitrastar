import hashlib
import socket
import ssl
from urllib.parse import urlsplit

from router.common.constants import REQUEST_TIMEOUT_SECONDS
from router.common.exceptions import RouterConnectionError


def fetch_certificate_sha256(
    base_url: str,
) -> str:
    parts = urlsplit(url=base_url)
    host = parts.hostname
    if host is None:
        ERROR_MSG = f"No pude extraer el host de {base_url!r}."
        raise RouterConnectionError(ERROR_MSG)
    port = parts.port or 443
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    context.options |= ssl.OP_IGNORE_UNEXPECTED_EOF
    try:
        with (
            socket.create_connection(
                address=(host, port),
                timeout=REQUEST_TIMEOUT_SECONDS,
            ) as sock,
            context.wrap_socket(
                sock=sock,
                server_hostname=host,
            ) as tls,
        ):
            der = tls.getpeercert(binary_form=True)
    except OSError as error:
        ERROR_MSG = f"No pude leer el certificado TLS de {host}:{port}: {type(error).__name__}"
        raise RouterConnectionError(ERROR_MSG) from error
    if der is None:
        ERROR_MSG = f"El router {host}:{port} no presentó un certificado TLS."
        raise RouterConnectionError(ERROR_MSG)
    digest = hashlib.sha256(der).hexdigest().upper()
    return ":".join(digest[index : index + 2] for index in range(0, len(digest), 2))
