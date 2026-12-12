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

    def test_initials_returns_field_initial_values(self):
        form = Form({
            'country': Field(str, initial='BR'),
            'name': Field(str),
        })
        assert form.initials == {'country': 'BR', 'name': None}

    def test_initials_empty_form(self):
        assert Form({}).initials == {}


class TestFormInitial:
    async def test_missing_field_uses_initial_from_validate(self):
        form = Form({
            'name': Field(str, required=True),
            'country': Field(str, required=True),
        })
        result = await form.validate({'name': 'Ana'}, initial={'country': 'BR'})
        assert result.valid
        assert result.clean == {'name': 'Ana', 'country': 'BR'}

    async def test_data_overrides_initial(self):
        form = Form({'country': Field(str)})
        result = await form.validate({'country': 'US'}, initial={'country': 'BR'})
        assert result.clean == {'country': 'US'}

    async def test_initial_value_still_validated(self):
        form = Form({'age': Field(int, required=True)})
        result = await form.validate({}, initial={'age': 'not-a-number'})
        assert not result.valid
        assert 'age' in result.errors

    async def test_required_missing_without_initial_still_errors(self):
        form = Form({'name': Field(str, required=True)})
        result = await form.validate({}, initial={'other': 'x'})
        assert result.errors == {'name': ['Required field.']}

    async def test_validate_concurrent_accepts_initial(self):
        form = Form({
            'name': Field(str, required=True),
            'country': Field(str, required=True),
        })
        result = await form.validate_concurrent({'name': 'Ana'}, initial={'country': 'BR'})
        assert result.valid
        assert result.clean == {'name': 'Ana', 'country': 'BR'}

    def test_initials_returns_field_initials_only(self):
        form = Form({'a': Field(str, initial='x'), 'b': Field(str)})
        assert form.initials == {'a': 'x', 'b': None}


class TestFormExtension:
    def _login(self):
        return Form({'email': Field(str, required=True),
                     'password': Field(str, required=True)})

    async def test_extend_creates_form_with_more_fields(self):
        login = self._login()
        registration = login.extend({'name': Field(str, required=True)})
        assert set(registration.fields) == {'email', 'password', 'name'}

    async def test_original_form_stays_unchanged(self):
        login = self._login()
        login.extend({'name': Field(str, required=True)})
        assert set(login.fields) == {'email', 'password'}

    async def test_extended_form_validates(self):
        login = self._login()
        registration = login.extend({'name': Field(str, required=True)})
        ok = await registration.validate({'email': 'user@example.com', 'password': 'secret123', 'name': 'Elielton'})
        assert ok.valid
        bad = await registration.validate({'email': 'user@example.com', 'password': 'secret123'})
        assert not bad.valid
        assert set(bad.errors) == {'name'}

    async def test_extend_overrides_same_name_field(self):
        login = self._login()
        hardened = login.extend({'password': Field(str, required=True, validators=[MinLength(8)])})
        ok = await hardened.validate({'email': 'user@example.com', 'password': 'secret123'})
        assert ok.valid
        bad = await hardened.validate({'email': 'user@example.com', 'password': 'abc'})
        assert bad.errors['password'] == ['Must have at least 8 characters.']
        original = await login.validate({'email': 'user@example.com', 'password': 'abc'})
        assert original.valid

    async def test_extend_chains(self):
        base = Form({})
        derived = base.extend({'a': Field(str)}).extend({'b': Field(str)})
        assert set(derived.fields) == {'a', 'b'}
