from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Awaitable, Mapping, Optional, Tuple


class AbstractValidator(ABC):
    """Contrato de um validador de campo (assincrono): devolve mensagem de erro ou None."""

    @abstractmethod
    def validate(self, value: Any) -> Awaitable[Optional[str]]:
        raise NotImplementedError


class AbstractField(ABC):
    """Contrato de um campo de formulario (assincrono): valida um unico valor."""

    @abstractmethod
    def validate_value(self, value: Any) -> Awaitable[Tuple[Any, list[str]]]:
        """Valida um valor e devolve (valor limpo, erros)."""
        raise NotImplementedError


class AbstractForm(ABC):
    """Contrato de um formulario: recurso CDI com validate() assincrono."""

    @abstractmethod
    def validate(self, data: Mapping[str, Any]) -> Awaitable[Any]:
        raise NotImplementedError
