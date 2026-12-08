"""D8 t14 — run_log.csv에서 실습실 실행 줄만 고른다.

실행: python t14_count_real.py
"""

import csv
import io
from collections import Counter

LOG = """시각,모드,장면,결과,멈춘 이유
2026-12-22 11:05:10,연습,0,완주,
2026-12-22 11:20:41,연습,1,완주,
2026-12-22 13:31:02,실습실,-,완주,
2026-12-22 13:40:15,실습실,-,2단계 검출,목표 물체가 없습니다
2026-12-22 13:48:50,실습실,-,완주,
2026-12-22 14:50:20,실습실,-,3단계 좌표변환,T_base_cam.json이 없습니다
"""
rows = list(csv.reader(io.StringIO(LOG)))[1:]  # 머리글 줄은 뺀다

# TODO(빈칸): 모드 열(번호 1)이 "실습실"인 줄만 리스트로 모은다.
real_rows = ____
print("실습실 줄:", len(real_rows))
for result, count in Counter(r[3] for r in real_rows).items():
    print(f"  {result}: {count}")
