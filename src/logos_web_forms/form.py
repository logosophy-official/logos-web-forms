from __future__ import annotations

import asyncio
from dataclasses import dataclass, field as dc_field
from typing import Any, Mapping, Optional, Tuple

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

    def __init__(self, fields: Mapping[str, Field],
                 meta: Optional[Mapping[str, Any]] = None) -> None:
        self.fields = dict(fields)
        self.meta = dict(meta) if meta is not None else {}

    def resolve(self, context: Any, name: str = 'anonymous') -> Form:
        return self

    def extend(self, fields: Mapping[str, Field],
                meta: Optional[Mapping[str, Any]] = None) -> Form:
        """Deriva um novo Form com os fields atuais mais os recebidos.

        O Form original permanece inalterado; fields com o mesmo nome
        sao substituidos apenas na derivacao. Fields sao validadores de
        valor puro e podem ser compartilhados entre forms. A meta do
        original e herdada, a menos que outra seja informada.
        """
        meta = self.meta if meta is None else meta
        return Form({**self.fields, **fields}, meta=meta)

    async def validate(self, data: Mapping[str, Any]) -> ValidationResult:
        results = [await self._validate_field(name, field, data)
                   for name, field in self.fields.items()]
        return self._build_result(results)

    async def validate_concurrent(self, data: Mapping[str, Any]) -> ValidationResult:
        """Variante que valida todos os campos concorrentemente."""
        results = await asyncio.gather(
            *(self._validate_field(name, field, data)
              for name, field in self.fields.items()))
        return self._build_result(results)

    async def _validate_field(self, name: str, field: Field,
                              data: Mapping[str, Any]) -> Tuple[Any, list[str]]:
        """Extrai o valor pelo nome do field e trata obrigatoriedade/default."""
        if name not in data:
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
