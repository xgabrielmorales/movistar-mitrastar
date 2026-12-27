import hashlib
from typing import Self

from pydantic import Field, SecretStr

from router.auth.constants import SUBMIT_FLAG
from router.common.schemas import RouterModel


class LoginForm(RouterModel):
    submitValue: str = SUBMIT_FLAG
    syspasswd: str = Field(
        repr=False,
        pattern=r"^[0-9a-f]{32}$",
    )

    @classmethod
    def from_password(
        cls,
        password: SecretStr,
        session_id: str,
    ) -> Self:
        challenge = f"{password.get_secret_value()}:{session_id}".encode()
        return cls(
            syspasswd=hashlib.md5(
                string=challenge,
                usedforsecurity=False,
            ).hexdigest(),
        )
