from __future__ import annotations

from logos_web_forms.validators import (
    Choices, Custom, Email, MaxLength, MinLength, Range, Regex, TypeOf,
)


class TestValidators:
    def test_min_length(self):
        v = MinLength(3)
        assert v.validate('ab') is not None
        assert v.validate('abc') is None

    def test_max_length(self):
        v = MaxLength(3)
        assert v.validate('abcd') is not None
        assert v.validate('abc') is None

    def test_range(self):
        v = Range(minimum=1, maximum=10)
        assert v.validate(0) is not None
        assert v.validate(5) is None
        assert v.validate(11) is not None

    def test_email(self):
        v = Email()
        assert v.validate('user@example.com') is None
        assert v.validate('nope') is not None

    def test_regex(self):
        v = Regex(r'^[a-z]+$')
        assert v.validate('abc') is None
        assert v.validate('ABC') is not None

    def test_choices(self):
        v = Choices(['a', 'b'])
        assert v.validate('a') is None
        assert v.validate('c') is not None

    def test_type_of(self):
        v = TypeOf(int)
        assert v.validate(1) is None
        assert v.validate('1') is not None

    def test_custom(self):
        v = Custom(lambda x: x > 0, 'Must be positive.')
        assert v.validate(1) is None
        assert v.validate(-1) == 'Must be positive.'
