"""D8 t05 — 한 단계가 통과했는지는 종료 코드(프로그램이 끝날 때 돌려주는 숫자, 0이면 정상)와 출력 파일로 정한다.

실행: python t05_pass_check.py
"""

outputs = ["captures/scene_color.png", "captures/scene_depth.tiff"]
existing = {"captures/scene_color.png"}  # 지금 실제로 있는 파일
returncode = 0

# TODO(빈칸): outputs에는 있고 existing에는 없는 파일을 구한다. 두 목록을 집합으로 보고 빼기(차집합)를 쓴다.
missing = ____
if returncode != 0:
    print("멈춤: 종료 코드", returncode)
elif missing:
    print(f"멈춤: 출력 파일이 만들어지지 않았습니다: {', '.join(sorted(missing))}")
else:
    print("통과")
