"""D9 t06 — 4단계를 끝까지 갔어도 DO 확인이 「아니오」면 완주에서 뺀다.

실행: python t06_done_do.py
"""

finished = [  # 4단계를 끝까지 간 회. 연습은 DO 확인 칸에 「연습」을 쓴다
    {"회": "1", "DO 확인": "예"},
    {"회": "2", "DO 확인": "아니오"},
    {"회": "3", "DO 확인": "예"},
    {"회": "4", "DO 확인": "연습"},
]

# TODO(빈칸): DO 확인이 「아니오」가 아닌 회만 남긴다. 「아니오와 같지 않다」는 연산자 하나를 쓴다.
done = [r for r in finished if r.get("DO 확인") ____ "아니오"]
print(f"완주 {len(done)}/{len(finished)}")
print("4단계는 끝났지만 DO 순서가 틀린 회:", len(finished) - len(done))
