
import pytest
from multipart_form_data import MultipartFormData

@pytest.mark.parametrize(
  [
    "content_type",
    "expect_boundary",
  ],
  [
    pytest.param(
      "multipart/form-data; boundary=abc",
      "abc"
    ),
  ]
)
def test_from_content_type (
  content_type:str, 
  expect_boundary:str):
  m_form_data = MultipartFormData.from_content_type(content_type)
  assert m_form_data.boundary == expect_boundary

@pytest.mark.parametrize(
  [
    "content_type",
    "expect_exception_type",
  ],
  [
    pytest.param(
      "text/plain",
      ValueError
    )
  ]
)
def test_from_content_type_error (
  content_type:str,
  expect_exception_type:"typing.Type[Exception]"):
  with pytest.raises(expect_exception_type):
    MultipartFormData.from_content_type(content_type)
