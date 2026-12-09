"""D5 t11 — target.json 글자를 만든다. 한글이 코드 글자로 바뀌지 않고 그대로 보이게 한다.

실행: python t11_json_korean.py
"""

import json

result = {
    "class": 1,
    "name": "상자",
    "u": 427.7,
    "v": 326.8,
}
# TODO(빈칸): result를 JSON 글자로 만든다. 한글이 그대로 보이게 하는 json.dumps의 ensure_ascii 인자를 준다.
text = ____
print(text)
print("다시 읽은 이름:", json.loads(text)["name"])
