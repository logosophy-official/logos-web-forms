from __future__ import annotations

from logos_cdi import Application

from logos_web_forms import Field, Form, WebFormsModule
from logos_web_forms.validators import MinLength


class TestWebFormsModule:
    def test_registers_web_form_resources(self):
        login = Form({'password': Field(str, required=True, validators=[MinLength(8)])})
        app = Application(modules=[WebFormsModule({'login': login})])
        resolved = app.get('web.form:login')
        assert resolved is login

    def test_group_lists_forms(self):
        login = Form({'password': Field(str, required=True)})
        app = Application(modules=[WebFormsModule({'login': login})])
        group = app.get('web.form')
        assert 'login' in group
        assert group['login'] is login
