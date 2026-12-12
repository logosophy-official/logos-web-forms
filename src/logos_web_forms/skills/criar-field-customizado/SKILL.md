---
name: criar-field-customizado
description: Load this skill when extending logos-web-forms with a new custom field type — subclassing Field, setting validator_group, registering in WebFormsModule as forms.field_type:<nome>.
---

# Criar um field customizado

## 1. Subclasse Field (ou StringField/NumberField)

```python
from logos_web_forms.field import Field
from logos_web_forms.fields import StringField


class CpfField(StringField):
    validator_group = 'string'  # 'string', 'number', 'any' ou None (aceita qualquer validator)

    def __init__(self, **kwargs):
        from logos_web_forms.validators import Regex
        validators = [Regex(r'^\d{3}\.\d{3}\.\d{3}-\d{2}$'), *kwargs.pop('validators', [])]
        super().__init__(validators=validators, **kwargs)
```

## 2. Registrar no Container do seu modulo

```python
from logos_cdi.references import Class

Container({
    'forms.field_type:cpf': Class('meu_pacote.fields.CpfField'),
})
```

O Group lazy `forms.field_type` descobre automaticamente.

## 3. Usar na spec

```python
{'cpf': {'type': 'cpf', 'required': True}}
```

## Regras

- `validator_group` restringe quais validadores o field aceita (verificado no construtor, erro TypeError em caso de grupo incompatível).
- Para campos compostos (validam dict/list), sobrescreva `validate_value` (veja `ObjectField`, `ArrayField`, `TypedObjectField` em `fields.py`).
- Fields nao conhecem o proprio nome — o Form extrai o valor pelo nome.
