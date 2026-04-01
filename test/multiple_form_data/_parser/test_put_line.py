
import pytest
from io import BytesIO
from multipart_form_data import _Parser, _ParserState, _TempFormData, FormData

@pytest.mark.parametrize(
  [
    "boundary",
    "source",
    "expect_error_type"
  ],
  [
    pytest.param( #1行目は --boundary の書式を満たさなければならない
      "boundary",
      b"\r\n",
      ValueError
    ),
    pytest.param( #対応しているのは Content-Type, Content-Disposition の2種類のみ
      "boundary",
      b"--boundary\r\nInvalid: Param\r\n",
      ValueError
    ),
    pytest.param( #状態が _ParserState.END ならば put_lines は失敗する
      "boundary",
      b"--boundary\r\n\r\nabc\r\ndef\r\n--boundary--\r\n\r\n",
      ValueError
    ),
  ]
)
def test_put_line_error (
  boundary:str,
  source:bytes,
  expect_error_type:"typing.Type[Exception]"):
  parser = _Parser(boundary)
  with pytest.raises(expect_error_type):
    with BytesIO(source) as stream:
      for line in stream.readlines():
        parser.put_line(line)

@pytest.mark.parametrize(
  [
    "boundary",
    "source",
    "expect_state",
    "expect_cur_data",
    "expect_parsed_datas",
  ],
  [
    pytest.param( #1行目から --boundary-- (終端)を読み込んだ場合の検証
      "boundary",
      b"--boundary--\r\n",
      _ParserState.END,
      None,
      []
    ),
    pytest.param( #1行目は --boundary の書式を満たさなければならない
      "boundary",
      b"--boundary\r\n",
      _ParserState.READ_HEADER,
      _TempFormData(), #--boundary 読み込み直後に空の _TempFormData が作成される
      []
    ),
    pytest.param( #ヘッダ部の解析に関する検証
      "boundary",
      b"--boundary\r\nContent-Type: text/plain\r\n",
      _ParserState.READ_HEADER, #\r\n\r\n が出現していないので状態は _ParserState.READ_HEADER を維持する
      _TempFormData(content_type="text/plain"),
      []
    ),
    pytest.param( #ヘッダ部の解析に関する検証
      "boundary",
      b"--boundary\r\nContent-Disposition: form-data; name=abc; filename=def\r\n", #二重引用符を用いない場合の検証
      _ParserState.READ_HEADER, #\r\n\r\n が出現していないので状態は _ParserState.READ_HEADER を維持する
      _TempFormData(name="abc", file_name="def"),
      []
    ),
    pytest.param( #ヘッダ部の解析に関する検証
      "boundary",
      b"--boundary\r\nContent-Disposition: form-data; name=\"abc\"; filename=\"def\"\r\n", #二重引用符を用いた場合の検証
      _ParserState.READ_HEADER, #\r\n\r\n が出現していないので状態は _ParserState.READ_HEADER を維持する
      _TempFormData(name="abc", file_name="def"),
      []
    ),
    pytest.param( #ヘッダ部の解析に関する検証
      "boundary",
      b"--boundary\r\nContent-Type: text/plain\r\nContent-Disposition: form-data; name=\"abc\"\r\n\r\n",
      _ParserState.READ_BODY, #\r\n\r\n が出現したため状態が _ParserState.READ_BODY に遷移する
      _TempFormData(content_type="text/plain", name="abc"),
      []
    ),
    pytest.param( #ボディ部の解析に関する検証
      "boundary",
      b"--boundary\r\n\r\nabc\r\ndef\r\n",
      _ParserState.READ_BODY, #--boundary が出現していないため状態が _ParserState.READ_BODY を維持する
      _TempFormData(data=bytearray(b"abc\r\ndef\r\n")),
      []
    ),
    pytest.param( #ボディ部の解析に関する検証
      "boundary",
      b"--boundary\r\n\r\nabc\r\ndef\r\n--boundary\r\n",
      _ParserState.READ_HEADER, #--boundary が出現したため状態が _ParserState.READ_HEADER に遷移する
      _TempFormData(),
      [
        _TempFormData(data=b"abc\r\ndef"),
      ]
    ),
    pytest.param( #ボディ部の解析に関する検証
      "boundary",
      b"--boundary\r\n\r\nabc\r\ndef\r\n--boundary--\r\n",
      _ParserState.END, #--boundary-- が出現したため状態が _ParserState.END に遷移する(終了する)
      None,
      [
        _TempFormData(data=b"abc\r\ndef"),
      ]
    ),
  ]
)
def test_put_line (
  boundary:str,
  source:bytes,
  expect_state:"multipart_form_data._ParserState",
  expect_cur_data:"multipart_form_data._TempFormData",
  expect_parsed_datas:"list[multipart_form_data._TempFormData]"):
  parser = _Parser(boundary)
  with BytesIO(source) as stream:
    for line in stream.readlines():
      parser.put_line(line)
  assert parser._state is expect_state
  assert parser._cur_data == expect_cur_data
  assert parser._parsed_datas == expect_parsed_datas
