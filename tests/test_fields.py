from __future__ import annotations

from logos_web_forms.fields import (
    BooleanField, EmailField, FloatField, IntegerField, ObjectField, StringField,
)
from logos_web_forms.field import Field
from logos_web_forms.form import Form
from logos_web_forms.validators import Email, MinLength


class TestTypedFields:
    async def test_string_field_coerces(self):
        f = StringField(required=True)
        value, errors = await f.validate_value('abc')
        assert value == 'abc' and errors == []

    async def test_email_field_validates_by_default(self):
        f = EmailField()
        _, errors = await f.validate_value('nope')
        assert errors
        value, errors = await f.validate_value('user@example.com')
        assert errors == []

    async def test_email_field_merges_extra_validators(self):
        f = EmailField(validators=[MinLength(20)])
        _, errors = await f.validate_value('a@b.co')
        assert len(errors) == 1

    async def test_integer_field_coerces(self):
        f = IntegerField()
        value, errors = await f.validate_value('42')
        assert value == 42 and errors == []

    async def test_float_field_coerces(self):
        f = FloatField()
        value, errors = await f.validate_value('1.5')
        assert value == 1.5 and errors == []

    async def test_boolean_field(self):
        f = BooleanField()
        value, errors = await f.validate_value(True)
        assert value is True and errors == []


class TestObjectField:
    def _address_field(self):
        address = Form({
            'street': Field(str, required=True),
            'city': Field(str, required=True),
        })
        return ObjectField(form=address)

    async def test_valid_nested(self):
        f = self._address_field()
        value, errors = await f.validate_value({'street': 'Rua A', 'city': 'Cidade B'})
        assert errors == []
        assert value == {'street': 'Rua A', 'city': 'Cidade B'}

    async def test_invalid_nested_reports_prefixed_errors(self):
        f = self._address_field()
        _, errors = await f.validate_value({'street': 'Rua A'})
        assert errors == ['city: Required field.']

    async def test_required_nested_missing(self):
        address = Form({'street': Field(str, required=True)})
        form = Form({'address': ObjectField(form=address, required=True)})
        result = await form.validate({})
        assert result.errors == {'address': ['Required field.']}

    async def test_inside_a_form(self):
        form = Form({
            'email': Field(str, required=True, validators=[Email()]),
            'address': ObjectField(form=Form({
                'city': Field(str, required=True),
            }), required=True),
        })
        ok = await form.validate({'email': 'user@example.com', 'address': {'city': 'Cidade B'}})
        assert ok.valid
        bad = await form.validate({'email': 'user@example.com', 'address': {}})
        assert not bad.valid
        assert bad.errors['address'] == ['city: Required field.']
