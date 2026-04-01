
import pytest
from multipart_form_data import _unwrap_double_quote

@pytest.mark.parametrize(
  [
    "source",
    "expect_result",
  ],
  [
    pytest.param(
      "\"\"",
      ""
    ),
    pytest.param(
      "\"",
      "\""
    ),
    pytest.param(
      "\"abc\"",
      "abc"
    ),
    pytest.param(
      "abc\"",
      "abc\""
    ),
    pytest.param(
      "\"abc",
      "\"abc"
    ),
    pytest.param(
      "abc",
      "abc"
    ),
  ]
)
def test_unwrap_double_quote (source:str, expect_result:str):
  assert _unwrap_double_quote(source) == expect_result
