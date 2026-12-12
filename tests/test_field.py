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

    async def test_coercion_failure_preserves_original_value(self):
        f = Field(int, default=0)
        value, errors = await f.validate_value('nope')
        assert value == 'nope'
        assert errors == ['Must be of type int.']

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

    async def test_required_none_fails_instead_of_coercing_to_string(self):
        f = Field(str, required=True)
        value, errors = await f.validate_value(None)
        assert value is None
        assert errors == ['Must be of type str.']

    async def test_required_none_with_custom_message(self):
        f = Field(int, required=True, message='Valor obrigatorio.')
        _, errors = await f.validate_value(None)
        assert errors == ['Valor obrigatorio.']

    async def test_typeless_required_none_passes(self):
        f = Field(required=True)
        value, errors = await f.validate_value(None)
        assert value is None and errors == []

    def test_initial_stored_separately_from_default(self):
        f = Field(str, default='fallback', initial='sugestao')
        assert f.initial == 'sugestao'
        assert f.default == 'fallback'

    def test_initial_defaults_to_none(self):
        assert Field(str).initial is None

    async def test_bool_field_accepts_real_bool(self):
        f = Field(bool)
        value, errors = await f.validate_value(True)
        assert value is True and errors == []

    async def test_bool_field_coerces_known_strings(self):
        f = Field(bool)
        for raw, expected in [('true', True), ('FALSE', False), ('1', True), ('0', False), ('yes', True), ('no', False)]:
            value, errors = await f.validate_value(raw)
            assert value is expected and errors == [], raw

    async def test_bool_field_rejects_unknown_string(self):
        f = Field(bool)
        value, errors = await f.validate_value('maybe')
        assert errors == ['Must be of type bool.']

    async def test_int_field_rejects_bool(self):
        f = Field(int)
        value, errors = await f.validate_value(True)
        assert errors == ['Must be of type int.']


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
