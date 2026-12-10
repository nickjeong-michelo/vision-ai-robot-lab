"""D9 t09 — demo_log.csv에 남지 않은 회도 N에 더한다.

실행: python t09_total_n.py
"""

done_k = 3  # 2_summarize_log.py가 낸 완주 수
logged_n = 4  # 2_summarize_log.py가 낸 N (demo_log.csv에 남은 회 수)
stopped = 1  # 비상정지 뒤 Ctrl+C를 먼저 눌러 줄을 쓰기 전에 끝난 회(드문 경우). demo_log.csv에 없다
not_run = 1  # 비상정지 뒤 하지 않은 남은 회. 이것도 demo_log.csv에 없다

# TODO(빈칸): 시연하려던 전체 회 수. 윗줄 변수 logged_n, stopped, not_run을 이름으로 더한다. 숫자를 직접 쓰지 않는다.
n = ____
print("demo_log.csv에 남은 회:", logged_n)
print("기록에 없는 회:", stopped + not_run)
print(f"완주 {done_k}/{n}")
