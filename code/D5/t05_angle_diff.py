"""D5 t05 — 두 각도의 차이를 −90° 이상 90° 미만으로 맞춘다. 3_check_with_depth.py의 Δ각도와 같다.

실행: python t05_angle_diff.py
"""

# (모델 각도, depth 방식 각도). 긴 변 방향은 180° 돌려도 같다.
pairs = [(30.0, 31.0), (-85.0, 88.0), (0.0, -90.0), (60.0, -118.0)]
# 180° 차이는 같은 방향이므로 맞춘 값이 0에 가까우면 같은 방향이다.
# 맞춘 값의 범위는 −90° 이상 90° 미만이다.

print("그냥 뺀 값 → 맞춘 값 → 같은 방향(|차이| ≤ 5°)")
for model, depth in pairs:
    # TODO(빈칸): model − depth를 −90 이상 90 미만으로 맞춘다. (… + 90) % 180 − 90을 쓴다.
    d_angle = ____
    print(f"{model - depth:7.1f} → {d_angle:6.1f} →", "예" if abs(d_angle) <= 5 else "아니오")
