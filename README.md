# logos-web-forms

Biblioteca pura de validacao de formularios server-side para o ecossistema logos.
Zero dependencias alem de logos-cdi, agnostica de framework web e de HTML.
API totalmente assincrona.

## Recursos registrados pelo modulo

O `WebFormsModule` nao recebe parametros: ele apenas cadastra as classes de
field como `Class` e os Groups de descoberta, num Container literal.

- `forms.field_type:<tipo>` - a CLASSE do field (nunca uma instancia):
  `string`, `email`, `integer`, `float`, `boolean`
- `forms.field_type` - Group lazy com todos os tipos
- `web.form` - Group lazy com todos os formularios

Formularios NAO sao cadastrados pelo modulo: o usuario declara
`web.form:<nome>` no proprio Container, como qualquer recurso CDI.

## Exemplo

```python
import asyncio
from logos_cdi import AbstractModule, Application, Container
from logos_web_forms import WebFormsModule
from logos_web_forms.field import Field
from logos_web_forms.form import Form
from logos_web_forms.validators import Email, MinLength


class AppModule(AbstractModule):
    def define_context(self, context):
        return context.nested(Container({
            'web.form:login': Form({
                'email': Field(str, required=True, validators=[Email()]),
                'password': Field(str, required=True, validators=[MinLength(8)]),
            }),
        }))


app = Application(modules=[WebFormsModule(), AppModule()])


async def main():
    form = app.get('web.form:login')
    result = await form.validate({'email': 'user@example.com', 'password': 'secret123'})
    assert result.valid


asyncio.run(main())
```

## Desenvolvimento

- Gerenciador: uv (build wheel only)
- Testes: `uv run pytest -q` (pytest-asyncio em modo auto)
- Publicacao: tag `v*` dispara publish no Gemfury (CI)
