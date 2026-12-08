"""D5 t12 — target.json 글자를 줄마다 나눠 읽기 좋게 쓴다. 들여쓰기 2칸(indent=2)을 준다.

실행: python t12_json_indent.py
"""

import json

result = {
    "class": 1,
    "name": "상자",
    "u": 427.7,
    "v": 326.8,
}
# TODO(빈칸): 한글 그대로(ensure_ascii=False) 두고, 들여쓰기 2칸(indent=2)을 더해 글자를 만든다.
text = ____
print(text)
print("다시 읽은 u:", json.loads(text)["u"])
