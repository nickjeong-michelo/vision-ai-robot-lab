"""D7 t01 — 연습 파일로 만든 base_target.json은 practice가 true다. 1_save_place.py는 이 값을 place.json에 그대로 옮기고, practice가 true인 파일이 있으면 real은 로봇을 움직이지 않는다.

실행: python t01_practice_flag.py
"""

base = {"x_mm": 535.5, "y_mm": 98.0, "practice": True}  # 연습 파일로 만든 base_target.json

# TODO(빈칸): 1_save_place.py는 base의 practice 값을 place에 그대로 둔다. place의 practice에 쓸 값(True 또는 False)을 쓴다.
place = {"x_mm": base["x_mm"], "y_mm": base["y_mm"], "practice": ____}
print("place.json:", place)
print("real:", "거부, 연습 파일" if place["practice"] else "허용")
