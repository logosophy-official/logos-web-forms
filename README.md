# logos-web-forms

Biblioteca pura de validacao de formularios server-side para o ecossistema logos.
Zero dependencias alem de logos-cdi, agnostica de framework web.
API totalmente assincrona.

## Recursos

O `WebFormsModule` nao recebe parametros: cadastra apenas as classes e as
fabricas, num Container literal e declarativo.

- `forms.field_type:<tipo>` - a CLASSE do field (nunca uma instancia):
  `string`, `email`, `html`, `integer`, `float`, `boolean`, `object`, `array`, `typed_object`
- `forms.validator_type:<grupo>:<nome>` - a CLASSE do validator:
  `string:min_length`, `string:max_length`, `string:regex`, `string:email`,
  `string:allowed_tags`, `number:range`, `any:choices`, `any:type_of`, `any:custom`
- `forms.validator:<nome>` - atalho para instancia direta de validator
  (`min_length`, `max_length`, `range`, `email`, `regex`, `choices`, `type_of`, `custom`, `allowed_tags`)
- `forms.field_factory`, `forms.validator_factory`, `forms.form_factory` - fabricas
- Groups lazy `forms.field_type`, `forms.validator_type` e `web.form` para descoberta

Formularios NAO sao cadastrados pelo modulo: o usuario declara
`web.form:<nome>` no proprio Container, como qualquer recurso CDI.

## Exemplo com spec declarativa

```python
import asyncio
from logos_cdi.application import AbstractModule, Application
from logos_cdi.builder import ContextBuilder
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


async def main():
    form = app.get('web.form:login')
    result = await form.validate({'email': 'user@example.com', 'password': 'secret123'})
    assert result.valid


asyncio.run(main())
```

Aninhamento NAO exige `Parameter`: o `Call` ja resolve os kwargs e valores
literais (dicts, lists, strings, bools) ficam literais. Envolva em `Parameter`
apenas quando quiser que `Reference`s aninhadas sejam resolvidas no momento da
resolucao do recurso; use `Reference` quando o valor vier de outro recurso.

Tipos compostos: `object` (sub-form via `form`), `array` (field `item` por
elemento, erros indexados) e `typed_object` (polimorfico: mapping plano com
`type` e os campos do tipo como irmaos, validado conforme o mapeamento
`configurations`).
Validators na spec seguem `{type, configuration}`.

## Validacao parcial (initial)

Passe `initial=` em `validate()` para preencher campos ausentes com valores
anteriores (ex.: linha do banco) e atualizar so alguns campos:

```python
result = await form.validate({'name': 'Novo nome'}, initial={'country': 'BR'})
```

Cada field tambem aceita `initial=` (valor sugerido para render), exposto
em `form.initials`.

## Desenvolvimento

- Gerenciador: uv (build wheel only)
- Testes: `uv run pytest -q` (pytest-asyncio em modo auto)
- Publicacao: tag `v*` dispara publish no Gemfury (CI)
