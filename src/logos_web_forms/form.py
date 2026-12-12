from __future__ import annotations

import asyncio
from dataclasses import dataclass, field as dc_field
from typing import Any, Mapping, Tuple

from .abstract import AbstractForm
from .field import Field


@dataclass(frozen=True)
class ValidationResult:
    clean: dict[str, Any]
    errors: dict[str, list[str]] = dc_field(default_factory=dict)

    @property
    def valid(self) -> bool:
        return not self.errors


class Form(AbstractForm):
    """Formulario como recurso CDI: resolve para si mesmo e valida dados crus.

    O nome pertence ao par (form, field): o Form extrai cada valor do dict
    de entrada pelo nome e decide obrigatoriedade/default; o Field valida
    apenas o valor, sem conhecer o proprio nome.
    """

    def __init__(self, fields: Mapping[str, Field]) -> None:
        self.fields = dict(fields)

    @property
    def initials(self) -> dict[str, Any]:
        """Valores iniciais padrao dos fields, para preencher o formulario."""
        return {name: field.initial for name, field in self.fields.items()}

    def resolve(self, context: Any, name: str = 'anonymous') -> Form:
        return self

    def extend(self, fields: Mapping[str, Field]) -> Form:
        """Deriva um novo Form com os fields atuais mais os recebidos.

        O Form original permanece inalterado; fields com o mesmo nome
        sao substituidos apenas na derivacao. Fields sao validadores de
        valor puro e podem ser compartilhados entre forms.
        """
        return Form({**self.fields, **fields})

    async def validate(self, data: Mapping[str, Any],
                       initial: Mapping[str, Any] | None = None) -> ValidationResult:
        results = [await self._validate_field(name, field, data, initial or {})
                   for name, field in self.fields.items()]
        return self._build_result(results)

    async def validate_concurrent(self, data: Mapping[str, Any],
                                    initial: Mapping[str, Any] | None = None) -> ValidationResult:
        """Variante que valida todos os campos concorrentemente."""
        results = await asyncio.gather(
            *(self._validate_field(name, field, data, initial or {})
              for name, field in self.fields.items()))
        return self._build_result(results)

    async def _validate_field(self, name: str, field: Field,
                              data: Mapping[str, Any],
                              initial: Mapping[str, Any]) -> Tuple[Any, list[str]]:
        """Extrai o valor pelo nome do field e trata initial/obrigatoriedade/default."""
        if name not in data:
            if name in initial:
                return await field.validate_value(initial[name])
            return field.default, ['Required field.'] if field.required else []
        return await field.validate_value(data[name])

    def _build_result(self, results: list) -> ValidationResult:
        clean: dict[str, Any] = {}
        errors: dict[str, list[str]] = {}
        for name, (value, field_errors) in zip(self.fields, results):
            if field_errors:
                errors[name] = field_errors
            else:
                clean[name] = value
        return ValidationResult(clean=clean, errors=errors)
