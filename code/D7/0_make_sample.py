"""D7 — 로봇과 카메라 없이 연습할 때 쓸 놓을 곳 파일 place.json을 만든다. 실습실 값이 아니다.

  x_mm, y_mm   놓을 곳 중심의 베이스 X, Y
  z_mm         그 자리에 놓은 물체 윗면의 베이스 Z. 끝단은 이보다 DOWN_MM 위까지 내려간다
"practice": true가 붙는다. 이 값으로는 실습실 로봇을 움직이지 않는다(2_move_path.py가 거부한다).
D6 연습 파일(../D6에서 0_make_sample.py, 2_to_base.py)과 함께 쓴다.
실행: python 0_make_sample.py
실습실 값으로 만든 place.json("practice"가 false)이 이미 있으면 덮어쓰지 않는다.
"""

import json
from pathlib import Path

PLACE_PATH = Path("place.json")
PRACTICE = {"practice": True, "name": "놓을 곳", "x_mm": 400.0, "y_mm": -250.0, "z_mm": 40.0}


def main() -> None:
    if not Path("0_make_sample.py").exists():
        raise SystemExit("터미널이 code/D7 폴더가 아닙니다. cd code/D7로 옮긴 뒤 다시 실행하세요.")
    if PLACE_PATH.exists() and json.loads(PLACE_PATH.read_text(encoding="utf-8")).get("practice") is not True:
        print("그대로 둠: place.json (실습실 값 파일)")
        return
    PLACE_PATH.write_text(json.dumps(PRACTICE, ensure_ascii=False, indent=2), encoding="utf-8")
    print("연습 파일 저장: place.json")


if __name__ == "__main__":
    main()
