"""D9 앱 「전체 계획」의 검출 단계 — 찍은 장면에서 물체를 모두 찾아 클래스마다 목표 파일을 하나씩 만든다.

앱이 code/D5 폴더에서 실행한다: python ../D9/detect_all.py   (직접 실행하지 않는다)
- D5 2_pick_target.py를 그대로 쓴다. 파일은 고치지 않고, 메모리에서 TARGET만 클래스마다 바꿔 부른다
- 모델은 한 번만 돌린다. 같은 클래스가 여러 개면 2_pick_target.py와 같이 점수가 가장 높은 것 하나를 고른다
결과: captures/plan/plan.json = [{class, name, count, dir} 또는 {class, name, count, reason}], captures/plan/<클래스 번호>/ 에 target.json, target_mask.png, target.png
"""

import importlib.util
import json
import shutil
import sys
from pathlib import Path

PLAN = Path("captures/plan")
KEEP = (Path("target.json"), Path("captures/target_mask.png"), Path("captures/target.png"))


def load_pick():
    """D5 2_pick_target.py. 모델 읽기와 검출은 처음 한 번만 하고 결과를 다시 쓴다."""
    sys.path.insert(0, str(Path.cwd()))
    spec = importlib.util.spec_from_file_location("d5_pick_target", "2_pick_target.py")
    pick = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pick)
    model = pick.load_model(pick.device())
    detect, found = pick.detect, []

    def detect_once(*args):
        if not found:
            found.append(detect(*args))
        return found[0]

    pick.load_model, pick.detect = lambda _dev: model, detect_once
    return pick, model[1], found


def main() -> None:
    shutil.rmtree(PLAN, ignore_errors=True)
    pick, classes, found = load_pick()
    try:
        pick.main()
    except SystemExit:  # TARGET 물체가 장면에 없어도 된다. 검출까지 못 갔으면 그 이유로 멈춘다
        if not found:
            raise
    labels = [int(label) for label in found[0][1]]
    if not labels:
        raise SystemExit("사진에서 물체를 하나도 찾지 못했습니다. 물체가 카메라 안에 있는지 보고 다시 찍으세요.")
    plan = []
    for label in sorted(set(labels)):
        item = {"class": label, "name": classes[label], "count": labels.count(label)}
        pick.TARGET = label
        try:
            pick.main()
        except SystemExit as e:
            plan.append({**item, "reason": str(e)})
            continue
        folder = PLAN / str(label)
        folder.mkdir(parents=True)
        for path in KEEP:
            shutil.copy(path, folder / path.name)
        plan.append({**item, "dir": folder.as_posix()})
    PLAN.mkdir(parents=True, exist_ok=True)
    (PLAN / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
