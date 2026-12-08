"""D8 t05 — 한 단계가 통과했는지는 종료 코드와 출력 파일로 정한다.

실행: python t05_pass_check.py
"""

outputs = ["captures/scene_color.png", "captures/scene_depth.tiff"]
existing = {"captures/scene_color.png"}  # 지금 실제로 있는 파일
returncode = 0

# TODO(빈칸): outputs 중 existing에 없는 파일만 리스트로 모은다.
missing = ____
if returncode != 0:
    print("멈춤: 종료 코드", returncode)
elif missing:
    print(f"멈춤: {', '.join(missing)}이 만들어지지 않았습니다")
else:
    print("통과")
