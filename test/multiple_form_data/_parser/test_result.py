
import pytest
from io import BytesIO
from multipart_form_data import _Parser, FormData

@pytest.mark.parametrize(
  [
    "boundary",
    "source",
    "expect_error_type",
  ],
  [
    pytest.param(
      "boundary",
      b"",
      ValueError
    ),
  ]
)
def test_result_error (
  boundary:str,
  source:bytes,
  expect_error_type:"typing.Type[Exception]"):
  parser = _Parser(boundary)
  with BytesIO(source) as stream:
    for line in stream.readlines():
      parser.put_line(line)
  with pytest.raises(expect_error_type):
    parser.result()

@pytest.mark.parametrize(
  [
    "boundary",
    "source",
    "expect_result",
  ],
  [
    pytest.param(
      "boundary",
      b"--boundary--\r\n", #空のリクエストを表現している
      {}
    ),
    pytest.param(
      "boundary",
      b"--boundary\r\nContent-Type: text/plain\r\nContent-Disposition: form-data; name=\"abc\"; filename=\"def\"\r\n\r\nabc\r\ndef\r\n--boundary--\r\n", #空のリクエストを表現している
      {
        "abc": FormData(
          name="abc",
          file_name="def",
          content_type="text/plain",
          data=b"abc\r\ndef"
        )
      }
    ),
  ]
)
def test_result (
  boundary:str,
  source:bytes,
  expect_result:"dict[str, multipart_form_data.FormData]"):
  parser = _Parser(boundary)
  with BytesIO(source) as stream:
    for line in stream.readlines():
      parser.put_line(line)
  assert parser.result() == expect_result
