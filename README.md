# logos-web-forms

Biblioteca pura de validacao de formularios server-side para o ecossistema logos.
Formularios e tipos de field sao recursos CDI nomeados (`web.form:<nome>`,
`forms.field_type:<tipo>`), resolvidos preguicosamente em contextos hierarquicos.
Zero dependencias alem de logos-cdi, agnostica de framework web e de HTML.
API totalmente assincrona.

## Exemplo

```python
import asyncio
from logos_cdi import Application, Reference
from logos_web_forms import WebFormsModule, Field
from logos_web_forms.validators import MinLength

# Form declarativo: cada tipo de field e um servico (forms.field_type:<tipo>)
login = {
    'email': Reference('forms.field_type:email'),
    'password': Field(str, required=True, validators=[MinLength(8)]),
}

app = Application(modules=[WebFormsModule({'login': login})])

async def main():
    form = app.get('web.form:login')
    result = await form.validate({'email': 'user@example.com', 'password': 'secret123'})
    assert result.valid

asyncio.run(main())
```

Tipos de field built-in (registrados como `forms.field_type:<tipo>`):
`string`, `email`, `integer`, `float`, `boolean`.

## Desenvolvimento

- Gerenciador: uv (build wheel only)
- Testes: `uv run pytest -q` (pytest-asyncio em modo auto)
- Publicacao: tag `v*` dispara publish no Gemfury (CI)
