"""D8 t01 — DO를 켤 경유점 번호를 이름 목록에서 찾는다.

실행: python t01_grip_at.py
"""

names = ["물체 위", "집는 높이", "다시 물체 위", "놓을 곳 위", "놓는 높이", "다시 놓을 곳 위"]

# TODO(빈칸): "집는 높이"가 몇 번 경유점인지 쓴다. 경유점 번호는 1부터 세고, 리스트의 index는 0부터 센다.
GRIP_AT = ____
print("DO 켬 경유점:", GRIP_AT)
print("그 이름:", names[GRIP_AT - 1])

RELEASE_AT = 5
for n, name in enumerate(names, 1):
    mark = "DO 켬" if n == GRIP_AT else ("DO 끔" if n == RELEASE_AT else "")
    print(n, name, mark)
