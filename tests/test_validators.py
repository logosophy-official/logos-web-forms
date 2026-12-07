from __future__ import annotations

from logos_web_forms.validators import (
    Choices, Custom, Email, MaxLength, MinLength, Range, Regex, TypeOf,
)


class TestValidators:
    async def test_min_length(self):
        v = MinLength(3)
        assert await v.validate('ab') is not None
        assert await v.validate('abc') is None

    async def test_max_length(self):
        v = MaxLength(3)
        assert await v.validate('abcd') is not None
        assert await v.validate('abc') is None

    async def test_range(self):
        v = Range(minimum=1, maximum=10)
        assert await v.validate(0) is not None
        assert await v.validate(5) is None
        assert await v.validate(11) is not None

    async def test_email(self):
        v = Email()
        assert await v.validate('user@example.com') is None
        assert await v.validate('nope') is not None

    async def test_regex(self):
        v = Regex(r'^[a-z]+$')
        assert await v.validate('abc') is None
        assert await v.validate('ABC') is not None

    async def test_choices(self):
        v = Choices(['a', 'b'])
        assert await v.validate('a') is None
        assert await v.validate('c') is not None

    async def test_type_of(self):
        v = TypeOf(int)
        assert await v.validate(1) is None
        assert await v.validate('1') is not None

    async def test_custom_sync_check(self):
        v = Custom(lambda x: x > 0, 'Must be positive.')
        assert await v.validate(1) is None
        assert await v.validate(-1) == 'Must be positive.'

    async def test_custom_async_check(self):
        async def is_even(x):
            return x % 2 == 0
        v = Custom(is_even, 'Must be even.')
        assert await v.validate(2) is None
        assert await v.validate(3) is not None
