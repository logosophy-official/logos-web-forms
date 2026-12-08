from __future__ import annotations

from logos_web_forms.field import Field
from logos_web_forms.form import Form
from logos_web_forms.validators import MinLength


class TestFieldValue:
    async def test_coercion(self):
        f = Field(int)
        value, errors = await f.validate_value('42')
        assert value == 42 and errors == []

    async def test_coercion_failure(self):
        f = Field(int)
        value, errors = await f.validate_value('nope')
        assert errors

    async def test_validators_run(self):
        f = Field(str, validators=[MinLength(3)])
        _, errors = await f.validate_value('ab')
        assert errors
        value, errors = await f.validate_value('abc')
        assert value == 'abc' and errors == []

    async def test_optional_none_passes(self):
        f = Field(str)
        value, errors = await f.validate_value(None)
        assert value is None and errors == []


class TestFormExtraction:
    async def test_required_missing(self):
        form = Form({'x': Field(str, required=True)})
        result = await form.validate({})
        assert result.errors == {'x': ['Required field.']}

    async def test_optional_missing_yields_default(self):
        form = Form({'x': Field(str, default='fallback')})
        result = await form.validate({})
        assert result.clean == {'x': 'fallback'}
        assert result.errors == {}

    async def test_extracts_value_by_form_field_name(self):
        form = Form({'x': Field(int)})
        result = await form.validate({'x': '42'})
        assert result.clean == {'x': 42}
