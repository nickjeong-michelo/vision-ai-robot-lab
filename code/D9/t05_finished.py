"""D9 t05 — 결과 칸이 「완주」인 회만 골라 완주 수를 센다.

실행: python t05_finished.py
"""

rows = [
    {"회": "1", "결과": "완주"},
    {"회": "2", "결과": "2단계 검출"},
    {"회": "3", "결과": "완주"},
    {"회": "4", "결과": "4단계 모션+DO"},
    {"회": "5", "결과": "완주"},
]

# TODO(빈칸): 4단계를 끝까지 간 회의 결과 칸 값.
finished = [r for r in rows if r["결과"] == ____]
print(f"완주 {len(finished)}/{len(rows)}")
print("완주가 아닌 회의 결과 칸:", [r["결과"] for r in rows if r not in finished])
