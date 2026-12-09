"""D8 t06 — 단계를 시작하기 전에 지난번 출력 파일을 지운다.

실행: python t06_clear_output.py
"""

import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    out = Path(folder) / "target.json"
    out.write_text("지난 실행의 결과", encoding="utf-8")
    print("지난 실행이 남긴 파일이 있다:", out.exists())
    # TODO(빈칸): 단계를 시작하기 전에 out을 지운다. 파일이 없어도 오류가 나지 않게 한다. Path의 unlink 메서드를 쓰고, 없어도 오류가 나지 않게 하는 인자 이름은 missing_ok다.
    ____
    print("단계를 시작할 때 파일이 있다:", out.exists())
