import re
from dataclasses import dataclass
from ipaddress import IPv4Address

from router.common.confirmation import confirm_change
from router.common.gateway import RouterGateway
from router.common.html import ElementTexts, HtmlForm, find_required, is_icon_active
from router.common.schemas import FormSubmission
from router.port_forwarding.constants import (
    CUSTOM_SERVICE_NAME,
    EDIT_RULE_FORM_PATH,
    MAX_RULES,
    NEW_RULE_FORM_PATH,
    PORT_FORWARDING_PATH,
    RESERVED_ALWAYS,
    RESERVED_PORT_PATTERN,
    RESERVED_UNLESS_UDP,
    RULE_COUNT_PATTERN,
    RULE_LIST_PATH,
    RULE_POSITION_PATTERN,
)
from router.port_forwarding.exceptions import PortConflictError, PortRuleLimitError, PortRuleNotFoundError
from router.port_forwarding.schemas import PortRule, PortRuleRequest, Protocol


@dataclass(
    frozen=True,
)
class PortForwardingService:
    gateway: RouterGateway

    def list_rules(self) -> list[PortRule]:
        page = self.gateway.get_page(
            path=RULE_LIST_PATH,
        )
        texts = ElementTexts(
            page=page,
        ).texts
        return [
            self._read_rule(
                page=page,
                texts=texts,
                position=int(position),
            )
            for position in re.findall(
                pattern=RULE_POSITION_PATTERN,
                string=page,
            )
        ]

    def open_port(
        self,
        external_port: int,
        internal_ip: IPv4Address,
        internal_port: int | None = None,
        protocol: Protocol = Protocol.TCP,
        external_port_end: int | None = None,
    ) -> FormSubmission:
        external_end = external_port if external_port_end is None else external_port_end
        internal_start = external_port if internal_port is None else internal_port
        request = PortRuleRequest(
            external_start=external_port,
            external_end=external_end,
            internal_start=internal_start,
            internal_end=internal_start + external_end - external_port,
            internal_ip=internal_ip,
            protocol=protocol,
        )
        page = self.gateway.get_page(
            path=NEW_RULE_FORM_PATH,
        )
        self._validate(
            request=request,
            page=page,
        )

        submission = self.gateway.submit(
            path=PORT_FORWARDING_PATH,
            fields={
                **self._rule_fields(
                    request=request,
                    name=CUSTOM_SERVICE_NAME,
                    active=True,
                ),
                "ruleindex": find_required(
                    pattern=RULE_COUNT_PATTERN,
                    page=page,
                    description="el número de reglas",
                ),
                "NAT_VCIndex": HtmlForm(
                    page=page,
                ).value(
                    name="NAT_VCIndex",
                ),
            },
        )
        if submission.sent:
            confirm_change(
                is_applied=lambda: (
                    self._find(
                        external_port=external_port,
                    )
                    is not None
                ),
                description=f"apertura del puerto {external_port}",
            )
        return submission

    def close_port(
        self,
        external_port: int,
    ) -> FormSubmission:
        rule = self._get(
            external_port=external_port,
        )
        submission = self.gateway.submit(
            path=PORT_FORWARDING_PATH,
            fields={
                "reloadFlag": "1",
                "delFlag": "1",
                "delnum": str(
                    object=rule.index,
                ),
            },
        )
        if submission.sent:
            confirm_change(
                is_applied=lambda: (
                    self._find(
                        external_port=external_port,
                    )
                    is None
                ),
                description=f"cierre del puerto {external_port}",
            )
        return submission

    def set_rule_enabled(
        self,
        external_port: int,
        enabled: bool,
    ) -> FormSubmission:
        rule = self._get(
            external_port=external_port,
        )
        form = self._edit_form(
            index=rule.index,
        )
        request = PortRuleRequest(
            **rule.model_dump(
                include={"external_start", "external_end", "internal_start", "internal_end", "internal_ip", "protocol"},
            ),
        )
        submission = self.gateway.submit(
            path=PORT_FORWARDING_PATH,
            fields={
                **self._rule_fields(
                    request=request,
                    name=form.value(
                        name="appName",
                    ),
                    active=enabled,
                ),
                "ruleindex": form.value(
                    name="editnum",
                ),
                "NAT_VCIndex": form.value(
                    name="NAT_VCIndex",
                ),
            },
        )
        if submission.sent:
            confirm_change(
                is_applied=lambda: (
                    self._get(
                        external_port=external_port,
                    ).active
                    is enabled
                ),
                description=f"estado de la regla del puerto {external_port}",
            )
        return submission

    def _read_rule(
        self,
        page: str,
        texts: dict[str, str],
        position: int,
    ) -> PortRule:
        index = position - 1
        return PortRule(
            index=index,
            name=texts[f"PortForwarding_Name_{position}"],
            active=is_icon_active(
                page=page,
                icon_id=f"PortForwarding_Active_{position}",
            ),
            protocol=Protocol(
                value=self._edit_form(
                    index=index,
                ).value(
                    name="PortRule_Protocol",
                ),
            ),
            external_start=int(texts[f"PortForwarding_ExtStartPort_{position}"]),
            external_end=int(texts[f"PortForwarding_ExtEndPort_{position}"]),
            internal_start=int(texts[f"PortForwarding_LocalSPort_{position}"]),
            internal_end=int(texts[f"PortForwarding_LocalEPort_{position}"]),
            internal_ip=IPv4Address(
                address=texts[f"PortForwarding_HOSTNAME_{position}"],
            ),
        )

    def _edit_form(
        self,
        index: int,
    ) -> HtmlForm:
        return HtmlForm(
            page=self.gateway.get_page(
                path=EDIT_RULE_FORM_PATH.format(
                    index=index,
                ),
            ),
        )

    def _find(
        self,
        external_port: int,
    ) -> PortRule | None:
        return next((rule for rule in self.list_rules() if rule.external_start == external_port), None)

    def _get(
        self,
        external_port: int,
    ) -> PortRule:
        rule = self._find(
            external_port=external_port,
        )
        if rule is None:
            ERROR_MSG = f"No hay una regla que empiece en el puerto externo {external_port}."
            raise PortRuleNotFoundError(ERROR_MSG)
        return rule

    def _validate(
        self,
        request: PortRuleRequest,
        page: str,
    ) -> None:
        variables = RESERVED_ALWAYS + (() if request.protocol is Protocol.UDP else RESERVED_UNLESS_UDP)
        for variable in variables:
            match = re.search(
                pattern=RESERVED_PORT_PATTERN.format(
                    variable=variable,
                ),
                string=page,
            )
            if (
                match
                and match.group(1)
                and request.contains(
                    port=int(match.group(1)),
                )
            ):
                ERROR_MSG = f"El puerto {match.group(1)} está reservado por el router."
                raise PortConflictError(ERROR_MSG)

        rules = self.list_rules()
        if len(rules) >= MAX_RULES:
            ERROR_MSG = f"El router admite como máximo {MAX_RULES} reglas."
            raise PortRuleLimitError(ERROR_MSG)
        overlapping = next(
            (
                rule
                for rule in rules
                if request.overlaps(
                    rule=rule,
                )
            ),
            None,
        )
        if overlapping is not None:
            ERROR_MSG = (
                f"El rango se solapa con la regla {overlapping.external_start}-{overlapping.external_end}; "
                "el router no lo permite ni con otro protocolo."
            )
            raise PortConflictError(ERROR_MSG)

    @staticmethod
    def _rule_fields(
        request: PortRuleRequest,
        name: str,
        active: bool,
    ) -> dict[str, str]:
        return {
            "reloadFlag": "1",
            "editFlag": "1",
            "PortRule_Active": "Yes" if active else "No",
            "start_port": str(
                object=request.external_start,
            ),
            "end_port": str(
                object=request.external_end,
            ),
            "appName": name,
            "Addr": str(
                object=request.internal_ip,
            ),
            "PortRule_Protocol": request.protocol.value,
            "oStart": str(
                object=request.internal_start,
            ),
            "oEnd": str(
                object=request.internal_end,
            ),
        }
