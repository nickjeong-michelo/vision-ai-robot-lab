"""D9 앱 「전체 계획」의 재촬영 단계 — 물체 하나를 옮기고 홈 포즈로 돌아온 뒤 터미널 입력 없이 장면을 다시 찍는다.

앱이 code/D5 폴더에서 실행한다: python ../D9/recapture.py   (직접 실행하지 않는다)
- D5 1_capture_scene.py를 그대로 쓴다. 파일은 고치지 않고, 카메라 번호와 Enter를 묻는 input()에 "0"으로 답한다
"""

import builtins
import runpy
from pathlib import Path

if not Path("captures/floor_depth.tiff").exists():  # 없으면 1_capture_scene.py가 물체가 놓인 작업대를 빈 바닥으로 찍는다
    raise SystemExit("captures/floor_depth.tiff가 없습니다. 작업대를 비우고 code/D5에서 python 1_capture_scene.py new를 실행하세요.")
builtins.input = lambda _prompt="": "0"  # shortcut: 늘 0번 카메라를 쓴다, 카메라를 두 대 이상 물리면 번호를 넘겨받게 고친다
runpy.run_path("1_capture_scene.py", run_name="__main__")
