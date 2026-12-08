from __future__ import annotations

from logos_web_forms.fields import (
    ArrayField, IntegerField, ObjectField,
)
from logos_web_forms.field import Field
from logos_web_forms.form import Form
from logos_web_forms.validators import Email, MinLength


class TestArrayField:
    async def test_valid_list_of_strings(self):
        f = ArrayField(item=Field(str), required=True)
        value, errors = await f.validate_value(['a', 'b'])
        assert value == ['a', 'b'] and errors == []

    async def test_invalid_elements_report_index(self):
        f = ArrayField(item=Field(str, validators=[MinLength(2)]))
        value, errors = await f.validate_value(['ab', 'c'])
        assert errors == ['1: Must have at least 2 characters.']

    async def test_coerces_each_element(self):
        f = ArrayField(item=IntegerField())
        value, errors = await f.validate_value(['1', 2])
        assert value == [1, 2] and errors == []

    async def test_required_missing(self):
        form = Form({'tags': ArrayField(item=Field(str), required=True)})
        result = await form.validate({})
        assert result.errors == {'tags': ['Required field.']}

    async def test_array_of_objects(self):
        f = ArrayField(item=ObjectField(form=Form({
            'email': Field(str, required=True, validators=[Email()]),
        })))
        ok = await f.validate_value([{'email': 'a@b.co'}])
        assert ok[1] == []
        _, errors = await f.validate_value([{'email': 'nope'}])
        assert errors == ['0: email: Must be a valid e-mail address.']

    async def test_array_inside_form(self):
        form = Form({
            'name': Field(str, required=True),
            'tags': ArrayField(item=Field(str), required=True),
        })
        ok = await form.validate({'name': 'Elielton', 'tags': ['a']})
        assert ok.valid
