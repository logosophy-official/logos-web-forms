from __future__ import annotations

from logos_web_forms.field import Field
from logos_web_forms.form import Form
from logos_web_forms.validators import Email, MinLength


class TestForm:
    async def test_valid_submission(self):
        form = Form({
            'email': Field(str, required=True, validators=[Email()]),
            'password': Field(str, required=True, validators=[MinLength(8)]),
        })
        result = await form.validate({'email': 'user@example.com', 'password': 'secret123'})
        assert result.valid
        assert result.clean['email'] == 'user@example.com'

    async def test_invalid_submission(self):
        form = Form({
            'email': Field(str, required=True, validators=[Email()]),
            'password': Field(str, required=True, validators=[MinLength(8)]),
        })
        result = await form.validate({'email': 'nope', 'password': 'abc'})
        assert not result.valid
        assert set(result.errors) == {'email', 'password'}

    async def test_validate_concurrent_matches_sequential(self):
        form = Form({
            'email': Field(str, required=True, validators=[Email()]),
            'password': Field(str, required=True, validators=[MinLength(8)]),
        })
        data = {'email': 'nope', 'password': 'abc'}
        sequential = await form.validate(data)
        concurrent = await form.validate_concurrent(data)
        assert sequential.errors == concurrent.errors

    def test_resolve_returns_self(self):
        form = Form({})
        assert form.resolve(None) is form
