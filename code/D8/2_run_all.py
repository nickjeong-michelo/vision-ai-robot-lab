"""D8 실습 2~4 — 4단계를 차례로 실행한다. 한 단계가 멈추면 다음 단계로 가지 않는다.

  1 촬영      ../D5  1_capture_scene.py (실습실) / 0_make_sample.py 장면번호 (연습)  → ../D5/captures/scene_color.png (연습은 ../D5/captures/sample/)
  2 검출      ../D5  2_pick_target.py [sample]                                     → ../D5/target.json (연습은 ../D5/captures/sample/target.json)
  3 좌표변환  ../D6  2_to_base.py [sample]                                         → ../D6/base_target.json (연습 결과는 practice true)
  4 모션+DO   ./     1_pick_place.py [real]                                        → 로봇 이동, DO 켜기·끄기
실행: python 2_run_all.py          연습 (장면 0번)
      python 2_run_all.py 3        연습 장면 3번
      python 2_run_all.py real     실습실 카메라와 로봇 HCR-3A (강사와 함께)
- 단계를 시작하기 전에 그 단계의 출력 파일을 지운다. 지난 결과로 다음 단계가 돌지 않게 한다
- 단계는 종료 코드(끝날 때 돌려주는 숫자, 0이면 정상)가 0이고 출력 파일이 새로 생겨야 통과다
- 로봇은 홈 포즈에서 촬영하고, 4단계가 끝나면 홈 포즈로 돌아와 있다. 4단계가 중간에 멈추면 홈이 아닐 수 있다. 홈으로 돌려놓은 뒤 처음부터 다시 실행한다
실행마다 run_log.csv에 한 줄을 더한다: 시각, 모드, 장면, 결과(완주 또는 멈춘 단계), 멈춘 이유, 단계별 걸린 시간(s)
"""

import codecs
import csv
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

LOG_PATH = Path("run_log.csv")
STAGES = ("촬영", "검출", "좌표변환", "모션+DO")


def stage_plan(real: bool, scene: int) -> list[tuple[str, Path, list[str], list[Path]]]:
    """(단계 이름, 실행 폴더, 스크립트와 인자, 출력 파일) 4개."""
    d5, d6 = Path("../D5"), Path("../D6")
    shot = ["1_capture_scene.py"] if real else ["0_make_sample.py", str(scene)]
    sample = [] if real else ["sample"]  # 연습은 D5 captures/sample 폴더만 읽고 쓴다. 실제 captures와 target.json은 건드리지 않는다
    scene_dir = d5 / "captures" if real else d5 / "captures/sample"
    target_json = d5 / "target.json" if real else scene_dir / "target.json"
    return [
        ("촬영", d5, shot, [scene_dir / "scene_color.png", scene_dir / "scene_depth.tiff"]),
        ("검출", d5, ["2_pick_target.py", *sample], [target_json]),
        ("좌표변환", d6, ["2_to_base.py", *sample], [d6 / "base_target.json"]),
        ("모션+DO", Path("."), ["1_pick_place.py"] + (["real"] if real else []), []),
    ]


def run_stage(folder: Path, args: list[str], outputs: list[Path]) -> str:
    """한 단계를 실행한다. 통과하면 "", 멈추면 멈춘 이유 한 줄."""
    script = folder / args[0]
    if not script.exists():
        return f"{script.as_posix()}가 없습니다"
    if any("_" * 4 in line.split("#")[0] for line in script.read_text(encoding="utf-8").splitlines()):
        return f"{script.as_posix()}에 빈칸(밑줄 4개)이 남아 있습니다. 그 파일의 TODO 빈칸을 먼저 채우세요"
    for out in outputs:
        out.unlink(missing_ok=True)
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}  # 멈춘 이유(stderr, 오류 메시지를 내보내는 통로)를 한글 그대로 읽는다
    proc = subprocess.Popen([sys.executable, *args], cwd=folder, env=env, stderr=subprocess.PIPE)
    # input()의 안내 문구(「…Enter >」)는 stderr로 나온다. 모아 두기만 하면 화면에 안 보여 멈춘 것처럼 보이므로, 받는 대로 화면에도 낸다
    decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")
    parts = []
    while chunk := proc.stderr.read1(4096):
        text = decoder.decode(chunk)
        sys.stderr.write(text)
        sys.stderr.flush()
        parts.append(text)
    proc.wait()
    lines = "".join(parts).splitlines()
    last = max((i for i, line in enumerate(lines) if line.strip()), default=None)
    if proc.returncode != 0 and last is not None:
        reason = lines[last]
        if "No module named" in reason:
            reason += " (torch 같은 패키지가 없다. README 0. 준비 4번의 설치 명령을 실행하세요)"
    elif proc.returncode != 0:
        reason = f"종료 코드 {proc.returncode}"
    else:
        reason = ""
    if reason:
        return reason
    missing = [out.as_posix() for out in outputs if not out.exists()]
    if missing:
        return f"출력 파일이 만들어지지 않았습니다: {', '.join(missing)}"
    return ""


def write_log(row: list[str]) -> None:
    new = not LOG_PATH.exists()
    with LOG_PATH.open("a", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["시각", "모드", "장면", "결과", "멈춘 이유", *(f"{s}_s" for s in STAGES)])
        w.writerow(row)


def main() -> None:
    arg = sys.argv[1] if len(sys.argv) > 1 else "0"
    real = arg == "real"
    if not real and not arg.isdigit():
        raise SystemExit("python 2_run_all.py, python 2_run_all.py 3 (연습 장면 번호), python 2_run_all.py real 중 하나로 실행하세요.")
    scene = "-" if real else arg
    when = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"{'실습실' if real else '연습'} 실행  장면 {scene}")

    seconds: list[str] = []
    result, reason = "완주", ""
    for i, (name, folder, args, outputs) in enumerate(stage_plan(real, 0 if real else int(arg)), 1):
        print(f"\n[{i}/4 {name}] {folder.as_posix()}  python {' '.join(args)}", flush=True)
        start = time.monotonic()
        reason = run_stage(folder, args, outputs)
        seconds.append(f"{time.monotonic() - start:.1f}")
        if reason:
            result = f"{i}단계 {name}"
            print(f"\n{i}단계 {name}에서 멈췄습니다: {reason}")
            print("다음 단계는 실행하지 않았습니다.")
            break
    else:
        print("\n4단계 완주: 촬영 → 검출 → 좌표변환 → 모션+DO")

    write_log([when, "실습실" if real else "연습", scene, result, reason, *seconds, *[""] * (4 - len(seconds))])
    print(f"기록: {LOG_PATH.as_posix()}  단계별 시간 {' / '.join(seconds)} s")
    if reason:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
