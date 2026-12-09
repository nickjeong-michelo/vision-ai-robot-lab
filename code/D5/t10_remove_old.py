"""D5 t10 — 실행을 시작하자마자 지난 target.json을 지운다. 파일이 이미 없어도 오류가 나지 않아야 한다.

실행: python t10_remove_old.py
"""

from pathlib import Path

TARGET_PATH = Path("captures") / "t10_target.json"
TARGET_PATH.parent.mkdir(exist_ok=True)
TARGET_PATH.write_text("{}", encoding="utf-8")  # 지난 실행이 남긴 파일

for run in (1, 2):  # 두 번 실행한 것처럼. 둘째 번에는 파일이 이미 없다
    # TODO(빈칸): TARGET_PATH 파일을 지운다. 파일이 없어도 오류가 없게 하는 Path.unlink의 missing_ok 인자를 쓴다.
    ____
    print(f"{run}번째 실행: target.json 있음 =", TARGET_PATH.exists())
