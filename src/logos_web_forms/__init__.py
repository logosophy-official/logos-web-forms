from __future__ import annotations

from typing import Any

from logos_cdi.application import AbstractModule
from logos_cdi.container import Container
from logos_cdi.references import Class, Group, Reference
from logos_cdi.resources import Service


class WebFormsModule(AbstractModule):
    """Registra, de forma declarativa, os servicos do logos-web-forms.

    O Container e literal: nenhum recurso e cadastrado em loop ou via
    API imperativa, e nada fica fora dele. Formularios sao declarados
    pelo usuario no proprio Container (web.form:<nome>), como instancia
    de Form ou via Call a fabrica, e descobertos pelo Group web.form.
    """

    def define_context(self, context: Any) -> Any:
        return context.nested(Container({
            'forms.field_type': Group(r'forms\.field_type\:(?P<name>.*)', lazy=True),
            'web.form': Group(r'web\.form\:(?P<name>.*)', lazy=True),
            'forms.field_type:string': Class('logos_web_forms.fields.StringField'),
            'forms.field_type:email': Class('logos_web_forms.fields.EmailField'),
            'forms.field_type:integer': Class('logos_web_forms.fields.IntegerField'),
            'forms.field_type:float': Class('logos_web_forms.fields.FloatField'),
            'forms.field_type:boolean': Class('logos_web_forms.fields.BooleanField'),
            'forms.field_type:object': Class('logos_web_forms.fields.ObjectField'),
            'forms.field_type:array': Class('logos_web_forms.fields.ArrayField'),
            'forms.field_type:typed_object': Class('logos_web_forms.fields.TypedObjectField'),
            'forms.validator_type': Group(r'forms\.validator_type\:(?P<name>.*)', lazy=True),
            'forms.validator_type:string': Group(r'forms\.validator_type\:string\:(?P<name>.*)', lazy=True),
            'forms.validator_type:number': Group(r'forms\.validator_type\:number\:(?P<name>.*)', lazy=True),
            'forms.validator_type:any': Group(r'forms\.validator_type\:any\:(?P<name>.*)', lazy=True),
            'forms.validator_type:string:min_length': Class('logos_web_forms.validators.MinLength'),
            'forms.validator_type:string:max_length': Class('logos_web_forms.validators.MaxLength'),
            'forms.validator_type:string:regex': Class('logos_web_forms.validators.Regex'),
            'forms.validator_type:string:email': Class('logos_web_forms.validators.Email'),
            'forms.validator_type:number:range': Class('logos_web_forms.validators.Range'),
            'forms.validator_type:any:choices': Class('logos_web_forms.validators.Choices'),
            'forms.validator_type:any:type_of': Class('logos_web_forms.validators.TypeOf'),
            'forms.validator_type:any:custom': Class('logos_web_forms.validators.Custom'),
            'forms.validator_factory': Service('logos_web_forms.factory.ValidatorFactory', {'context': Reference('context')}),
            'forms.validator': Group(r'forms\.validator\:(?P<name>.*)', lazy=True),
            'forms.validator:min_length': Class('logos_web_forms.validators.MinLength'),
            'forms.validator:max_length': Class('logos_web_forms.validators.MaxLength'),
            'forms.validator:range': Class('logos_web_forms.validators.Range'),
            'forms.validator:email': Class('logos_web_forms.validators.Email'),
            'forms.validator:regex': Class('logos_web_forms.validators.Regex'),
            'forms.validator:choices': Class('logos_web_forms.validators.Choices'),
            'forms.validator:type_of': Class('logos_web_forms.validators.TypeOf'),
            'forms.field_factory': Service('logos_web_forms.factory.FieldFactory', {'context': Reference('context')}),
            'forms.validator_factory': Service('logos_web_forms.factory.ValidatorFactory', {'context': Reference('context')}),
            'forms.form_factory': Service('logos_web_forms.factory.FormFactory', {
                'context': Reference('context'),
                'field_factory': Reference('forms.field_factory'),
                'validator_factory': Reference('forms.validator_factory'),
            }),
        }))
