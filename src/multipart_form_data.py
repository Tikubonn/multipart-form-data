
import re
from io import IOBase, BytesIO
from enum import Enum, unique, auto
from typing import NamedTuple
from dataclasses import dataclass, field

@unique
class _ParserState (Enum):

  READ_BOUNDARY = auto()
  READ_HEADER = auto()
  READ_BODY = auto()
  END = auto()

class FormData (NamedTuple):

  name:str
  file_name:str
  content_type:str
  data:bytes

@dataclass
class _TempFormData:

  name:str = ""
  file_name:str = ""
  content_type:str = ""
  data:bytearray = field(default_factory=bytearray)

  def confirm (self) -> "FormData":
    return FormData(
      name=self.name,
      file_name=self.file_name,
      content_type=self.content_type,
      data=bytes(self.data)
    )

_REGEXP_DOUBLE_QUOTED:"re.Pattern" = re.compile(r"^\"(.*)\"$")

def _unwrap_double_quote (source:str) -> str:
  match = _REGEXP_DOUBLE_QUOTED.match(source)
  if match:
    unwrapped, = match.groups()
    return unwrapped
  else:
    return source

class _Parser:

  _REGEXP_CONTENT_TYPE:"typing.ClassVar[re.Pattern]" = re.compile(r"^Content-Type:\s*(.*)$")
  _REGEXP_CONTENT_DISPOSITION:"typing.ClassVar[re.Pattern]" = re.compile(r"^Content-Disposition: form-data;\s*(.*)$")
  _REGEXP_FIELD:"typing.ClassVar[re.Pattern]" = re.compile(r"^\s*([a-zA-Z][a-zA-Z0-9]*)=((?:\".*\")|(?:.*))$")

  def __init__ (self, boundary:str):
    self._boundary = boundary
    self._state = _ParserState.READ_BOUNDARY
    self._cur_data = None
    self._parsed_datas = []

  def _parse_content_type (self, line:bytes):
    ln = line.decode("ascii")
    match = self._REGEXP_CONTENT_TYPE.match(ln)
    if match:
      content, = match.groups()
      self._cur_data.content_type = content
    else:
      raise ValueError(ln)

  def _parse_content_disposition (self, line:bytes):
    ln = line.decode("ascii")
    match = self._REGEXP_CONTENT_DISPOSITION.match(ln)
    if match:
      content, = match.groups()
      for part in content.split(";"):
        match2 = self._REGEXP_FIELD.match(part)
        if match2:
          key, value = match2.groups()
          match key:
            case "name":
              self._cur_data.name = _unwrap_double_quote(value)
            case "filename":
              self._cur_data.file_name = _unwrap_double_quote(value)
            case "*filename":
              raise ValueError("Unsupported field *filename: {:s}, {!r}".format(key, value))
            case _:
              raise ValueError("Given an unknown argument: {!r}".format(key))
        else:
          raise ValueError("Mismatch field format {!r}: {!r}".format(self._REGEXP_FIELD, part))
    else:
      raise ValueError(ln)

  def put_line (self, line:bytes):
    boundary = ("--" + self._boundary + "\r\n").encode("ascii")
    boundary_end = ("--" + self._boundary + "--\r\n").encode("ascii")
    match self._state:
      case _ParserState.READ_BOUNDARY:
        if line == boundary:
          self._state = _ParserState.READ_HEADER
          self._cur_data = _TempFormData()
        elif line == boundary_end:
          self._state = _ParserState.END
          self._cur_data = None
        else:
          raise ValueError("Mismatch the boundary: {!r}, {!r}".format(boundary, line))
      case _ParserState.READ_HEADER:
        if line.startswith(b"Content-Type:"):
          self._parse_content_type(line.strip())
        elif line.startswith(b"Content-Disposition:"):
          self._parse_content_disposition(line.strip())
        elif line == b"\r\n":
          self._state = _ParserState.READ_BODY
        else:
          raise ValueError(line)
      case _ParserState.READ_BODY:
        if boundary == line:
          self._state = _ParserState.READ_HEADER
          self._cur_data.data = self._cur_data.data[:-2]
          self._parsed_datas.append(self._cur_data)
          self._cur_data = _TempFormData()
        elif boundary_end == line:
          self._state = _ParserState.END
          self._cur_data.data = self._cur_data.data[:-2]
          self._parsed_datas.append(self._cur_data)
          self._cur_data = None
        else:
          self._cur_data.data.extend(line)
      case _ParserState.END:
        raise ValueError("Invalid parser state: {!r}".format(self._state))
      case _:
        raise ValueError("Given an unknown parser state: {!r}".format(self._state))

  def result (self) -> "dict[str, FormData]":
    match self._state:
      case _ParserState.END:
        return {
          d.name: d.confirm() for d in self._parsed_datas
        }
      case _ParserState.READ_BOUNDARY | _ParserState.READ_HEADER | _ParserState.READ_BODY:
        raise ValueError("Invalid parser state: {!r}".format(self._state))
      case _:
        raise ValueError("Given an unknown parser state: {!r}".format(self._state))

class MultipartFormData:

  _REGEXP_CONTENT_TYPE:"typing.ClassVar[re.Pattern]" = re.compile(r"^multipart/form-data;\s*boundary=(.*)$")

  def __init__ (self, boundary:str):
    self.boundary = boundary

  def parse (self, data:"io.IOBase|bytes") -> "dict[str, FormData]":
    if isinstance(data, IOBase):
      parser = _Parser(self.boundary)
      for line in data.readlines():
        parser.put_line(line)
      return parser.result()
    elif isinstance(data, bytes):
      with BytesIO(data) as stream:
        return self.parse(stream)
    else:
      raise ValueError(data)

  @classmethod
  def from_content_type (cls, content_type:str) -> "typing.Self":
    match = cls._REGEXP_CONTENT_TYPE.match(content_type)
    if match:
      boundary, = match.groups()
      return cls(_unwrap_double_quote(boundary))
    else:
      raise ValueError(content_type)
