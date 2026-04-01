
import pytest
from multipart_form_data import FormData, _TempFormData

@pytest.mark.parametrize(
  [
    "temp_form_data",
    "expect_result",
  ],
  [
    pytest.param(
      _TempFormData(
        name="abc",
        file_name="def",
        content_type="123",
        data=bytearray(b"456"),
      ),
      FormData(
        name="abc",
        file_name="def",
        content_type="123",
        data=b"456",
      )
    ),
  ]
)
def test_confirm (
  temp_form_data:"multipart_form_data._TempFormData",
  expect_result:"multipart_form_data.FormData"):
  assert temp_form_data.confirm() == expect_result
