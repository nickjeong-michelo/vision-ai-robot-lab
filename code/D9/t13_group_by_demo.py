"""D9 t13 — 기록을 시연(시작 시각)과 모드마다 묶는다.

실행: python t13_group_by_demo.py
"""

rows = [
    {"시연": "12-23 13:20", "모드": "실습실", "결과": "완주"},
    {"시연": "12-23 13:20", "모드": "실습실", "결과": "2단계 검출"},
    {"시연": "12-23 10:20", "모드": "연습", "결과": "완주"},
]

groups: dict[str, list[dict[str, str]]] = {}
for r in rows:
    name = f"시연 {r['시연']}  {r['모드']}"
    # TODO(빈칸): name 묶음이 없으면 빈 목록을 만들고, 있으면 있는 목록을 돌려주는 dict 메서드 호출(이름은 setdefault, 인자는 키와 기본값 둘). 뒤에 줄을 더한다.
    ____.append(r)
for name, group in groups.items():
    print(f"[{name}]  {len(group)}회  완주 {sum(r['결과'] == '완주' for r in group)}")
