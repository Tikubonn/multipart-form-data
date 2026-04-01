
import pytest
from io import BytesIO
from multipart_form_data import MultipartFormData, FormData

@pytest.mark.parametrize(
  [
    "boundary",
    "source",
    "expect_exception_type",
  ],
  [
    pytest.param(
      "boundary",
      123,
      ValueError
    ),
  ]
)
def test_parse_error (
  boundary:str,
  source:"typing.Any",
  expect_exception_type:"typing.Type[Exception]"):
  with pytest.raises(expect_exception_type):
    m_form_data = MultipartFormData(boundary)
    m_form_data.parse(source)

@pytest.mark.parametrize(
  [
    "boundary",
    "source",
    "expect_result",
  ],
  [
    pytest.param(
      "boundary",
      b"--boundary--\r\n",
      {}
    ),
    pytest.param(
      "boundary",
      b"--boundary\r\nContent-Type: text/plain\r\nContent-Disposition: form-data; name=\"abc\"; filename=\"def\"\r\n\r\nabc\r\ndef\r\n--boundary--\r\n",
      {
        "abc": FormData(
          name="abc",
          file_name="def",
          content_type="text/plain",
          data=b"abc\r\ndef"
        ),
      }
    ),
    pytest.param(
      "boundary",
      BytesIO(b"--boundary\r\nContent-Type: text/plain\r\nContent-Disposition: form-data; name=\"abc\"; filename=\"def\"\r\n\r\nabc\r\ndef\r\n--boundary--\r\n"),
      {
        "abc": FormData(
          name="abc",
          file_name="def",
          content_type="text/plain",
          data=b"abc\r\ndef"
        ),
      }
    ),
  ]
)
def test_parse (
  boundary:str,
  source:"io.IOBase|bytes",
  expect_result:"dict[str, multipart_form_data.FormData]"):
  m_form_data = MultipartFormData(boundary)
  assert m_form_data.parse(source) == expect_result
