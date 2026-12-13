from __future__ import annotations

from typing import Any

from logos_cdi.application import AbstractModule
from logos_cdi.builder import ContextBuilder
from logos_cdi.references import Reference


class WebFormsModule(AbstractModule):
    """Registra, de forma declarativa, os servicos do logos-web-forms.

    O Container e literal: nenhum recurso e cadastrado em loop ou via
    API imperativa, e nada fica fora dele. Formularios sao declarados
    pelo usuario no proprio Container (web.form:<nome>), como instancia
    de Form ou via Call a fabrica, e descobertos pelo Group web.form.
    """

    def define_context(self, context: Any) -> Any:
        return (
            ContextBuilder(context)
            .add_group('forms.field_type', r'forms\.field_type\:(?P<name>.*)', lazy=True)
            .add_group('web.form', r'web\.form\:(?P<name>.*)', lazy=True)
            .add_class('forms.field_type:string', 'logos_web_forms.fields.StringField')
            .add_class('forms.field_type:email', 'logos_web_forms.fields.EmailField')
            .add_class('forms.field_type:html', 'logos_web_forms.fields.HtmlField')
            .add_class('forms.field_type:integer', 'logos_web_forms.fields.IntegerField')
            .add_class('forms.field_type:float', 'logos_web_forms.fields.FloatField')
            .add_class('forms.field_type:boolean', 'logos_web_forms.fields.BooleanField')
            .add_class('forms.field_type:object', 'logos_web_forms.fields.ObjectField')
            .add_class('forms.field_type:array', 'logos_web_forms.fields.ArrayField')
            .add_class('forms.field_type:typed_object', 'logos_web_forms.fields.TypedObjectField')
            .add_class('forms.field_type:enum', 'logos_web_forms.fields.EnumField')
            .add_group('forms.validator_type', r'forms\.validator_type\:(?P<name>.*)', lazy=True)
            .add_group('forms.validator_type:string', r'forms\.validator_type\:string\:(?P<name>.*)', lazy=True)
            .add_group('forms.validator_type:number', r'forms\.validator_type\:number\:(?P<name>.*)', lazy=True)
            .add_group('forms.validator_type:any', r'forms\.validator_type\:any\:(?P<name>.*)', lazy=True)
            .add_class('forms.validator_type:string:min_length', 'logos_web_forms.validators.MinLength')
            .add_class('forms.validator_type:string:max_length', 'logos_web_forms.validators.MaxLength')
            .add_class('forms.validator_type:string:regex', 'logos_web_forms.validators.Regex')
            .add_class('forms.validator_type:string:email', 'logos_web_forms.validators.Email')
            .add_class('forms.validator_type:string:allowed_tags', 'logos_web_forms.validators.AllowedTags')
            .add_class('forms.validator_type:number:range', 'logos_web_forms.validators.Range')
            .add_class('forms.validator_type:any:choices', 'logos_web_forms.validators.Choices')
            .add_class('forms.validator_type:any:type_of', 'logos_web_forms.validators.TypeOf')
            .add_class('forms.validator_type:any:custom', 'logos_web_forms.validators.Custom')
            .add_group('forms.validator', r'forms\.validator\:(?P<name>.*)', lazy=True)
            .add_class('forms.validator:min_length', 'logos_web_forms.validators.MinLength')
            .add_class('forms.validator:max_length', 'logos_web_forms.validators.MaxLength')
            .add_class('forms.validator:range', 'logos_web_forms.validators.Range')
            .add_class('forms.validator:email', 'logos_web_forms.validators.Email')
            .add_class('forms.validator:regex', 'logos_web_forms.validators.Regex')
            .add_class('forms.validator:choices', 'logos_web_forms.validators.Choices')
            .add_class('forms.validator:type_of', 'logos_web_forms.validators.TypeOf')
            .add_class('forms.validator:custom', 'logos_web_forms.validators.Custom')
            .add_class('forms.validator:allowed_tags', 'logos_web_forms.validators.AllowedTags')
            .add_service('forms.field_factory', 'logos_web_forms.factory.FieldFactory', {'context': Reference('context')})
            .add_service('forms.validator_factory', 'logos_web_forms.factory.ValidatorFactory', {'context': Reference('context')})
            .add_service('forms.form_factory', 'logos_web_forms.factory.FormFactory', {
                'context': Reference('context'),
                'field_factory': Reference('forms.field_factory'),
                'validator_factory': Reference('forms.validator_factory'),
            })
            .add_singleton('web.template_loader:forms', 'logos_web.template.DirectoryTemplateLoader', {'path': self.dirname / 'templates'})
            .add_service('web.template_module:forms', 'logos_web_forms.template.FormsTemplateModule', {
                'context': Reference('context'),
                'templating': Reference('web.templating'),
            })
            .build()
        )
