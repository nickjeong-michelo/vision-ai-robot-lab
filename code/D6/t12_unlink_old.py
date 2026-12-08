"""D6 t12 — 계산을 시작하기 전에 지난 결과 파일부터 지운다. 2_to_base.py main 첫 줄과 같다.

실행: python t12_unlink_old.py
"""

from pathlib import Path

BASE = Path("captures") / "t11_base_target.json"
BASE.parent.mkdir(exist_ok=True)
BASE.write_text('{"x_mm": 535.5}', encoding="utf-8")  # 지난 실행 결과가 남아 있다

# TODO(빈칸): 지난 결과 파일을 지운다. 파일이 없어도 오류가 나지 않게 BASE.unlink에 missing_ok=True를 준다.
____
target_found = False  # 이번에는 target.json이 없어 계산을 못 한다
if not target_found:
    print("계산하지 못함. 남은 결과 파일이 있나:", BASE.exists())
