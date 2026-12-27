from dataclasses import dataclass
from pathlib import Path

from router.common.gateway import RouterGateway
from router.common.html import HtmlForm
from router.common.schemas import FormSubmission
from router.system.constants import (
    REBOOT_PATH,
    RESTORE_FIELDS,
    RESTORE_FILE_FIELD,
    RESTORE_PATH,
)


@dataclass(
    frozen=True,
)
class SystemService:
    gateway: RouterGateway

    def reboot(self) -> FormSubmission:
        return self.gateway.submit(
            path=REBOOT_PATH,
            fields={"restoreFlag": "1", "RestartBtn": "RESTART"},
            drops_connection=True,
        )

    def restore_config(
        self,
        romfile: Path,
    ) -> FormSubmission:
        return self.restore_bytes(
            filename=romfile.name,
            content=romfile.read_bytes(),
        )

    def restore_bytes(
        self,
        filename: str,
        content: bytes,
    ) -> FormSubmission:
        session_key = HtmlForm(
            page=self.gateway.get_page(
                path=RESTORE_PATH,
            ),
        ).value(
            name="sessionKey",
        )
        return self.gateway.submit_file(
            path=RESTORE_PATH,
            fields={**RESTORE_FIELDS, "sessionKey": session_key},
            file_field=RESTORE_FILE_FIELD,
            filename=filename,
            content=content,
            drops_connection=True,
        )
