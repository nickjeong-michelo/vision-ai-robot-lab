"""D5 t12 — target.json 글자를 만든다. 한글이 그대로 보이게 하고 들여쓰기 2칸으로 쓴다.

실행: python t12_json_dump.py
"""

import json

target = {"label": 1, "score": 0.9987, "u": 427.66, "v": 326.82, "z": 553.74, "angle": -27.93}
classes = {1: "상자"}
result = {
    "class": target["label"],
    "name": classes[target["label"]],
    "score": round(target["score"], 2),
    "u": round(target["u"], 1),
    "v": round(target["v"], 1),
    "z_mm": round(target["z"], 1),
    "angle_deg": round(target["angle"], 1),
}
# TODO(빈칸): 한글이 \uc0c1 같은 코드로 바뀌지 않게(ensure_ascii=False), 들여쓰기 2칸(indent=2)으로 문자열을 만든다.
text = ____
print(text)
print("다시 읽은 u:", json.loads(text)["u"])
