"""D3 t02 — 이름이 `____`로 남은 클래스가 있는지 찾는다. 3_label_blobs.py가 CLASSES를 안 고쳤으면 멈추는 방법이다.

실행: python t02_classes_unset.py
"""

def is_unset(classes):
    # TODO(빈칸): 이름 목록(classes.values())에 "____"가 들어 있으면 True
    return ____


print("둘째 이름을 안 고침:", is_unset({1: "상자", 2: "____"}))
print("모두 고침:", is_unset({1: "상자", 2: "원통"}))
