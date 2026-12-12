---
name: usar-forms-declarativos
description: Load this skill when declaring web forms via CDI Container with logos-web-forms, using Call to forms.form_factory or direct Form instances as web.form:<nome> resources.
---

# Usar forms declarativos

## Declarar um form via spec no Container

```python
from logos_cdi.application import AbstractModule, Application
from logos_cdi.builder import ContextBuilder
from logos_cdi.references import Call
from logos_web_forms import WebFormsModule


class AppModule(AbstractModule):
    def define_context(self, context):
        return (
            ContextBuilder(context)
            .add_call('web.form:login', 'forms.form_factory', 'create', {
                'fields': {
                    'email': {'type': 'email', 'required': True},
                    'password': {
                        'type': 'string',
                        'required': True,
                        'validators': [
                            {'type': 'string:min_length', 'configuration': {'length': 8}},
                        ],
                    },
                },
            })
            .build()
        )


app = Application(modules=[WebFormsModule(), AppModule()])
form = app.get('web.form:login')
```

## Regras da spec

- `type` (obrigatorio): nome registrado em `forms.field_type:<tipo>` — `string`, `email`, `html`, `integer`, `float`, `boolean`, `object`, `array`, `typed_object`.
- Demais chaves viram options do field: `required`, `default`, `initial`, `message`, `validators`.
- Validators seguem `{type, configuration}` onde type e o nome completo do validador (ex.: `string:min_length`, `any:choices`).
- Tipos compostos:
  - `object`: passa `form` (spec de sub-form) — ex.: `{'type': 'object', 'form': {...}}`
  - `array`: passa `item` (spec do field por elemento) — ex.: `{'type': 'array', 'item': {'type': 'string'}}`
  - `typed_object`: passa `configurations` (nome -> spec de form); os campos do tipo veem como irmaos do `type` no payload — ex.: `{'type': 'email_service', 'host': 'smtp.x'}`
- `extends`: nome de outro recurso `web.form:<nome>` para derivar (fields com mesmo nome sobrescrevem).

## Declarar um form como instancia direta

```python
from logos_cdi.builder import ContextBuilder
from logos_cdi.resources import Parameter

ContextBuilder(context).add_parameter('web.form:login', Form({
    'email': EmailField(required=True),
    'password': StringField(required=True, validators=[MinLength(8)]),
})).build()
```

## Validar

```python
result = await form.validate({'email': 'user@example.com', 'password': 'secret123'})
result.valid   # bool
result.clean   # dict com valores limpos
result.errors  # dict campo -> [mensagens]
```

## Validacao parcial (initial)

Passe `initial=` na validacao para preencher campos ausentes com valores
anteriores (ex.: dados do banco) — permite atualizar so alguns campos:

```python
result = await form.validate({'name': 'Novo nome'}, initial={'country': 'BR'})
```

Veja a skill `validacao-parcial-initial` para detalhes.

## Descobrir forms registrados

```python
app.get('web.form')  # Group lazy com todos os web.form:<nome>
```
