# D5 · Project ⑦ 1단계 검출

D4에서 만든 model.pt로 물체를 섞어 놓은 장면에서 목표 물체 하나를 찾는다. 결과는 target.json이고, 여기에 그 물체의 (u, v, Z, 각도)가 들어간다. 로봇은 움직이지 않고 카메라와 노트북으로 한다. 카메라는 로봇 손목에 달려 있고, 로봇은 강사가 세워 둔 홈 포즈(카메라가 작업대를 수직으로 내려다보는 자세)에 그대로 있다.

Project ⑦은 물체 하나를 찾아 옮기는 4단계(1 검출, 2 좌표, 3 모션, 4 그리퍼)다. 오늘은 1단계 검출을 한다. D9 시연에서는 오늘 고친 2_pick_target.py가 target.json을 만든다.

용어: (u, v)는 사진에서 물체 중심의 위치(px), Z는 카메라에서 물체 윗면까지의 거리(mm)다. 빈 픽셀은 depth를 재지 못한 픽셀(값이 NaN 또는 0)이다. IoU는 두 마스크가 겹친 정도(0~1), SCORE_MIN은 이 점수보다 낮은 검출을 버리는 기준이다. 정검출, 오분류, 미검출, 오검출은 D4에서 센 것과 같다.

2부 · 비전알고리즘 기반 로봇 어플리케이션 · 12/17(목)

## 실습 진행 방식

- `t01`~`t17`: 15~25줄짜리 짧은 파일이다. 빈칸(`____`)은 파일마다 한 곳, 개념은 하나다. **실행하기 전에** 표의 「실행 전에 말해 볼 것」을 조원에게 말로 예상한다. 그다음 빈칸을 채우고 실행해 예상과 비교하고, 「실행 뒤 볼 것」 질문에 출력을 보고 답한다. 정답 코드와 출력은 강사가 슬라이드로 보여 준다. 카메라가 없어도 된다.
- **난이도**: 표의 「난이도」 칸은 1~5다. 파일 번호와 난이도는 관계없다. 2는 식 하나, 3은 함수 호출 하나, 4는 조건이나 반복이 든 줄, 5는 `2_pick_target.py`에 옮겨 연결하는 것이다.
- `1_`~`3_`: 카메라(또는 연습 장면)로 실행하는 파일이다. `2_pick_target.py`의 빈칸 2곳은 앞의 t파일에서 채운 줄과 같다.
- **장면 과제**: 실습마다 하나씩 있는 필수 과제다. 우리 조 카메라와 작업대로 재야 답이 나온다. 조마다 답이 다르다.
- **강사 확인**: 실습이 끝날 때 강사가 조마다 질문 1개를 한다. 답할 사람은 강사가 고르므로, 조원 누구나 우리 조 파일과 코드로 답할 수 있어야 한다.
- 예상과 장면 과제는 카메라와 노트북에서 나오는 값으로만 한다.
- 카메라는 조에 1대다. 차례를 기다리는 조원은 t파일을 먼저 하고, `python 0_make_sample.py 번호`로 연습 장면을 만들어 같은 실습을 연습한다. 연습 장면과 연습 결과는 `captures/sample/` 폴더에만 생기고(`python 2_pick_target.py sample`, `python 3_check_with_depth.py sample`), 실제로 찍은 captures와 `target.json`, `runs.csv` 같은 결과 파일은 건드리지 않는다.
- AI를 써도 된다. 예상은 AI에게 묻기 전에 조원에게 말하고, 장면 과제의 값은 직접 잰다.
- **제출은 파일이다.** 예상과 답은 손으로 적지 않고 말로 한다. 실습이 끝나면 `python submit.py`를 실행한다. 파일이 없거나 값이 범위 밖이면 「없음」이나 「범위 밖」으로 나오고, 마지막 줄이 「모두 통과」면 끝이다.
- 시간은 필수 단계 기준이다. 남는 시간에는 각 실습 끝의 「도전」을 한다.

## 목차

