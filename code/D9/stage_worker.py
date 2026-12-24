"""D9 앱의 촬영·검출·좌표변환을 빨리 돌리는 상주 프로세스. 앱(9_app.py)이 켤 때 함께 켜고 끈다. 직접 실행하지 않는다.

단계마다 Python을 새로 켜면 torch와 model.pt를 읽고 GPU를 준비하는 데 매번 10초가 넘게 걸린다(검출 계산은 0.2초쯤이다).
여기서는 한 번만 준비하고, 단계 스크립트(D5, D6)는 실행할 때마다 파일을 새로 읽는다. 그래서 TARGET 같은 값을 고치면 다음 실행에 반영된다.
D5 detector.py나 model.pt가 바뀌면 모델도 다시 읽는다. 카메라 연결은 「전체 계획」의 재촬영(recapture.py)에서 한 번 맺으면 유지하고, 다른 프로그램이 카메라를 쓰기 전에 앱이 끊는다.
"""

import importlib
import json
import os
import runpy
import signal
import subprocess
import sys
import threading
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAMES = {"No module named 'mecheye'": " (카메라 SDK가 없다. 연습 노트북에서 real을 돌렸다면 정상이다)", "No module named": " (torch 같은 패키지가 없다. README 0. 준비 4번의 설치 명령을 실행하세요)"}


class Worker:
    """앱 쪽 손잡이. run()은 D8 2_run_all.py의 run_stage와 같은 값을 돌려준다: 통과하면 "", 멈추면 이유 한 줄."""

    def __init__(self, root: Path) -> None:
        self.root, self.lock, self.proc = root, threading.Lock(), None

    def _ask(self, **request) -> str:
        with self.lock:
            if self.proc is None or self.proc.poll() is not None:
                env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
                self.proc = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), str(self.root)], env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
            try:
                self.proc.stdin.write(json.dumps(request).encode() + b"\n")
                self.proc.stdin.flush()
                line = self.proc.stdout.readline()
            except OSError:
                line = b""
            if not line:
                self.close()
                return "촬영·검출 프로세스가 꺼졌습니다. 다시 누르면 새로 켭니다. 앱을 띄운 터미널의 오류를 확인하세요"
            return json.loads(line)

    def warm_up(self) -> None:
        """모델을 미리 읽어 둔다. 앱을 켤 때 뒤에서 돌린다. 실패해도 검출할 때 이유가 나온다."""
        threading.Thread(target=lambda: self._ask(do="warm"), daemon=True).start()

    def run(self, folder: Path, args: list[str], outputs: list[Path]) -> str:
        script = folder / args[0]
        if not script.exists():
            return f"{script.as_posix()}가 없습니다"
        if any("_" * 4 in line.split("#")[0] for line in script.read_text(encoding="utf-8").splitlines()):
            return f"{script.as_posix()}에 빈칸(밑줄 4개)이 남아 있습니다. 그 파일의 TODO 빈칸을 먼저 채우세요"
        for out in outputs:
            out.unlink(missing_ok=True)
        reason = self._ask(do="run", folder=str(folder), args=args)
        if reason:
            return reason
        missing = [out.as_posix() for out in outputs if not out.exists()]
        return f"출력 파일이 만들어지지 않았습니다: {', '.join(missing)}" if missing else ""

    def release_camera(self) -> None:
        """카메라 연결을 끊는다. 1_capture_scene.py를 따로 실행하기 전에 부른다."""
        if self.proc is not None and self.proc.poll() is None:
            self._ask(do="release")

    def close(self) -> None:
        if self.proc is not None:
            self.proc.kill()
            self.proc = None


