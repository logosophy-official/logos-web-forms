---
name: validacao-parcial-initial
description: Load this skill when validating partial form submissions with logos-web-forms, passing initial values (e.g. from a database row) to Form.validate so only the submitted fields are updated.
---

# Validacao parcial com initial

Use `initial` em `Form.validate()` para preencher campos ausentes com valores
anteriores (ex.: linha do banco), permitindo atualizar so alguns campos.

```python
form = Form({
    'name': Field(str, required=True),
    'country': Field(str, required=True),
})

# vino do banco: {'name': 'Ana', 'country': 'BR'}
# usuario atualizou so o name:
result = await form.validate({'name': 'Ana Maria'}, initial={'country': 'BR'})
assert result.valid
assert result.clean == {'name': 'Ana Maria', 'country': 'BR'}
```

## Regras

- Campo presente no `data` → o valor do `data` vence.
- Campo ausente no `data` e presente no `initial` → o valor do `initial` e **validado** e entra no `clean`.
- Campo ausente no `data` e no `initial` → `required` gera `'Required field.'`; opcional cai no `default`.
- `initial` e local a chamada: nao fica armazenado no Form e nao vaza entre validates.
- Chaves do `initial` que nao sao fields do Form sao ignoradas (nao vao pro `clean`).

## Concorrente

```python
result = await form.validate_concurrent(data, initial={'country': 'BR'})
```

## initials (preencher o form vazio)

`form.initials` devolve os `initial` declarados em cada Field (metadado de render):

```python
Form({'country': Field(str, initial='BR')}).initials  # {'country': 'BR'}
```
