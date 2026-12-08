"""D8 t12 — 멈춘 이유는 stderr에서 빈 줄을 뺀 마지막 줄이다.

실행: python t12_stderr_reason.py
"""

stderr = "경고: GPU 없음\n\n안전 검사: Y -400.0 mm가 범위 밖입니다.\n"
returncode = 1  # 이 단계는 오류로 끝났다
lines = [line for line in stderr.splitlines() if line.strip()]

# TODO(빈칸): lines의 마지막 줄을 쓴다. 경고 줄이 앞에 있어도 이유는 마지막 줄이다.
reason = ____
print("종료 코드:", returncode)
print("줄 수:", len(lines))
print("멈춘 이유:", reason)
print("→ run_log.csv 「멈춘 이유」 칸")
