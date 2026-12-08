"""D8 t02 — 경유점에 도착할 때마다 그 번호가 DO 동작 목록에 있는지 묻는다.

실행: python t02_do_branch.py
"""

GRIP_AT, RELEASE_AT = 2, 5
do_steps = {GRIP_AT: "DO 켬", RELEASE_AT: "DO 끔"}
switched = []  # DO를 바꾼 경유점

for n in range(1, 7):
    print(f"{n}번 도착")
    # TODO(빈칸): n이 do_steps의 키에 있으면 True인 조건을 쓴다.
    if ____:
        print("  →", do_steps[n])
        switched.append(n)
print("DO를 바꾼 경유점:", switched)
