import base64
import re

from cryptography.hazmat.primitives.asymmetric.padding import PKCS1v15
from cryptography.hazmat.primitives.asymmetric.rsa import RSAPublicKey
from cryptography.hazmat.primitives.serialization import load_der_public_key

from router.common.exceptions import UnexpectedPageError


def encrypt_password(
    password: str,
    public_key: str,
) -> str:
    encoded_key = re.sub(
        pattern=r"-----[^-]+-----|\s",
        repl="",
        string=public_key,
    )
    key = load_der_public_key(
        data=base64.b64decode(
            s=encoded_key,
        ),
    )
    if not isinstance(key, RSAPublicKey):
        ERROR_MSG = "La clave pública del router no es RSA."
        raise UnexpectedPageError(ERROR_MSG)
    return base64.b64encode(
        s=key.encrypt(
            plaintext=password.encode(),
            padding=PKCS1v15(),
        ),
    ).decode()
