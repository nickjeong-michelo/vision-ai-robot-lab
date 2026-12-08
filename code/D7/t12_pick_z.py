"""D7 t12 — 물체 자리가 바뀌면 물체 윗면 Z가 달라져 2번 Z도 바뀐다. 놓을 곳은 그대로라 5번 Z는 같다.

실행: python t12_pick_z.py
"""

DOWN_MM = 20.0
tops = [42.3, 25.8, 44.6, 30.0, 38.5]  # 물체를 다섯 자리에 놓았을 때 윗면 Z (mm). 연습용 예시 값
place_down_z = 40.0 + DOWN_MM  # 놓을 곳 윗면 Z 40.0 mm는 그대로

# 놓을 곳이 같으니 5번 Z는 바뀌지 않는다. 바뀌는 것은 2번 Z뿐이다.
# TODO(빈칸): 자리마다 집는 높이(윗면 Z + DOWN_MM)를 모은 리스트를 만든다.
pick_z = ____
for n, z in enumerate(pick_z, 1):
    print(f"{n}회  2번 Z {z:.1f} mm  5번 Z {place_down_z:.1f} mm")
print("2번 Z가 가장 낮은 회:", pick_z.index(min(pick_z)) + 1, "회")
