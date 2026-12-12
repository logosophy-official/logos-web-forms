---
name: criar-validador-customizado
description: Load this skill when creating a custom validator for logos-web-forms — subclassing AbstractValidator, setting group, registering in WebFormsModule under forms.validator_type:<grupo>:<nome>.
---

# Criar um validador customizado

## 1. Subclasse AbstractValidator

```python
from typing import Any, Optional
from logos_web_forms.abstract import AbstractValidator


class Even(AbstractValidator):
    group = 'number'  # 'string', 'number' ou 'any'

    def __init__(self, message: Optional[str] = None):
        self.message = message or 'Must be an even number.'

    async def validate(self, value: Any) -> Optional[str]:
        if value is None:
            return None
        return None if value % 2 == 0 else self.message
```

- `group` define a afinidade: so pode ser usado em fields com `validator_group` compativel ou `'any'`.
- `validate` e assincrono e retorna a mensagem de erro ou `None`.

## 2. Registrar no Container do seu modulo

```python
from logos_cdi.references import Class

Container({
    'forms.validator_type:number:even': Class('meu_pacote.validators.Even'),
})
```

## 3. Usar na spec

```python
{'age': {'type': 'integer', 'validators': [{'type': 'number:even', 'configuration': {}}]}}
```

## Mensagens de erro

Validadores criados via `ValidatorFactory` ganham `resource_name` com o nome curto (ex.: `even`), usado como prefixo: `even: Must be an even number.`
Validadores instanciados diretamente (ex.: `MinLength(8)`) nao tem prefixo.

## Custom (callable livre)

Para validacoes rapidas sem criar classe, use o validador `any:custom`:

```python
{'x': {'type': 'integer', 'validators': [{'type': 'any:custom', 'configuration': {'check': ..., 'message': '...'}}]}}
```
