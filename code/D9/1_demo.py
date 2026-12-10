"""D9 실습 1, 3 — 연속 시연. ../D8/2_run_all.py를 DEMO_RUNS번 이어서 실행하고, 회마다 demo_log.csv에 한 줄을 남긴다.

실행: python 1_demo.py         연습. 장면 5번부터 DEMO_RUNS개 (D8에서 쓰지 않은 배치. 회마다 물체 자리가 다르다)
      python 1_demo.py real    실습실 카메라와 로봇 HCR-3A (강사와 함께, 비상정지 버튼 옆에 한 사람)
연속 시연 규칙
- 회 사이에는 물체 자리만 바꾼다. 코드와 설정 파일은 고치지 않는다
- 로봇은 매 회 홈 포즈로 돌아와 다음 회를 홈 포즈에서 촬영한다. 회 사이에 로봇 자세는 건드리지 않는다
- 한 회가 멈춰도 다음 회로 간다. 멈춘 단계와 이유는 기록에 남는다
- 실습실: 4단계를 끝까지 간 회마다 펜던트 I/O 화면을 본 사람이 DO 순서(2번 켬, 5번 끔)를 답한다
결과: demo_log.csv  시연(시작 시각), 회, 2_run_all.py가 ../D8/run_log.csv에 더한 줄, DO 확인(예 / 아니오 / 연습)
필요: ../D8 (빈칸을 채운 1_pick_place.py와 2_run_all.py), 그리고 D8이 읽는 ../D5, ../D6, ../D7
"""

import csv
import subprocess
import sys
import tokenize
from datetime import datetime
from pathlib import Path

DEMO_RUNS = 5  # 연속 시연 횟수. 강사가 바꾸라고 하면 이 값을 바꾼다
FIRST_SCENE = 5  # 연습 장면 시작 번호. D8 실습 2에서 0~4번을 썼다
D8_DIR = Path("../D8")
RUN_LOG = D8_DIR / "run_log.csv"
DEMO_LOG = Path("demo_log.csv")


def read_rows(path: Path) -> list[list[str]]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f))


def check_d8() -> None:
    """D8의 2_run_all.py가 없거나 D8 1_pick_place.py, D7 2_move_path.py에 빈칸이 남았으면 시연 전에 멈춘다. 시연 중에 같은 이유로 N번 멈추지 않게 한다."""
    if not (D8_DIR / "2_run_all.py").exists():
        raise SystemExit("../D8/2_run_all.py가 없습니다. code/D9를 code/D8 옆에 두세요.")
    for rel in ("../D8/1_pick_place.py", "../D7/2_move_path.py"):  # D8 4단계가 D7 2_move_path.py를 가져다 쓴다
        if not Path(rel).exists():
            raise SystemExit(f"{rel}가 없습니다. code/D9를 code/D5~D8 옆에 두세요.")
        with Path(rel).open("rb") as f:  # 문자열·주석 안의 ____는 빈칸이 아니다. 코드 이름으로 쓴 것만 센다
            names = [t.string for t in tokenize.tokenize(f.readline) if t.type == tokenize.NAME]
        if "____" in names:
            raise SystemExit(f"{rel}에 빈칸(____)이 남아 있습니다. 해당 날의 빈칸을 먼저 채우세요. (code/D9에서 실행 중이면 그 파일을 열어 ____를 찾는다)")


def run_once(real: bool, scene: int) -> list[str]:
    """2_run_all.py를 한 번 실행하고, 그 실행이 run_log.csv에 더한 줄을 돌려준다."""
    before = len(read_rows(RUN_LOG))
    subprocess.run([sys.executable, "2_run_all.py", "real" if real else str(scene)], check=False, cwd=D8_DIR)
    rows = read_rows(RUN_LOG)
    if len(rows) <= max(before, 1):  # 처음이면 열 이름 줄과 함께 2줄이 생긴다
        raise SystemExit("2_run_all.py가 run_log.csv에 기록을 남기지 않았습니다. 바로 위 오류를 강사에게 보여 주세요.")
    return rows[-1]


def ask_do() -> str:
    """I/O 화면을 본 사람의 답. 예 / 아니오."""
    while True:
        answer = input("I/O 화면: DO가 2번에서 켜지고 5번에서 꺼졌나요? (y/n) ").strip().lower()
        if answer in ("y", "n"):
            return "예" if answer == "y" else "아니오"


def write_demo(header: list[str], row: list[str]) -> None:
    new = not DEMO_LOG.exists()
    with DEMO_LOG.open("a", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["시연", "회", *header, "DO 확인"])
        w.writerow(row)


def main() -> None:
    arg = sys.argv[1:]
    if arg not in ([], ["real"]):
        raise SystemExit("python 1_demo.py (연습)나 python 1_demo.py real (실습실)로 실행하세요.")
    real = arg == ["real"]
    check_d8()
    demo = datetime.now().strftime("%Y-%m-%d %H:%M")
    print(f"연속 시연 {demo}  {'실습실' if real else '연습'} {DEMO_RUNS}회. 회 사이에는 물체 자리만 바꿉니다.")

    results = []
    for k in range(1, DEMO_RUNS + 1):
        scene = FIRST_SCENE + k - 1
        print(f"\n===== {k}/{DEMO_RUNS}회 =====", flush=True)
        if real:
            input("물체 자리를 바꾸세요. 앞 회가 4단계를 완주했거나 강사가 로봇을 홈 포즈로 돌려놓았고, I/O 화면의 DO가 꺼져 있으면 Enter ")
        row = run_once(real, scene)
        finished = row[3] == "완주"
        do = (ask_do() if real else "연습") if finished else ""
        write_demo(read_rows(RUN_LOG)[0], [demo, str(k), *row, do])
        results.append(row[3] if do != "아니오" else "DO 순서 틀림")

    print(f"\n연속 시연 {demo} 끝")
    for k, result in enumerate(results, 1):
        print(f"  {k}회  {result}")
    print(f"완주 {results.count('완주')}/{DEMO_RUNS}  기록: {DEMO_LOG.as_posix()}  정리: python 2_summarize_log.py")


if __name__ == "__main__":
    main()
