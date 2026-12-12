from __future__ import annotations

from logos_cdi.application import AbstractModule, Application
from logos_cdi.container import Container
from logos_cdi.references import Call
from logos_cdi.resources import Parameter

from logos_web_forms import WebFormsModule
from logos_web_forms.field import Field
from logos_web_forms.form import Form


SPEC = {
    'email': {'type': 'email', 'required': True},
    'password': {'type': 'string', 'required': True},
}


class TestFormMeta:
    def test_form_without_meta_defaults_to_empty(self):
        assert Form({}).meta == {}

    def test_form_keeps_a_copy_of_explicit_meta(self):
        source = {'origin': 'test'}
        form = Form({'x': Field(str)}, meta=source)
        assert form.meta == {'origin': 'test'}
        source['origin'] = 'changed'
        assert form.meta == {'origin': 'test'}

    def test_extend_inherits_base_meta(self):
        base = Form({}, meta={'origin': 'base'})
        derived = base.extend({'a': Field(str)})
        assert derived.meta == {'origin': 'base'}

    def test_extend_accepts_explicit_meta(self):
        base = Form({}, meta={'origin': 'base'})
        derived = base.extend({'a': Field(str)}, meta={'origin': 'derived'})
        assert derived.meta == {'origin': 'derived'}
        assert base.meta == {'origin': 'base'}


class TestFormFactoryMeta:
    def test_factory_stores_generating_spec_in_meta(self):
        app = Application(modules=[WebFormsModule()])
        form = app.get('forms.form_factory').create(SPEC)
        assert form.meta['fields'] is SPEC
        assert form.meta['extends'] is None

    def test_derived_form_keeps_its_own_spec(self):
        app = Application(modules=[WebFormsModule()])
        factory = app.get('forms.form_factory')
        base = factory.create(SPEC)
        derived = factory.create({'name': {'type': 'string'}}, extends=None)
        assert derived.meta['extends'] is None

    def test_form_with_extends_records_it_in_meta(self):

        class UserModule(AbstractModule):
            def define_context(self, context):
                return context.nested(Container({
                    'web.form:login': Call('forms.form_factory', 'create', {
                        'fields': Parameter({
                            'email': Parameter({'type': Parameter('email'), 'required': Parameter(True)}),
                            'password': Parameter({'type': Parameter('string'), 'required': Parameter(True)}),
                        }),
                    }),
                    'web.form:registration': Call('forms.form_factory', 'create', {
                        'extends': Parameter('web.form:login'),
                        'fields': Parameter({
                            'name': Parameter({'type': Parameter('string'), 'required': Parameter(True)}),
                        }),
                    }),
                }))

        app = Application(modules=[WebFormsModule(), UserModule()])
        login = app.get('web.form:login')
        registration = app.get('web.form:registration')
        assert registration.meta['extends'] == 'web.form:login'
        assert registration.meta['fields'] == {'name': {'type': 'string', 'required': True}}
        assert login.meta['extends'] is None
        assert set(login.meta['fields']) == {'email', 'password'}
