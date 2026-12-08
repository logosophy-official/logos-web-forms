from __future__ import annotations

import pytest

from logos_cdi.application import Application

from logos_web_forms import WebFormsModule
from logos_web_forms.field import Field
from logos_web_forms.fields import EmailField, IntegerField, StringField
from logos_web_forms.validators import Choices, MinLength, Range


class TestValidatorGroupAffinity:
    def test_string_field_accepts_string_validators(self):
        f = StringField(validators=[MinLength(3)])
        assert f.validators == (MinLength(3),) or len(f.validators) == 1

    def test_integer_field_rejects_string_validators(self):
        with pytest.raises(TypeError, match='accepts'):
            IntegerField(validators=[MinLength(3)])

    def test_string_field_rejects_number_validators(self):
        with pytest.raises(TypeError, match='accepts'):
            StringField(validators=[Range(minimum=1)])

    def test_any_validators_are_universal(self):
        StringField(validators=[Choices(['a', 'b'])])
        IntegerField(validators=[Choices([1, 2])])

    def test_base_field_is_unrestricted(self):
        Field(str, validators=[MinLength(3), Range(maximum=10)])

    def test_form_factory_spec_enforces_affinity(self):
        app = Application(modules=[WebFormsModule()])
        factory = app.get('forms.form_factory')
        with pytest.raises(TypeError, match='accepts'):
            factory.create({
                'age': {'type': 'integer',
                         'validators': [{'type': 'string:min_length', 'configuration': {'length': 3}}]},
            })
