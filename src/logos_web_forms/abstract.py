from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Mapping, Optional


class AbstractValidator(ABC):
    """Contrato de um validador de campo: devolve mensagem de erro ou None."""

    @abstractmethod
    def validate(self, value: Any) -> Optional[str]:
        raise NotImplementedError


class AbstractField(ABC):
    """Contrato de um campo de formulario."""

    @abstractmethod
    def validate(self, data: Mapping[str, Any]) -> tuple[Any, list[str]]:
        """Recebe o dict de entrada e devolve (valor limpo, erros)."""
        raise NotImplementedError


class AbstractForm(ABC):
    """Contrato de um formulario: recurso CDI com validate()."""

    @abstractmethod
    def validate(self, data: Mapping[str, Any]) -> Any:
        raise NotImplementedError
