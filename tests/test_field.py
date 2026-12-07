from __future__ import annotations

from logos_web_forms.field import Field
from logos_web_forms.validators import MinLength


class TestField:
    async def test_required_missing(self):
        f = Field(str, required=True)
        f.name = 'x'
        value, errors = await f.validate({})
        assert errors == ['Required field.']

    async def test_optional_missing(self):
        f = Field(str)
        f.name = 'x'
        value, errors = await f.validate({})
        assert errors == []

    async def test_coercion(self):
        f = Field(int)
        f.name = 'x'
        value, errors = await f.validate({'x': '42'})
        assert value == 42 and errors == []

    async def test_coercion_failure(self):
        f = Field(int)
        f.name = 'x'
        value, errors = await f.validate({'x': 'nope'})
        assert errors

    async def test_validators_run(self):
        f = Field(str, validators=[MinLength(3)])
        f.name = 'x'
        _, errors = await f.validate({'x': 'ab'})
        assert errors
        value, errors = await f.validate({'x': 'abc'})
        assert value == 'abc' and errors == []
