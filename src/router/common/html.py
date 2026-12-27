import re
from dataclasses import dataclass, field
from html.parser import HTMLParser

from router.common.constants import ACTIVE_ICON
from router.common.exceptions import UnexpectedPageError


@dataclass
class FormControl:
    kind: str
    value: str
    checked: bool
    disabled: bool


@dataclass
class SelectControl:
    options: list[str]
    selected: str | None = None


@dataclass(
    eq=False,
)
class ParsedPage(HTMLParser):
    page: str = field(
        repr=False,
    )

    def __post_init__(self) -> None:
        super().__init__()
        self.feed(
            data=self.page,
        )
        self.close()


@dataclass(
    eq=False,
)
class HtmlForm(ParsedPage):
    _inputs: dict[str, list[FormControl]] = field(
        default_factory=dict,
        init=False,
        repr=False,
    )
    _selects: dict[str, SelectControl] = field(
        default_factory=dict,
        init=False,
        repr=False,
    )
    _open_select: SelectControl | None = field(
        default=None,
        init=False,
        repr=False,
    )

    def handle_starttag(
        self,
        tag: str,
        attrs: list[tuple[str, str | None]],
    ) -> None:
        attributes = dict(attrs)
        name = attributes.get("name")
        if tag == "input" and name:
            control = FormControl(
                kind=(attributes.get("type") or "text").lower(),
                value=attributes.get("value") or "",
                checked="checked" in attributes,
                disabled="disabled" in attributes,
            )
            self._inputs.setdefault(name, []).append(control)
        elif tag == "select" and name:
            self._open_select = self._selects.setdefault(
                name,
                SelectControl(
                    options=[],
                ),
            )
        elif tag == "option" and self._open_select is not None:
            value = attributes.get("value") or ""
            self._open_select.options.append(value)
            if "selected" in attributes:
                self._open_select.selected = value

    def handle_endtag(
        self,
        tag: str,
    ) -> None:
        if tag == "select":
            self._open_select = None

    def value(
        self,
        name: str,
    ) -> str:
        if name in self._selects:
            select = self._selects[name]
            return select.selected if select.selected is not None else next(iter(select.options), "")
        controls = self._controls(
            name=name,
        )
        if controls[0].kind == "radio":
            return next((control.value for control in controls if control.checked), "")
        return controls[0].value

    def values(
        self,
        *names: str,
    ) -> dict[str, str]:
        return {
            name: self.value(
                name=name,
            )
            for name in names
        }

    def is_checked(
        self,
        name: str,
        position: int = 0,
    ) -> bool:
        return self._controls(
            name=name,
        )[position].checked

    def is_disabled(
        self,
        name: str,
    ) -> bool:
        return self._controls(
            name=name,
        )[0].disabled

    def _controls(
        self,
        name: str,
    ) -> list[FormControl]:
        if name not in self._inputs:
            ERROR_MSG = f"El formulario del router no tiene el campo {name!r}."
            raise UnexpectedPageError(ERROR_MSG)
        return self._inputs[name]


@dataclass(
    eq=False,
)
class TableRows(ParsedPage):
    rows: list[list[str]] = field(
        default_factory=list,
        init=False,
    )
    _cell: list[str] | None = field(
        default=None,
        init=False,
        repr=False,
    )

    def handle_starttag(
        self,
        tag: str,
        attrs: list[tuple[str, str | None]],
    ) -> None:
        if tag == "tr":
            self.rows.append([])
        elif tag == "td" and self.rows:
            self._cell = []

    def handle_data(
        self,
        data: str,
    ) -> None:
        if self._cell is not None:
            self._cell.append(data)

    def handle_endtag(
        self,
        tag: str,
    ) -> None:
        if tag == "td" and self._cell is not None:
            self.rows[-1].append("".join(self._cell).strip())
            self._cell = None


@dataclass(
    eq=False,
)
class ElementTexts(ParsedPage):
    texts: dict[str, str] = field(
        default_factory=dict,
        init=False,
    )
    _open_id: str | None = field(
        default=None,
        init=False,
        repr=False,
    )

    def handle_starttag(
        self,
        tag: str,
        attrs: list[tuple[str, str | None]],
    ) -> None:
        element_id = dict(attrs).get("id")
        if tag in {"span", "td"}:
            self._open_id = element_id
            if element_id:
                self.texts[element_id] = ""

    def handle_data(
        self,
        data: str,
    ) -> None:
        if self._open_id:
            self.texts[self._open_id] = f"{self.texts[self._open_id]}{data}".strip()

    def handle_endtag(
        self,
        tag: str,
    ) -> None:
        if tag in {"span", "td"}:
            self._open_id = None


def find_required(
    pattern: str,
    page: str,
    description: str,
) -> str:
    match = re.search(
        pattern=pattern,
        string=page,
    )
    if match is None:
        ERROR_MSG = f"No encontré {description} en la página del router."
        raise UnexpectedPageError(ERROR_MSG)
    return str(
        object=match.group(1),
    )


def is_icon_active(
    page: str,
    icon_id: str,
) -> bool:
    match = re.search(
        pattern=rf'<img\b[^>]*\bid="{re.escape(pattern=icon_id)}"[^>]*>',
        string=page,
    )
    return match is not None and ACTIVE_ICON in match.group(0)
