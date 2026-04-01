
# multipart-form-data

## Overview

![](https://img.shields.io/badge/Python-3.12-blue)
![](https://img.shields.io/badge/License-AGPLv3-blue)

`Content-Type: multipart/form-data; boundary=xxx` 形式のデータを解釈するための機能を提供します。[^1]

```py
from multipart_form_data import MultipartFormData

m_form_data = MultipartFormData.from_content_type("multipart/form-data; boundary=123")
form_datas = m_form_data.parse(b"--123\r\nContent-Type: text/plain\r\nContent-Disposition: form-data; name=\"abc\"\r\n\r\nabc\r\ndef\r\n--123--\r\n")
print(form_datas) #{"abc": FormData(name="abc", content_type="text/plain", data=b"abc\r\ndef")}
```

[^1]: あくまで提供するのはパース機能のみであり、送信用データの作成はできません。また `Content-Disposition` ヘッダの `filename*` 引数には非対応です。

## Install

```shell
pip install .
```

### Test

```shell
pip install .[test]
pylint --errors-only .
pytest .
```

### Document

```py
import websocket_handler

help(websocket_handler)
```

## Donation

<a href="https://buymeacoffee.com/tikubonn" target="_blank"><img src="doc/img/qr-code.png" width="3000px" height="3000px" style="width:150px;height:auto;"></a>

もし本パッケージがお役立ちになりましたら、少額の寄付で支援することができます。<br>
寄付していただいたお金は書籍の購入費用や日々の支払いに使わせていただきます。
ただし、これは寄付の多寡によって継続的な開発やサポートを保証するものではありません。ご留意ください。

If you found this package useful, you can support it with a small donation.
Donations will be used to cover book purchases and daily expenses.
However, please note that this does not guarantee ongoing development or support based on the amount donated.

## License

© 2026 tikubonn

websocket-handler licensed under the [AGPLv3](./LICENSE).
