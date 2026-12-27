import re
from dataclasses import dataclass
from typing import Self
from xml.etree.ElementTree import Element, ParseError, fromstring

from router.backup.exceptions import BackupFormatError

INSTANCE_TAG = re.compile(r"^i\d+$")


@dataclass(
    frozen=True,
)
class ConfigDocument:
    root: Element

    @classmethod
    def parse(
        cls,
        config_xml: bytes,
    ) -> Self:
        try:
            return cls(
                root=fromstring(text=config_xml),
            )
        except ParseError as error:
            ERROR_MSG = "El backup descifrado no es un XML válido."
            raise BackupFormatError(ERROR_MSG) from error

    def text(
        self,
        path: str,
        base: Element | None = None,
    ) -> str:
        node = self.root if base is None else base
        found = node.findtext(
            path=path,
        )
        return found.strip() if found is not None else ""

    def require(
        self,
        path: str,
    ) -> Element:
        node = self.root.find(
            path=path,
        )
        if node is None:
            ERROR_MSG = f"El backup del router no contiene la sección {path!r}."
            raise BackupFormatError(ERROR_MSG)
        return node

    def instances(
        self,
        container_path: str,
    ) -> list[Element]:
        container = self.root.find(
            path=container_path,
        )
        if container is None:
            return []
        return [child for child in container if INSTANCE_TAG.match(child.tag)]
