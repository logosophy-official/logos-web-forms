---
name: html-whitelist
description: Load this skill when using the HtmlField or the AllowedTags validator from logos-web-forms to validate/sanitize user HTML against a whitelist of tags.
---

# HTML com whitelist de tags

## HtmlField

```python
from logos_web_forms.fields import HtmlField

field = HtmlField(required=True)
value, errors = await field.validate_value('<p>Ola <b>mundo</b></p>')   # ok
value, errors = await field.validate_value('<script>alert(1)</script>') # erro: script
```

## Whitelist padrao (HtmlField.default_tags)

A, B, I, EM, STRONG, P, BR, UL, OL, LI, BLOCKQUOTE, CODE, PRE, SPAN, DIV, IMG, H1-H6.

Tags como SCRIPT, IFRAME, OBJECT, STYLE, LINK, FORM, INPUT sao rejeitadas por padrao.

## Whitelist customizada

```python
HtmlField(allowed=['B', 'I', 'P'])
```

Ou via spec declarativa:

```python
{'bio': {'type': 'html', 'allowed': ['B', 'I', 'P']}}
```

## Validador isolado: AllowedTags

```python
from logos_web_forms.validators import AllowedTags

v = AllowedTags(['b', 'p'])
await v.validate('<p><b>x</b></p>')   # None (ok)
await v.validate('<script>x</script>') # 'Contains tags not allowed: script. Allowed are [...]'
```

Registrado como `forms.validator_type:string:allowed_tags`, usavel em spec:

```python
{'type': 'string', 'validators': [{'type': 'string:allowed_tags', 'configuration': {'allowed': ['B']}}]}
```

## Observacoes

- O validador rejeita (nao sanitiza) — se encontrar tag fora da whitelist, devolve erro listando as tags encontradas.
- A comparacao e case-insensitive (tags sao normalizadas para lowercase).
- O parse usa html.parser da stdlib, nao regex.
