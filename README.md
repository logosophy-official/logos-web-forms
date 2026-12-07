# logos-web-forms

Biblioteca pura de validacao de formularios server-side para o ecossistema logos.
Formularios e tipos de field sao recursos CDI nomeados (`web.form:<nome>`,
`forms.field_type:<tipo>`), resolvidos preguicosamente em contextos hierarquicos.
Zero dependencias alem de logos-cdi, agnostica de framework web e de HTML.
API totalmente assincrona.

## Exemplo

```python
import asyncio
from logos_cdi import Application
from logos_web_forms import Field, Form, WebFormsModule
from logos_web_forms.validators import Email, MinLength

login = Form({
    'email': Field(str, required=True, validators=[Email()]),
    'password': Field(str, required=True, validators=[MinLength(8)]),
})

app = Application(modules=[WebFormsModule({'login': login})])

async def main():
    form = app.get('web.form:login')
    result = await form.validate({'email': 'user@example.com', 'password': 'secret123'})
    assert result.valid

asyncio.run(main())
```

## Tipos de field

Tipos built-in sao registrados como `forms.field_type:<tipo>` apontando apenas
para a classe (`Class`, sem instanciar): `string`, `email`, `integer`,
`float`, `boolean`. A criacao de instancias a partir dos tipos registrados
cabe a um factory (proxima iteracao).

## Desenvolvimento

- Gerenciador: uv (build wheel only)
- Testes: `uv run pytest -q` (pytest-asyncio em modo auto)
- Publicacao: tag `v*` dispara publish no Gemfury (CI)