class Stages:
    """상주 프로세스 쪽. 모델과 카메라를 들고 있다."""

    def __init__(self, root: Path) -> None:
        self.d5 = root / "D5"
        self.camera = self.model = self.stamp = None

    def _enter(self, folder: Path) -> None:
        os.chdir(folder)
        sys.path[0] = str(folder)

    def _ready_detector(self) -> None:
        """detector 모듈의 load_model을 이미 읽은 모델을 돌려주는 함수로 바꿔 둔다. 파일이 바뀌었으면 다시 읽는다."""
        files = [self.d5 / "detector.py", self.d5 / "model.pt"]
        stamp = [f.stat().st_mtime_ns if f.exists() else 0 for f in files]
        if stamp == self.stamp:
            return
        self.stamp = self.model = None
        sys.modules.pop("detector", None)
        detector = importlib.import_module("detector")
        load = detector.load_model

        def load_once(dev):
            if self.model is None:
                self.model = load(dev)
            return self.model

        detector.load_model = load_once
        self.stamp = stamp

    def warm(self) -> None:
        import numpy as np

        self._enter(self.d5)
        self._ready_detector()
        detector = sys.modules["detector"]
        dev = detector.device()
        model, _ = detector.load_model(dev)
        detector.detect(model, np.zeros((1024, 1280, 3), np.uint8), dev)  # GPU는 첫 계산만 몇 초 걸린다

    def release(self) -> None:
        if self.camera is not None:
            self.camera.disconnect()
            self.camera = None

    def _capture_now(self) -> None:
        """1_capture_scene.py now와 같은 일을 하되 카메라 연결을 유지한다. 찍지 못하면 한 번 새로 연결해 다시 찍는다."""
        sys.modules.pop("1_capture_scene", None)
        scene = importlib.import_module("1_capture_scene")
        scene.prepare_now()
        for _ in range(2):
            if self.camera is None:
                self.camera = scene.connect_saved()
            if scene.shoot(self.camera):
                return
            self.release()
        raise SystemExit("카메라가 사진을 찍지 못했습니다. 카메라 전원과 케이블을 확인하세요")

    def run(self, folder: str, args: list[str]) -> None:
        self._enter(Path(folder))
        if args in (["1_capture_scene.py", "now"], ["../D9/recapture.py"]):  # recapture.py도 입력 없이 찍는 일이라 연결을 유지하며 찍는다
            self._capture_now()
            return
        if Path(folder) == self.d5 and args[0] in ("2_pick_target.py", "../D9/detect_all.py"):  # detect_all.py는 2_pick_target.py를 통해 detector.load_model을 부른다
            self._ready_detector()
        sys.argv = args
        runpy.run_path(args[0], run_name="__main__")

    def answer(self, request: dict) -> str:
        """요청 하나를 하고 "" 또는 멈춘 이유 한 줄을 돌려준다."""
        try:
            do = request.pop("do")
            {"warm": self.warm, "release": self.release, "run": self.run}[do](**request)
        except SystemExit as e:
            if e.code in (None, 0):
                return ""
            lines = [line for line in str(e.code).splitlines() if line.strip()]
            return lines[-1] if lines else "이유 없이 멈췄습니다"
        except Exception as e:
            traceback.print_exc()
            reason = f"{type(e).__name__}: {e}"
            return reason + next((why for text, why in NAMES.items() if text in reason), "")
        return ""


def main() -> None:
    signal.signal(signal.SIGINT, signal.SIG_IGN)  # Ctrl+C는 앱이 받는다. 앱이 끝나면 입력이 닫혀 여기도 끝난다
    replies = os.fdopen(os.dup(1), "wb")
    os.dup2(2, 1)  # 답은 replies로만 보낸다. 스크립트와 카메라 SDK가 찍는 글은 앱을 띄운 터미널로 간다
    sys.stdout = sys.stderr
    requests = os.fdopen(os.dup(0), "rb")
    sys.stdin = open(os.devnull, encoding="utf-8")  # 스크립트가 input()으로 앱의 요청을 읽어 버리지 않게 한다
    stages = Stages(Path(sys.argv[1]))
    for line in requests:
        reply = stages.answer(json.loads(line))
        replies.write(json.dumps(reply).encode() + b"\n")
        replies.flush()
    stages.release()


if __name__ == "__main__":
    main()
