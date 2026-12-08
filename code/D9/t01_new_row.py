"""D9 t01 — 이번 실행이 run_log.csv에 더한 줄은 맨 끝 줄이다.

실행: python t01_new_row.py
"""

rows = [
    ["시각", "모드", "장면", "결과"],
    ["12-01 10:00", "연습", "0", "완주"],
]
before = len(rows)
rows.append(["12-02 09:30", "연습", "5", "3단계 좌표변환"])  # 2_run_all.py가 더한 줄이라고 하자

# TODO(빈칸): 이번 실행이 더한 줄. 리스트의 맨 끝 줄을 음수 번호로 고른다.
new = rows[____]
print("이번 줄:", new)
print("결과 칸(번호 3):", new[3])
print("줄이 늘었나:", len(rows) > before)
