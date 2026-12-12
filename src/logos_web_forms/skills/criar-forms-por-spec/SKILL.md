---
name: criar-forms-por-spec
description: Load this skill when building Form instances from declarative specs with FormFactory.create() in logos-web-forms — field specs, nested object/array/typed_object, validators as {type, configuration}, and extends.
---

# Criar forms por spec (FormFactory)

Use `forms.form_factory` para montar um `Form` a partir de um dicionario declarativo.

## Basico

```python
app = Application(modules=[WebFormsModule()])
factory = app.get('forms.form_factory')

form = factory.create({
    'email': {'type': 'email', 'required': True},
    'password': {
        'type': 'string',
        'required': True,
        'validators': [
            {'type': 'string:min_length', 'configuration': {'length': 8}},
        ],
    },
})
```

## Regras da spec de field

- `type` (obrigatorio): nome registrado em `forms.field_type:<tipo>` — `string`, `email`, `html`, `integer`, `float`, `boolean`, `object`, `array`, `typed_object`.
- Demais chaves viram options do field: `required`, `default`, `initial`, `message`, `validators`.
- `validators`: lista de `{type, configuration}` (type e o nome completo do validador, ex.: `string:min_length`, `any:choices`) ou instancias diretas de `AbstractValidator`.
- Uma instancia de `Field` pronta tambem e aceita direto (passa sem recriar).

## Tipos compostos

```python
# object: sub-form via 'form'
{'address': {'type': 'object', 'required': True, 'form': {
    'street': {'type': 'string', 'required': True},
    'city': {'type': 'string', 'required': True},
}}}

# array: field por elemento via 'item'
{'tags': {'type': 'array', 'required': True, 'item': {
    'type': 'string', 'validators': [{'type': 'string:min_length', 'configuration': {'length': 2}}],
}}}

# typed_object: polimorfico via 'configurations' (nome -> spec de form)
# os campos do tipo veem como irmaos do 'type' (formato plano, sem 'configuration')
{'service': {'type': 'typed_object', 'required': True, 'configurations': {
    'email_service': {'host': {'type': 'string', 'required': True}},
    'webhook': {'url': {'type': 'string', 'required': True}},
}}}
# valida: {'service': {'type': 'email_service', 'host': 'smtp.x'}}
# erro:   {'service': ['url: Required field.']}
```

## extends (derivar de outro form registrado)

```python
factory.create(
    {'name': {'type': 'string', 'required': True}},
    extends='web.form:login',  # recurso CDI de outro form
)
```

Fields com o mesmo nome sobrescrevem os da base so na derivacao.

## Erros comuns

- Spec sem `type` → `KeyError: Field spec missing required key "type"`.
- Spec que nao e mapping nem Field → `TypeError: Field spec must be a mapping or Field`.
- Validator spec sem `type` → `KeyError: Validator spec missing required key "type"`.
- Validator spec sem `configuration` → usa `{}` como padrao.
- Tipo nao registrado → `ResourceNotFoundException` do CDI.

## No Container CDI

```python
Container({
    'web.form:login': Call('forms.form_factory', 'create', {
        'fields': {
            'email': {'type': 'email', 'required': True},
        },
    }),
})
```
