"""D8 t08 — run_log.csv 한 줄은 단계가 멈춰도 단계별 시간 칸이 4개다.

실행: python t08_log_row.py
"""

import csv
import sys

seconds = ["0.4", "7.1"]  # 2단계에서 멈춰 두 단계만 쟀다
names = ["촬영_s", "검출_s", "좌표변환_s", "모션+DO_s"]  # run_log.csv의 시간 칸 이름
print("시간 칸 이름:", names)

# TODO(빈칸): 실행하지 못한 단계 칸을 빈 문자열로 채운 리스트. 칸 수가 4가 되게 한다. 리스트에 곱셈을 하면 반복된다(예: [""] * 3은 빈 문자열 3개). 4에서 len(seconds)를 뺀 개수만큼 만든다.
row = [*seconds, *____]
csv.writer(sys.stdout, lineterminator="\n").writerow(row)
print("칸 수:", len(row))
