"""D7 실습 1 — 놓을 곳에 둔 물체의 베이스 좌표(../D6/base_target.json)를 place.json으로 저장한다.

순서: 물체를 놓을 곳에 둔다 → D5 1_capture_scene.py, 2_pick_target.py → D6 2_to_base.py → python 1_save_place.py
저장한 뒤에는 물체를 집을 자리로 옮기고 D5, D6을 다시 실행한다. 그래야 base_target.json이 집을 자리가 된다.
놓을 곳은 카메라 화면 안이어야 한다.
"""

import json
from pathlib import Path

BASE_PATH = Path("../D6/base_target.json")
PLACE_PATH = Path("place.json")


def main() -> None:
    if not BASE_PATH.parent.exists():
        raise SystemExit("../D6 폴더가 없습니다. code/D7 폴더에서 실행하세요: cd code/D7")
    if not BASE_PATH.exists():
        raise SystemExit("../D6/base_target.json이 없습니다. 물체를 놓을 곳에 두고 D5, D6을 먼저 실행하세요.")
    base = json.loads(BASE_PATH.read_text(encoding="utf-8"))
    if PLACE_PATH.exists() and base.get("practice") is not False:
        try:
            old_practice = json.loads(PLACE_PATH.read_text(encoding="utf-8")).get("practice")
        except ValueError:
            old_practice = True
        if old_practice is False:
            raise SystemExit("그대로 둠: place.json은 실습실 값인데 ../D6/base_target.json은 연습 파일입니다. 덮어쓰려면 place.json을 지우고 다시 실행하세요.")
    place = {
        "practice": base.get("practice") is not False,
        "name": "놓을 곳",
        "x_mm": base["x_mm"],
        "y_mm": base["y_mm"],
        "z_mm": base["z_mm"],
    }
    PLACE_PATH.write_text(json.dumps(place, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"저장: place.json  X {place['x_mm']:.1f}  Y {place['y_mm']:.1f}  Z {place['z_mm']:.1f} mm")
    if place["practice"]:
        print("연습 파일로 계산한 값입니다. 실습실 로봇에는 쓰지 않습니다.")
    print("이제 물체를 집을 자리로 옮기고 D5 1_capture_scene.py, 2_pick_target.py, D6 2_to_base.py를 다시 실행하세요.")


if __name__ == "__main__":
    main()
