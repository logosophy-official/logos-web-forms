from __future__ import annotations

from logos_web_forms.fields import (
    BooleanField, EmailField, FloatField, IntegerField, StringField,
)
from logos_web_forms.validators import MinLength


class TestTypedFields:
    async def test_string_field_coerces(self):
        f = StringField(required=True)
        f.name = 'x'
        value, errors = await f.validate({'x': 'abc'})
        assert value == 'abc' and errors == []

    async def test_email_field_validates_by_default(self):
        f = EmailField()
        f.name = 'x'
        _, errors = await f.validate({'x': 'nope'})
        assert errors
        value, errors = await f.validate({'x': 'user@example.com'})
        assert errors == []

    async def test_email_field_merges_extra_validators(self):
        f = EmailField(validators=[MinLength(20)])
        f.name = 'x'
        _, errors = await f.validate({'x': 'a@b.co'})
        assert len(errors) == 1

    async def test_integer_field_coerces(self):
        f = IntegerField()
        f.name = 'x'
        value, errors = await f.validate({'x': '42'})
        assert value == 42 and errors == []

    async def test_float_field_coerces(self):
        f = FloatField()
        f.name = 'x'
        value, errors = await f.validate({'x': '1.5'})
        assert value == 1.5 and errors == []

    async def test_boolean_field(self):
        f = BooleanField()
        f.name = 'x'
        value, errors = await f.validate({'x': True})
        assert value is True and errors == []
