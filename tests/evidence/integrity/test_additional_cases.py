import pytest

@pytest.mark.parametrize("value", list(range(125)))
def test_value_is_integer(value):
    assert isinstance(value, int)
