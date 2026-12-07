from __future__ import annotations

import asyncio
from dataclasses import dataclass, field as dc_field
from typing import Any, Mapping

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
    """Formulario como recurso CDI: resolve para si mesmo e valida dados crus."""

    def __init__(self, fields: Mapping[str, Field]) -> None:
        self.fields = dict(fields)
        for name, field in self.fields.items():
            field.name = name

    def resolve(self, context: Any, name: str = 'anonymous') -> Form:
        return self

    def extend(self, fields: Mapping[str, Field]) -> Form:
        """Deriva um novo Form com os fields atuais mais os recebidos.

        O Form original permanece inalterado; fields com o mesmo nome
        sao substituidos apenas na derivacao.
        """
        return Form({**self.fields, **fields})

    async def validate(self, data: Mapping[str, Any]) -> ValidationResult:
        results = [await field.validate(data) for field in self.fields.values()]
        return self._build_result(results)

    async def validate_concurrent(self, data: Mapping[str, Any]) -> ValidationResult:
        """Variante que valida todos os campos concorrentemente."""
        results = await asyncio.gather(
            *(field.validate(data) for field in self.fields.values()))
        return self._build_result(results)

    def _build_result(self, results: list) -> ValidationResult:
        clean: dict[str, Any] = {}
        errors: dict[str, list[str]] = {}
        for name, (value, field_errors) in zip(self.fields, results):
            if field_errors:
                errors[name] = field_errors
            else:
                clean[name] = value
        return ValidationResult(clean=clean, errors=errors)
