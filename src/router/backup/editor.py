import re

from router.backup.exceptions import BackupFormatError


def set_scalar(
    config_xml: bytes,
    container_tag: str,
    child_tag: str,
    value: str,
) -> bytes:
    text = config_xml.decode(
        encoding="utf-8",
    )
    container_pattern = re.compile(
        pattern=rf"<{re.escape(pattern=container_tag)}\b[^>]*>.*?</{re.escape(pattern=container_tag)}>",
        flags=re.DOTALL,
    )
    containers = container_pattern.findall(
        string=text,
    )
    if len(containers) != 1:
        ERROR_MSG = (
            f"Esperaba un único nodo <{container_tag}> en el backup, encontré {len(containers)}."
        )
        raise BackupFormatError(ERROR_MSG)

    block = containers[0]
    child_pattern = re.compile(
        pattern=rf"(<{re.escape(pattern=child_tag)}\b[^>]*>)([^<]*)(</{re.escape(pattern=child_tag)}>)",
    )
    children = child_pattern.findall(
        string=block,
    )
    if len(children) != 1:
        ERROR_MSG = f"Esperaba un único <{child_tag}> dentro de <{container_tag}>, encontré {len(children)}."
        raise BackupFormatError(ERROR_MSG)

    edited_block = child_pattern.sub(
        repl=lambda match: f"{match.group(1)}{value}{match.group(3)}",
        string=block,
        count=1,
    )
    return text.replace(block, edited_block, 1).encode(
        encoding="utf-8",
    )