- [0. 준비](#0-준비)
- [실습 1. 역할 정하고 조 모델 고른 뒤 장면 찍기 (10:00–10:30)](#실습-1-역할-정하고-조-모델-고른-뒤-장면-찍기-10001030)
- [실습 2. 빈칸 1 채우고 물체 표 만들기 (11:00–11:45)](#실습-2-빈칸-1-채우고-물체-표-만들기-11001145)
- [실습 3. 빈칸 2 채우고 target.json 만들기 (13:15–14:25)](#실습-3-빈칸-2-채우고-targetjson-만들기-13151425)
- [실습 4. 배치를 바꿔 10회 시험 (14:40–15:45)](#실습-4-배치를-바꿔-10회-시험-14401545)
- [실습 5. 실패 원인 확인하고 조 설정 정하기 (16:00–17:20)](#실습-5-실패-원인-확인하고-조-설정-정하기-16001720)
- [활동 A1. 조별 실패 사례 발표 (17:20–17:40)](#활동-a1-조별-실패-사례-발표-17201740)
- [생각해보기](#생각해보기)
- [잘 안 될 때](#잘-안-될-때)
- [마무리](#마무리)

## 0. 준비

10:00 실습 1을 시작하기 전에 끝낸다.

### 폴더 배치

1. 저장소 폴더(D1에서 `git clone`으로 받은 폴더)에서 `git stash` → `git pull` → `git stash pop` 순서로 강사가 고친 내용을 받는다. 앞 날 빈칸을 채운 파일이 있을 때 `git pull`만 하면 「Your local changes … would be overwritten」을 띄우고 멈추기 때문이다. 고친 파일이 없는 날에는 `git stash`가 「No local changes to save」, `git stash pop`이 「No stash entries found」라고 나오는데 오류가 아니다. 무시하고 다음 줄로 간다. 자세한 방법은 저장소 맨 위 README.md에 있다. code/D5는 code/D3 옆에 이미 있다. D5 스크립트는 D3의 각도 계산(find_objects.py)과 연습 장면(0_make_sample.py)을 쓴다.

```text
code/
  D3/   find_objects.py, 0_make_sample.py …
  D4/   model.pt …
  D5/   t01_error_sum.py ~ t17_score_min.py (짧은 연습 파일, 빈칸 1곳씩)
        1_capture_scene.py, 0_make_sample.py, detector.py, 2_pick_target.py, 3_check_with_depth.py
```

> 참고: D4 model.pt가 없으면 강사가 나눠 주는 예비 model.pt를 쓴다. 받은 파일은 code/D5 폴더에 `model.pt`라는 이름으로 둔다. 코드는 code/D5에서 실행할 때 그 폴더의 model.pt를 읽는다(detector.py의 `MODEL_PATH`).

> 준비: 오늘 쓰는 패키지(MechEyeAPI, opencv-python, numpy, torch, torchvision)는 D1과 D4에서 깔았다. 새 노트북이면 아래 두 줄로 깐다. D1에서 Python 3.11을 새로 깔았으면 `python`을 `py -3.11`로 바꿔 친다. `cu128` 자리는 D4 README 실습 1의 3번을 따른다. GPU가 없으면 2_pick_target.py와 3_check_with_depth.py가 CPU로 돌아가 느릴 수 있다. 오래 걸리면 강사에게 알린다.

```bash
python -m pip install MechEyeAPI opencv-python numpy
python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cu128
```

> 참고: 저장소에는 예비 model.pt가 없다. model.pt가 code/D5에 없으면 2_pick_target.py와 3_check_with_depth.py가 멈추므로, 실습 2~5는 model.pt를 둔 뒤에 한다. D4를 못 했으면 강사에게 model.pt를 받는다.

> 참고: 이 README의 `text` 코드 블록 명령(`cp`, `rm`)은 git bash와 PowerShell에서 모두 된다. cmd(명령 프롬프트)에서는 `cp`를 `copy`로, `rm`을 `del`로 바꿔 친다.

### 오늘 확인받을 것

오늘 18시 전에 아래 파일을 조별로 확인받는다. `python submit.py`가 `모두 통과`를 출력하면 끝이다.

| 제출물 (파일) | 해당 실습 |
|---|---|
| `captures/floor_depth.tiff`, `captures/scene_color.png`, `captures/scene_depth.tiff`, `model.pt` | 실습 1 |
| `objects.csv` (물체 표), `depth_check.csv` (depth 방식과 비교) | 실습 2 |
| `target.json`, `captures/target.png`, `target_before.json`, `target_rot90.json` (물체를 섞어 놓은 장면의 목표 물체 하나) | 실습 3 |
| `runs.csv` (배치를 바꿔 10회 시험한 결과) | 실습 4 |
| `runs.csv`의 SCORE_MIN 4개 줄, 조 설정(`model.pt`, `2_pick_target.py`의 TARGET, `detector.py`의 SCORE_MIN) | 실습 5 |

## 실습 1. 역할 정하고 조 모델 고른 뒤 장면 찍기 (10:00–10:30)

목표: 조 안 담당을 정하고, 조가 함께 쓸 model.pt 하나를 고르고, 물체를 섞어 놓은 장면을 찍는다.

시간: 필수 25분 / 전체 30분

| 순서 | 파일 | 난이도 | 빈칸 | 실행 전에 말해 볼 것 | 실행 뒤 볼 것 | 분 |
|---|---|---|---|---|---|---|
| 1 | `t01_error_sum.py` | 2 | 모델의 오류 합 (미검출 + 오분류 + 오검출) | 오류 합이 가장 작은 모델은? (합이 같은 모델이 몇 개인지 먼저 센다) | 합이 같은 모델이 여럿인데 왜 이 이름이 나왔나 | 2 |
| 2 | `t02_tie_break.py` | 2 | 오류 합이 같을 때 쓸 둘째 기준 (IoU가 클수록 작게) | 고르는 model.pt의 주인은? | t01 결과와 이름이 다른가, 다르면 왜 다른가 | 2 |
| 3 | `t03_floor_once.py` | 2 | FLOOR 파일이 없을 때만 True | 첫 실행과 두 번째 실행에서 나오는 말은? | 두 번째 실행은 어느 줄 때문에 바닥을 다시 안 찍었나 | 2 |
| 4 | 정하기 | — | 순서 1~3: 담당 정하기, 조 model.pt 고르기 (`model.pt` 파일) | — | — | 6 |
| 5 | `1_capture_scene.py` | — | t03과 같은 `if` 줄 (빈칸 없음), 촬영 후 captures 나누기 | — | — | 5 |
| 6 | 장면 과제 | — | 아래 「장면 과제: 우리 장면의 빈 픽셀」 | — | — | 5 |
| 7 | 강사 확인 | — | 질문 1개에 답하기 | — | — | 3 |

카메라 차례를 기다리는 조원은 표의 1~3행을 먼저 하고, 연습 장면(`python 0_make_sample.py` 다음 `python 2_pick_target.py sample`, `python 3_check_with_depth.py sample`)으로 6행(장면 과제)의 명령을 해 본다. 2_pick_target.py와 3_check_with_depth.py는 code/D5에 `model.pt`가 있어야 실행된다(0. 준비의 참고).

t03은 captures/t03_floor.tiff를 남긴다. 장면 파일과 이름이 달라 섞이지 않는다. t03을 처음 상태로 다시 돌리려면 이 파일을 지운다. t10은 captures/t10_target.json을 만들었다가 지운다.

예제 코드: `1_capture_scene.py`, `0_make_sample.py`

### 주요 함수와 역할

- `capture()` (1_capture_scene.py): 카메라로 컬러와 depth를 한 번 찍어 돌려준다. 실패하면 오류를 보이고 None을 돌려준다.
- `main()` (1_capture_scene.py): captures/floor_depth.tiff가 없으면 빈 작업대를 먼저 찍고, 물체를 섞어 놓은 장면을 찍어 scene_color.png, scene_depth.tiff로 저장한다. 실행할 때마다 장면 파일을 덮어쓴다.
- `make_scene()` (0_make_sample.py): 카메라 없이 연습용 바닥 depth, 장면 컬러, 장면 depth를 만든다. 번호(시드)를 바꾸면 배치가 달라진다.
- `main()` (0_make_sample.py): 연습 장면을 captures/sample 폴더에 저장한다. 번호를 안 주면 0번이다. 실제 captures는 건드리지 않는다.

### 순서

1. 담당을 정한다. 오늘은 전원이 1단계를 하고, 검출 담당이 조 설정(실습 5)을 정리한다. 담당 업무는 아래 「담당 업무」 표를 본다. 이름은 조원끼리 말로 정한다.

2. D4 결과 보고를 나란히 놓고 조 model.pt 하나를 고른다. 검증용 사진에서 미검출, 오분류, 오검출이 가장 적은 것을 고르고, 같으면 마스크 평균 IoU(D4에서 쓴 마스크 겹침 정도, 0~1)가 높은 것을 고른다.

3. 고른 model.pt를 각자 code/D5 폴더에 `model.pt`라는 이름으로 둔다. 내 것이면 아래 명령으로 복사하고, 조원의 것이면 그 조원에게 파일을 받아 같은 이름으로 둔다.

```text
cd code/D5
copy ..\D4\model.pt .
```

4. 조에서 카메라를 연결한 노트북 한 대로 찍는다. 로봇은 D3 사진을 찍을 때와 같은 홈 포즈(강사가 세워 둔 자세) 그대로 둔다. 카메라가 로봇 손목에 달려 있어서 로봇이 움직이면 사진 기준이 바뀐다. D3 학습 사진과 다른 자세에서 찍으면 점수가 떨어진다(다른 수업 실측: 점수 0.99 → 0.62). 처음 실행하면 빈 작업대를 먼저 찍고, 물체를 놓으라는 안내가 나오면 섞어 놓는다.

```bash
python 1_capture_scene.py
```

5. captures 폴더를 조원에게 나눈다. 카메라 차례를 기다리는 사람은 연습 장면을 만든다.

```bash
python 0_make_sample.py
```

> 참고: 조가 4명보다 적으면 모션과 그리퍼, 통합을 한 사람이 맡는다.

> 참고: 연습 장면은 `captures/sample/`에만 만들어져서 실제 `captures/`와 섞이지 않는다. 실제 장면을 찍을 때 연습 때문에 지울 것은 없다. 카메라나 작업대가 움직였을 때, 로봇이 움직였을 때는 captures/floor_depth.tiff를 지우고 다시 찍는다.

> 카메라 연결은 D1 README 0-4의 방법과 같다. captures 폴더는 조에서 정한 방법(USB 메모리, 공유 폴더 등)으로 조원에게 나눈다. floor_depth.tiff를 포함해 폴더 전체를 각자 code/D5 폴더 안에 둔다.

### 실행 결과

4번 실행 뒤 만들어지는 파일: captures/floor_depth.tiff(빈 작업대), captures/scene_color.png, captures/scene_depth.tiff

### 담당 업무

| 담당 | 2부 담당 업무 |
|---|---|
| 검출 | 1단계 코드, SCORE_MIN(이 점수보다 낮은 검출을 버리는 기준), 모델 교체 |
| 좌표 | 2단계 코드, 오차 측정 |
| 모션 | 3단계 경유점과 속도 |
| 그리퍼, 통합 | 4단계 그리퍼 제어, 단계 연결 |

고른 model.pt는 code/D5 폴더의 `model.pt` 파일이다. 누구의 것이고 왜 골랐는지는 강사 확인에서 말로 답한다.

### 장면 과제: 우리 장면의 빈 픽셀

1. 물체를 섞어 놓은 우리 장면을 찍은 뒤, code/D5 폴더에서 아래 명령을 실행한다. depth가 없는(NaN 또는 0) 픽셀의 비율(%)이 나오고, 빈 픽셀 위치를 흰색으로 그린 captures/missing.png가 저장된다.

```bash
python -c "import cv2, numpy as np; d = cv2.imread('captures/scene_depth.tiff', cv2.IMREAD_UNCHANGED); m = ~(np.isfinite(d) & (d > 0)); print(round(100 * m.mean(), 2), '%'); cv2.imwrite('captures/missing.png', m.astype(np.uint8) * 255)"
```

2. captures/scene_color.png와 captures/missing.png를 나란히 열어, 빈 픽셀이 몰린 곳이 어떤 물체 근처인지 본다. 물체 종류와 놓은 곳도 본다.

3. `python submit.py`를 실행하면 실습 1 줄에 빈 픽셀 비율이 나온다. 빈 픽셀이 몰린 곳과 물체 종류, 놓은 곳(물체 옆 그림자, 반짝이는 물체 위, 화면 가장자리 등)은 강사 확인에서 말로 답한다.

> 참고: 연습 장면 0번의 빈 픽셀 비율은 0.81%다. 우리 장면은 이 값과 다를 수 있다. 빈 픽셀이 많은 물체는 실습 2에서 Z가 nan이 되거나 제외될 수 있다.

### 도전 (5분)

- 물체 자리와 방향을 바꾸고 `1_capture_scene.py`를 다시 실행한다. 바닥은 다시 찍히지 않고 장면 파일만 새로 저장되는지 터미널 출력을 본다.

## 실습 2. 빈칸 1 채우고 물체 표 만들기 (11:00–11:45)

목표: 모델 마스크 안의 depth로 Z를 구하고, 물체마다 (u, v, Z, 각도)를 표로 출력한다.

시간: 필수 40분 / 전체 45분

| 순서 | 파일 | 난이도 | 빈칸 | 실행 전에 말해 볼 것 | 실행 뒤 볼 것 | 분 |
|---|---|---|---|---|---|---|
| 1 | `t04_inside.py` | 2 | 마스크 안이면서 depth가 있는 칸 | 마지막 줄의 칸 수는? (마스크 12칸 중) | 마스크 밖의 빈 픽셀 1칸은 마지막 줄 칸 수에 영향을 줬나 | 3 |
| 2 | `t05_angle_diff.py` | 2 | 각도 차이를 −90~90으로 맞추기 | 둘째 줄의 맞춘 값은? | 「아니오」가 나온 줄은 모두 어느 줄이고 왜 같은 방향이 아닌가 | 3 |
| 3 | `t06_iou.py` | 3 | 두 마스크가 모두 True인 칸 수 | a와 b, a와 c 중 같은 물체로 보는 것은? | 10 px 민 b는 1 px 민 c보다 IoU가 얼마나 낮은가 | 3 |
| 4 | `t07_median_nan.py` | 3 | 빈 픽셀을 뺀 중앙값 | 빈 픽셀을 안 뺀 중앙값과 뺀 중앙값은? | nan을 0으로 바꿔 낸 평균은 왜 실제 Z(약 554)와 크게 다른가 | 4 |
| 5 | `t08_center_angle.py` | 3 | 가장 작은 회전 사각형 | 120°일 때 u, v는 30°와 같은가? 각도 차이는? | 90° 돌렸을 때 u, v와 각도 중 무엇이 바뀌었나 | 3 |
| 6 | `t09_largest_piece.py` | 3 | 면적이 가장 큰 조각 | 조각 수는? 고른 조각의 중심 u는 큰 조각 쪽인가? | 작은 조각의 x 범위는 10~14다. 고른 중심 u와 비교해 어느 조각을 골랐나 | 3 |
| 7 | `2_pick_target.py` | 5 | 빈칸 1 (t04와 같은 줄), 실행 | — | 물체 표에서 Z가 nan이거나 빠진 물체가 있나 | 5 |
| 8 | 확인 | — | 물체 표가 `objects.csv`로 저장됐는지 확인 | — | — | 3 |
| 9 | `3_check_with_depth.py` | — | 빈칸 없음 (t05, t06의 식을 쓴다), 실행해 비교 표 (`depth_check.csv`) | — | Δ각도가 ±90인 물체의 클래스는 무엇인가 | 5 |
| 10 | 장면 과제 | — | 아래 「장면 과제: Z와 위치로 본 우리 물체」 | — | — | 5 |
| 11 | 강사 확인 | — | 질문 1개에 답하기 | — | — | 3 |

카메라가 필요 없는 실습이다. 장면은 실습 1에서 찍은 것(또는 연습 장면)을 쓴다. 연습 장면은 명령 끝에 `sample`을 붙여 실행한다(`python 2_pick_target.py sample`, `python 3_check_with_depth.py sample`). 결과(`objects.csv`, `target.json`, `depth_check.csv`, `target.png`)도 captures/sample 폴더 안에 생긴다.

예제 코드: `2_pick_target.py`, `3_check_with_depth.py` (공용 파일: `detector.py`)

### 주요 함수와 역할

- `measure()` (2_pick_target.py, 빈칸 1): 모델 마스크 하나에서 (u, v, Z, 각도, 면적)을 구한다. u, v는 마스크를 감싼 가장 작은 회전 사각형의 중심이고, Z는 마스크 안에서 depth 값이 있는 픽셀의 중앙값이다. 마스크 안에 depth 값이 하나도 없으면 None을 돌려준다.
- `main()` (2_pick_target.py): 장면을 읽고 모델로 물체를 찾아 물체 표를 출력한다. `choose()`의 빈칸 2는 실습 3에서 채운다.
- `region()` (3_check_with_depth.py): 윤곽선 안쪽을 채운 마스크를 만든다.
- `iou()` (3_check_with_depth.py): 두 마스크가 겹친 정도를 0~1로 낸다.
- `main()` (3_check_with_depth.py): 모델 물체와 D2 depth 방식(find_objects)으로 찾은 덩어리를 IoU가 0.5를 넘으면 같은 물체로 짝지어 u, v, Z, 각도의 차이를 출력한다.

### 순서

1. 2_pick_target.py의 `measure()`에서 빈칸 1을 채운다. 조각 안에 있고 depth 값이 있는 픽셀만 True여야 한다.

```python
region = np.zeros(mask.shape, np.uint8)
cv2.drawContours(region, [contour], -1, 1, cv2.FILLED)
valid = np.isfinite(depth) & (depth > 0)  # 빈 픽셀(NaN, 0)은 False
# TODO(빈칸 1): 조각 안이면서 depth 값이 있는 픽셀만 True인 식을 쓴다. region과 valid를 둘 다 쓴다.
inside = ____
```

> 참고: 빈 픽셀이 하나라도 섞이면 중앙값이 nan이 된다. 연습 장면의 상자 하나는 마스크 안에 빈 픽셀이 수십 개 섞여 있다(개수는 model.pt마다 조금 다르다). 전체 중앙값은 nan, 빈 픽셀을 뺀 중앙값은 553.7 mm다.

2. 실행한다. 물체 표가 나온 뒤 NameError가 나면 빈칸 2 때문이다. 실습 3에서 채운다.

```bash
python 2_pick_target.py
```

3. 우리 장면의 물체 표를 본다. 같은 표가 `objects.csv`로 저장된다. 클래스 번호와 이름은 표 위 줄에 나온다.

4. D2 depth 방식(find_objects)으로 구한 값과 비교한다. 차이 = 모델 값 − depth 값. 같은 표가 `depth_check.csv`로 저장된다.

```bash
python 3_check_with_depth.py
```

> 참고: 물체 둘이 서로 닿아 있으면 모델은 둘로 나눠 찾지만(실측 점수 0.99와 0.99) depth 덩어리는 하나로 나온다. 그러면 첫 줄이 `모델 물체 N개, depth 덩어리 N-1개`처럼 덩어리가 하나 적고, 표에서 한쪽은 `매칭 없음: depth로는 물체가 아닌 곳 (오검출이거나 H_MIN보다 낮은 물체)`로 나오며 다른 쪽 IoU는 낮아진다(실측 0.64, 떨어뜨려 놓았을 때 0.92~0.94). 물체 크기가 비슷하면 둘 다 `매칭 없음`이 되기도 한다. 이 「매칭 없음」은 오검출이 아니라 붙은 물체 때문이다. 물체를 10 cm 넘게 떨어뜨려 놓고 다시 찍어 본다.
>
> 참고: Δu, Δv가 몇 px, ΔZ가 몇 mm 안이면 마스크에서 값을 맞게 구한 것이다. 원통처럼 둥근 물체는 Δ각도가 0이든 ±90이든 오류가 아니다(OpenCV 버전에 따라 −90 대신 0이 나오기도 한다. 생각해보기 2).

### 실행 결과

연습 장면으로 실행한 물체 표 예시 (점수 높은 순):

```text
찾은 물체: 6개  (SCORE_MIN=0.5, 클래스 {1: '상자', 2: '원통', 3: '판'})
 #  클래스  점수       u       v   Z(mm)  각도(°)  면적(px)
 0      1  1.00   427.7   326.8   553.7    -27.9     25873
 1      1  0.99   588.2   637.0   566.3     35.4     26158
 2      2  0.98   298.5   713.0   541.2      0.0     17282
 3      2  0.98  1063.0   628.5   570.1      0.0     17167
 4      3  0.98   703.9   186.4   579.8     11.1     20266
 5      3  0.90  1065.2   252.9   595.7     -6.3     20634
```

연습 장면으로 실행한 `3_check_with_depth.py` 출력 예시:

```text
모델 물체 6개, depth 덩어리 6개  (H_MIN=5.0 mm, MIN_AREA=500 px)
 #  클래스   IoU     Δu     Δv  ΔZ(mm)  Δ각도(°)
 0      1  0.97   -0.8    0.3     0.0      -0.9
 1      1  0.97    0.2   -0.5     0.1       0.6
 2      2  0.97    1.5   -3.0    -0.0     -90.0
 3      2  0.97    0.0   -1.5    -0.0     -90.0
 4      3  0.96    2.3    0.0    -0.0       0.5
 5      3  0.96    0.3   -0.4     0.1       0.3
```

### 장면 과제: Z와 위치로 본 우리 물체

1. `objects.csv`를 열어 Z가 가장 작은 물체와 가장 큰 물체를 고른다.

2. 두 물체의 u, v와 Z 차이를 구한다. Z 차이가 물체 높이 때문인지, 바닥이 기울어서(화면 위치가 달라서) 생겼는지 판단한다. D2 실습 1에서 잰 바닥 depth 다섯 곳의 차이와 비교한다.

3. `depth_check.csv`에서 절댓값이 가장 큰 칸 하나를 찾는다. `python submit.py`가 ΔZ가 가장 큰 물체를 보여 준다.

2번의 판단과 3번의 이유는 강사 확인에서 말로 답한다.

### 도전 (5분)

- 2_pick_target.py의 빈칸 1에서 valid를 뺀 식(조각 안 조건만)으로 바꿔 실행하고, 물체 표의 Z가 어떻게 되는지 본다. 끝나면 원래 식으로 되돌린다.

## 실습 3. 빈칸 2 채우고 target.json 만들기 (13:15–14:25)

목표: 클래스가 TARGET인 물체 중 점수가 가장 높은 것을 골라 target.json에 저장한다.

시간: 필수 48분 / 전체 55분. 13:15–14:25 중 15분은 쉬는 시간이다.

| 순서 | 파일 | 난이도 | 빈칸 | 실행 전에 말해 볼 것 | 실행 뒤 볼 것 | 분 |
|---|---|---|---|---|---|---|
| 1 | `t10_remove_old.py` | 3 | 지난 파일 지우기 (파일이 없어도 오류 없이) | 두 번째 실행에서 오류가 나는가? | 두 번째 줄도 오류 없이 False인 것은 어느 인자 덕분인가 | 3 |
| 2 | `t11_json_korean.py` | 3 | 한글 그대로 | `"name"` 뒤에 보이는 글자는? | 한글을 그대로 두는 인자를 지우고 실행하면 name이 어떻게 보이나 | 2 |
| 3 | `t12_json_indent.py` | 3 | 들여쓰기 2칸 | JSON 글자가 몇 줄로 나오는가? | 들여쓰기 인자를 지우고 실행하면 JSON 글자가 몇 줄로 바뀌나 | 2 |
| 4 | `t13_choose_target.py` | 4 | 클래스가 TARGET인 물체만 남기는 조건 (`if` 뒤) | 후보 수는? | 점수 0.98인 물체는 왜 후보에 없나 | 3 |
| 5 | `t14_best_score.py` | 4 | 점수가 가장 높은 후보를 고르는 key | 후보 둘일 때 고르는 u는? | 「후보 없음」에서 None이 나온 것은 어느 줄 때문인가 | 3 |
| 6 | `2_pick_target.py` | 5 | 빈칸 2 (t13과 같은 줄), TARGET 고치기 | — | — | 6 |
| 7 | 예상 | — | 순서 3의 예상을 찍기 전에 조원에게 말로 하기 | — | — | 4 |
| 8 | 실행 | — | 찍고 실행, target.png 보기 (순서 3~4) | — | 주황 사각형이 예상한 자리에 있나 | 6 |
| 9 | 장면 과제 | — | 순서 5: 목표 물체를 약 90° 돌리기 | — | — | 12 |
| 10 | 확인 | — | 순서 6: 목표 물체를 치우고 실행 | — | — | 4 |
| 11 | 강사 확인 | — | 질문 1개에 답하기 | — | — | 3 |

아래 「순서」의 번호와 위 표의 순서 번호는 다르다. 위 표에서 「순서 N」은 아래 「순서」의 N번이다.

예제 코드: `2_pick_target.py`

### 주요 함수와 역할

- `choose()` (빈칸 2): 클래스가 TARGET인 물체 중 점수가 가장 높은 것을 고른다. 없으면 None을 돌려준다.
- `draw()`: captures/target.png를 그린다. 물체마다 외곽선과 사각형, 중심을 그리고 목표 물체는 주황으로 표시한다. 글자는 `#번호 클래스 각도`다. 같은 자리에 글자가 겹치면 `label_y()`가 글자를 위·아래로 옮기므로, 글자가 중심에서 떨어져 찍힐 수 있다. 물체는 글자 위치가 아니라 `#번호`로 짝짓는다.
- `main()`: 목표 물체를 못 찾으면 target.json을 만들지 않고 지난 target.json도 지운다. 찾으면 클래스, 이름, 점수, u, v, z_mm, angle_deg를 target.json에 저장한다.

### 순서

1. 2_pick_target.py의 `choose()`에서 빈칸 2를 채운다.

```python
# TODO(빈칸 2): 클래스 번호 o["label"]가 TARGET과 같은 물체만 남기는 조건을 쓴다.
candidates = [o for o in objects if ____]
```

2. 2_pick_target.py 맨 위 TARGET을 조의 목표 물체 클래스 번호로 고친다. 번호는 물체 표 위 줄의 클래스 목록에서 본다.

```python
TARGET = 1  # 목표 물체의 클래스 번호. 실행하면 model.pt의 클래스 번호와 이름이 화면에 나온다
```

> 목표 물체와 클래스 번호는 강사가 칠판에 쓴다. TARGET은 2_pick_target.py 맨 위 줄에 있고, `python submit.py`가 조 설정으로 읽는다.

3. 물체를 섞어 놓는다. 실행하기 전에 작업대를 보고 목표 물체가 화면 어디쯤인지(왼쪽·가운데·오른쪽, 위·아래), 긴 변이 어느 쪽으로 기울었는지 조원에게 말로 예상한다. 찍은 뒤 실행한다. captures/target.png에서 주황 사각형이 목표 물체 위에 있는지, 예상과 같은지 본다.

```bash
python 1_capture_scene.py
python 2_pick_target.py
```

4. target.json을 열어 값을 본다. 그 파일을 `target_before.json`으로 복사해 둔다.

```text
cp target.json target_before.json
```

5. 장면 과제: 목표 물체를 제자리에서 손으로 약 90° 돌리고 다시 찍어 실행한다. 실행한 뒤 target.json을 `target_rot90.json`으로 복사한다. `python submit.py`가 u, v와 angle_deg가 각각 얼마나 바뀌었는지 보여 준다. 긴 변 방향이 바뀌었으니 angle_deg도 크게 바뀌어야 한다. 단 목표 물체가 원통(TARGET = 2)이면 각도가 거의 안 바뀌는 것이 정상이다(아래 도전). 거의 그대로면 target.png의 주황 사각형을 본다.

```text
cp target.json target_rot90.json
```

6. 목표 물체를 모두 치우고 다시 찍어 실행한다. 아래 줄이 나오고 target.json이 없어야 한다. 폴더에 파일이 없는 것을 강사 확인에서 보여 준다.

> 참고: u, v는 이미지 속 중심(px), z_mm는 카메라에서 물체 윗면까지 광축 방향 거리(mm), angle_deg는 긴 변 방향(°)이다. Z는 D2의 높이(바닥 − 장면)와 다르다.

### 실행 결과

연습 장면으로 실행한 마지막 두 줄:

```text
목표 물체: #0 상자  u 427.7  v 326.8  Z 553.7 mm  각도 -27.9°
저장: captures/sample/target.json
```

target.json 예시:

```json
{
  "class": 1,
  "name": "상자",
  "score": 1.0,
  "u": 427.7,
  "v": 326.8,
  "z_mm": 553.7,
  "angle_deg": -27.9,
  "color": "captures/sample/scene_color.png",
  "depth": "captures/sample/scene_depth.tiff"
}
```

> 참고: 연습 장면마다 상자가 두 개이고 점수가 둘 다 1.00 근처라서, 어느 상자가 목표 물체로 뽑힐지는 model.pt마다 다르다. 내 화면의 u, v, Z가 위 예시와 달라도 오류가 아니다. D6 연습의 숫자를 맞춰 보려면 위 target.json 예시를 `captures/sample/target.json`으로 저장해서 쓴다.

6번에서 목표 물체를 치웠을 때 나오는 줄:

```text
목표 물체(클래스 1 상자)가 없습니다. target.json을 만들지 않았습니다.
```

### 장면 과제: 목표 물체 90° 돌리기

순서 5를 한다. `python submit.py`의 실습 3 줄에서 u, v가 바뀐 양과 angle_deg가 바뀐 양을 본다. 거의 그대로면 target.png의 주황 사각형 모양을 보고 강사 확인에서 말로 답한다.

### 도전 (7분)

- TARGET을 2(원통)로 바꾸고 원통을 90° 돌려 실행한다. angle_deg가 거의 안 바뀌는지, 3번 줄과 비교해 본다. 끝나면 TARGET을 되돌린다.

## 실습 4. 배치를 바꿔 10회 시험 (14:40–15:45)

목표: 물체 자리와 각도를 바꿔 가며 10번 실행하고, 1단계 성공 횟수와 실패 유형을 센다. 실행 결과는 runs.csv에 한 줄씩 쌓인다.

시간: 필수 47분 / 전체 50분. 14:40–15:45 중 15분은 쉬는 시간이다.

| 순서 | 파일 | 난이도 | 빈칸 | 실행 전에 말해 볼 것 | 실행 뒤 볼 것 | 분 |
|---|---|---|---|---|---|---|
| 1 | `t15_z_outlier.py` | 4 | 중앙값에서 LIMIT보다 먼 회의 번호 | 이상값인 회 번호는? | 569~570 mm인 회는 왜 이상값이 아닌가 | 3 |
| 2 | `t16_target_index.py` | 4 | 목표 물체의 위치 번호 | 출력되는 #번호는? | 점수 0.98인 #0 물체는 왜 목표가 아닌가 | 3 |
| 3 | 10회 시험 | — | 물체 자리·각도 바꾸고 찍고 실행, 회마다 target.png 보기 (회당 약 3분) | — | — | 30 |
| 4 | 세기 | — | 성공 횟수, 실패 유형별 횟수 (말로) | — | — | 3 |
| 5 | 장면 과제 | — | 아래 「장면 과제: Z가 가장 다른 회」 | — | — | 5 |
| 6 | 강사 확인 | — | 질문 1개에 답하기 | — | — | 3 |

카메라를 기다리는 조원은 표의 1, 2행을 먼저 하고, `python 0_make_sample.py 1`처럼 번호(0~4)를 바꾼 연습 장면을 만든 뒤 `python 2_pick_target.py sample`로 3행(10회 시험)을 연습한다.

예제 코드: `1_capture_scene.py`, `2_pick_target.py` (연습: `0_make_sample.py`)

### 주요 함수와 역할

- `main()` (1_capture_scene.py): 장면을 새로 찍어 scene_color.png, scene_depth.tiff를 덮어쓴다.
- `main()` (2_pick_target.py): 장면에서 목표 물체를 찾아 captures/target.png와 target.json을 만든다. `sample`을 붙이면 연습 장면을 읽고 결과를 captures/sample 폴더에 쓴다.
- `main()` (0_make_sample.py): 번호를 주면(`python 0_make_sample.py 1`) 그 번호의 연습 장면을 만든다.

### 순서

1. 시작하기 전에 runs.csv를 지운다. 실습 3에서 실행한 줄이 10회에 섞이지 않게 하기 위해서다.

```text
rm runs.csv
```

2. 물체 자리와 각도를 바꾸고, 찍고, 실행한다. 회마다 captures/target.png를 본다. 실행할 때마다 runs.csv에 한 줄(찾은 물체 수, 목표 물체를 찾았는지, class, score, u, v, Z, 각도)이 덧붙는다. `python submit.py`는 앞 10줄을 10회로 읽는다.

```bash
python 1_capture_scene.py
python 2_pick_target.py
```

3. 성공 횟수와 실패 유형별 횟수를 센다. 성공은 주황 사각형이 목표 물체 위에 있고 Z와 각도가 정상 범위인 경우다. 센 결과는 강사 확인과 활동 A1에서 말로 답한다.

> 1단계 통과 기준(10회 중 몇 회 이상)은 강사가 칠판에 쓴다. 성공 횟수와 비교해 강사 확인에서 말한다.

> 참고: 카메라 차례를 기다리는 동안 python 0_make_sample.py 1처럼 번호를 바꿔 연습 장면을 만들고 `python 2_pick_target.py sample`로 같은 시험을 연습할 수 있다. 연습 장면의 줄은 captures/sample/runs.csv에 쌓이므로 실제 runs.csv와 섞이지 않는다.

### 실행 결과

연습 장면 0~4번 결과:

```text
목표 물체: #0 상자  u 427.7  v 326.8  Z 553.7 mm  각도 -27.9°
목표 물체: #0 상자  u 215.1  v 659.7  Z 551.9 mm  각도 -10.3°
목표 물체: #0 상자  u 647.8  v 690.6  Z 569.7 mm  각도 -17.6°
목표 물체: #0 상자  u 909.0  v 191.1  Z 570.2 mm  각도 77.9°
목표 물체: #0 상자  u 422.5  v 230.1  Z 551.4 mm  각도 -78.4°
```

### 실패 유형

| 실패 유형 | target.png에서 보이는 것 |
|---|---|
| 미검출 | 목표 물체에 외곽선이 없다 |
| 오분류 | 다른 물체에 주황 사각형 |
| 오검출 | 빈 곳에 주황 사각형 |
| Z 이상값 | Z가 다른 회와 크게 다르다 |
| 각도 오차 | 주황 사각형이 물체와 어긋난다 |

### 장면 과제: Z가 가장 다른 회

runs.csv의 z_mm 열 10개로 중앙값을 구하고, 중앙값에서 가장 먼 회를 찾는다. t15처럼 30 mm 넘게 멀면 Z 이상값으로 본다(30 mm는 t15의 연습용 값). `python submit.py`의 실습 4 줄이 Z 중앙값, 가장 먼 회, 그 차이를 보여 준다. 30 mm를 넘는지와 그 회의 target.png에서 본 것(물체 자리, 마스크가 물체 밖까지 퍼졌는지, 빈 픽셀)은 강사 확인에서 말로 답한다.

### 도전 (3분)

- 같은 배치를 한 번 더 찍어 실행한다. u, v가 몇 px, Z가 몇 mm 흔들리는지 본다.

## 실습 5. 실패 원인 확인하고 조 설정 정하기 (16:00–17:20)

목표: 실패한 회의 원인을 찾고, 조가 D6부터 함께 쓸 설정을 정한다. 다시 학습하지 않는다.

시간: 필수 58분 / 전체 65분. 16:00–17:20 중 15분은 쉬는 시간이다.

| 순서 | 파일 | 난이도 | 빈칸 | 실행 전에 말해 볼 것 | 실행 뒤 볼 것 | 분 |
|---|---|---|---|---|---|---|
| 1 | `t17_score_min.py` | 4 | 점수가 SCORE_MIN 이상인 검출만 남기는 리스트 | SCORE_MIN 0.9에서 미검출 수는? | 오검출이 처음 사라지는 SCORE_MIN에서 새로 놓친 물체는 몇 개인가 | 4 |
| 2 | 원인 찾기 | — | 순서 1: 실패한 회의 원인 확인 | — | — | 10 |
| 3 | 장면 과제 | — | 아래 「장면 과제: SCORE_MIN을 올리면」 | — | — | 12 |
| 4 | 설정 바꿔 보기 | — | 순서 2: 다른 조원의 model.pt로 같은 장면 실행 | — | — | 8 |
| 5 | 조 설정 | — | 순서 3: 조 설정 정하기, 폴더 정리 | — | — | 5 |
| 6 | 다시 실행 | — | 순서 4: 조 설정으로 실패한 회 하나를 `1_`→`2_`→`3_` 실행 | — | — | 8 |
| 7 | 결과 보고 | — | 순서 5: 결과 보고 말로 준비 | — | — | 8 |
| 8 | 강사 확인 | — | 질문 1개에 답하기 | — | — | 3 |

아래 「순서」의 번호와 위 표의 순서 번호는 다르다. 위 표에서 「순서 N」은 아래 「순서」의 N번이다.

예제 코드: `detector.py`의 SCORE_MIN을 고치고 `2_pick_target.py`, `3_check_with_depth.py`를 다시 실행한다.

### 주요 함수와 역할

- `detect()` (detector.py): 사진 한 장에서 물체를 찾아 마스크, 클래스 번호, 점수를 점수 높은 순으로 돌려준다. 점수가 SCORE_MIN보다 낮은 검출은 버린다.
- `load_model()` (detector.py): model.pt를 읽어 모델과 클래스 이름을 돌려준다. 다른 조원의 model.pt로 바꿔도 같은 방식으로 읽는다.

### 순서

1. 실패한 회마다 captures/target.png와 3_check_with_depth.py 출력을 보고 원인을 찾는다. 원인은 강사 확인과 활동 A1에서 말로 답한다.

2. 필요하면 설정을 바꿔 같은 장면으로 다시 실행한다. 다른 조원의 model.pt로 바꾸거나 detector.py의 SCORE_MIN을 바꾼다. 오검출이 많으면 SCORE_MIN을 올리고, 미검출이 많으면 내린다. 이 실행도 runs.csv에 한 줄 덧붙는다. `python submit.py`는 같은 SCORE_MIN의 마지막 줄을 쓰므로, 같은 값으로 실행하면 장면 과제에서 센 물체 수가 이 값으로 바뀐다. 장면 과제의 물체 수는 따로 적어 둔다.

3. 조 설정을 정한다. model.pt는 code/D5 폴더의 `model.pt`, TARGET은 2_pick_target.py 맨 위, SCORE_MIN은 detector.py에 고쳐 둔다. `python submit.py`가 두 값을 읽어 보여 준다. 검출 담당이 이 값과 model.pt를 조 폴더에 정리하고 조원에게 알린다.

4. 조 설정으로 바꾼 뒤, 실패한 회 가운데 하나를 같은 배치로 다시 놓고 `1_capture_scene.py` → `2_pick_target.py` → `3_check_with_depth.py`를 실행한다. 이번에는 성공했는지, 같은 실패가 다시 났는지 본다.

5. 결과 보고를 말로 준비한다. 들어갈 내용은 아래 「결과 보고」 목록이다.

### 결과 보고

- 10회 중 성공 횟수, 실패 유형별 횟수
- 가장 잦은 실패와 원인 추정
- 바꿔 본 것과 결과 (model.pt, SCORE_MIN)
- 조 설정으로 다시 실행한 회와 결과
- 2단계 담당이 알아야 할 점 한 줄

결과 보고는 강사 확인과 활동 A1에서 말로 한다. 조 설정(model.pt, TARGET, SCORE_MIN)은 파일에 이미 있다.

### 장면 과제: SCORE_MIN을 올리면

실패한 회와 같은 장면(captures를 바꾸지 않는다)으로, detector.py의 SCORE_MIN을 0.3, 0.5, 0.7, 0.9 네 값으로 차례로 바꿔 가며 `python 2_pick_target.py`를 실행한다. 출력에서 「찾은 물체:」 줄에 적힌 물체 수를 본다(그 앞에 「제외: …」 줄이나 GPU 경고 줄이 나올 수 있다). 실행할 때마다 SCORE_MIN과 찾은 물체 수가 runs.csv에 한 줄씩 저장된다. `python submit.py`는 네 값이 모두 있는지 본다. 끝나면 SCORE_MIN을 조 설정값으로 되돌리고, 순서 4의 다시 실행은 그 뒤에 한다.

`python submit.py`의 실습 5 줄이 SCORE_MIN 네 값의 찾은 물체 수를 보여 준다. 찾은 물체 수가 처음 줄어드는 SCORE_MIN과, 점수가 가장 낮은 물체의 클래스와 점수(SCORE_MIN 0.5의 물체 표에서 본다)는 강사 확인에서 말로 답한다.

### 도전 (7분)

- 점수가 가장 낮은 검출이 실제 물체인지 target.png로 확인한다. SCORE_MIN을 그 점수 바로 아래와 바로 위로 두고 target.png를 비교해 정검출인지 오검출인지 조원에게 말한다.

## 활동 A1. 조별 실패 사례 발표 (17:20–17:40)

실습 4에서 실패한 회 하나를 골라 조별로 1분씩 발표한다. 실패 유형과 추정 원인, 2단계 담당이 알아야 할 점을 말한다. 모두 성공한 조는 점수가 가장 낮았던 회를 고른다.

## 생각해보기

1. 물체의 Z를 중심 한 점의 depth가 아니라 마스크 안 depth의 중앙값으로 구하는 이유는 무엇일까? 빈 픽셀이 섞이면 어떻게 될까?
2. 원통의 Δ각도가 0이나 ±90이어도 오류가 아닌 이유는 무엇일까?
3. `2_pick_target.py`는 목표 물체를 못 찾으면 지난번 target.json을 지운다. 지우지 않으면 D6에서 어떤 문제가 생길까?

## 잘 안 될 때

| 증상 | 확인할 것 |
|---|---|
| NameError: name '____' is not defined | t파일이나 2_pick_target.py 빈칸을 아직 채우지 않았다. 2_pick_target.py에서 표가 나온 뒤에 나면 빈칸 2다 |
| model.pt가 없습니다 | 고른 model.pt를 code/D5 폴더에 복사했는지. code/D5 폴더에서 실행했는지 |
| captures 폴더에 장면이 없습니다 | 1_capture_scene.py(카메라)를 먼저 실행한다. 카메라 없이 연습이면 `python 0_make_sample.py 0` 다음 `python 2_pick_target.py sample`처럼 `sample`을 붙인다 |
| ../D3/0_make_sample.py가 없습니다 | code/D5가 code/D3 옆에 있는지 |
| ModuleNotFoundError: No module named 'find_objects' | code/D3 폴더에 find_objects.py가 있는지, code/D5가 code/D3 옆에 있는지 |
| TARGET = N이 model.pt의 클래스에 없습니다 | 출력된 클래스 목록에서 목표 물체 번호를 골라 TARGET을 고친다 |
| 목표 물체(클래스 …)가 없습니다 | 목표 물체가 장면에 있는지 본다. 있으면 미검출이므로 실습 4에서 실패 유형을 미검출로 센다 |
| 제외: 클래스 … (마스크 안이 모두 빈 픽셀) | 그 물체 위 depth가 모두 빈 픽셀이다. 강사에게 알린다 |
| 3_check_with_depth.py에 매칭 없음이 많다 | captures/floor_depth.tiff가 지금 작업대를 찍은 것인지 본다. 아니면 지우고 다시 찍는다. 물체끼리 닿아 있어도 한쪽이 매칭 없음이 되고 다른 쪽 IoU가 낮아진다(depth 덩어리가 하나로 나오기 때문). 10 cm 넘게 떨어뜨려 다시 찍는다 |
| ModuleNotFoundError: No module named 'mecheye' (1_capture_scene.py) | MechEyeAPI를 깐 Python과 실행한 Python이 같은지 본다. 0. 준비의 설치 명령을 `python -m pip`로 다시 실행한다. D1에서 3.11을 새로 깔았으면 `py -3.11 -m pip install MechEyeAPI opencv-python numpy`, 실행도 `py -3.11 1_capture_scene.py`로 한다 |
| 카메라 목록이 비어 있다 | D1 README 0-4 카메라 연결 확인. Mech-Eye Viewer가 아직 연결 중이면 끊는다 |

## 마무리

오늘은 D4의 model.pt로 섞어 놓은 장면에서 목표 물체를 찾고, 마스크 안 depth로 (u, v, Z, 각도)를 구해 target.json에 저장했다. 배치를 바꿔 10번 시험하며 실패 유형을 확인하고 조 설정을 정했다. D6에서는 이 target.json의 u, v, Z를 로봇 베이스 좌표로 바꾼다.
