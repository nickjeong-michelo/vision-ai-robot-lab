"""D4 t02 — 남은 사진을 5장마다 1장 검증용으로 나눈다. 1_export_dataset.py의 split 계산과 같은 줄.

실행: python t02_val_split.py
"""

VAL_EVERY = 5

for n_kept in (12, 4):
    kept = [f"s{n:03d}" for n in range(n_kept)]  # 뺀 사진을 제외하고 남은 사진
    train, val = [], []
    for i, shot in enumerate(kept):
        # TODO(빈칸): i가 4, 9, ... (5장째마다)이면 True
        is_val = ____
        (val if is_val else train).append(shot)
    print(f"남은 {n_kept}장 -> val {val}, train {len(train)}장")
