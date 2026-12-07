from __future__ import annotations

from logos_web_forms import Field, Form
from logos_web_forms.validators import Email, MinLength


class TestForm:
    def test_valid_submission(self):
        form = Form({
            'email': Field(str, required=True, validators=[Email()]),
            'password': Field(str, required=True, validators=[MinLength(8)]),
        })
        result = form.validate({'email': 'user@example.com', 'password': 'secret123'})
        assert result.valid
        assert result.clean['email'] == 'user@example.com'

    def test_invalid_submission(self):
        form = Form({
            'email': Field(str, required=True, validators=[Email()]),
            'password': Field(str, required=True, validators=[MinLength(8)]),
        })
        result = form.validate({'email': 'nope', 'password': 'abc'})
        assert not result.valid
        assert set(result.errors) == {'email', 'password'}

    def test_resolve_returns_self(self):
        form = Form({})
        assert form.resolve(None) is form
