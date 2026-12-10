# D6 · 2단계 좌표변환

D5의 target.json에는 픽셀 (u, v)와 depth Z가 있다. 오늘은 이 값을 카메라 좌표로, 다시 로봇 베이스 좌표로 바꿔 base_target.json에 저장한다. 그 좌표로 로봇 끝단(로봇 손목 끝, 그리퍼가 붙는 점. TCP라고도 한다)을 물체 위로 띄우는 높이(CLEARANCE_MM)까지 보내고 오차를 잰다. 로봇은 내려가지 않는다.

D9 시연에서 2단계 좌표변환은 오늘 만든 `2_to_base.py`와 robot.json을 쓴다.

용어:

- 베이스: 로봇이 바닥에 고정된 몸통이다. 베이스 좌표는 베이스 위의 한 점을 원점으로 잰 X, Y, Z(mm)다.
- 카메라 좌표: 카메라 렌즈 중심을 원점으로 잰 X, Y, Z(mm)다. Z는 카메라가 바라보는 방향이다.
- 내부 파라미터: 카메라마다 정해진 값이다. fx, fy는 초점거리(px), cx, cy는 렌즈 중심이 비치는 픽셀이다.
- extrinsic(외부 파라미터): 카메라가 로봇 베이스에서 어디에(위치 t) 어떻게(방향 R) 놓였는지를 4×4 행렬로 쓴 것이다. 4×4 행렬의 왼쪽 위 3×3이 방향 R, 오른쪽 열의 위 3개가 위치 t(이동 성분, mm)다.
- `T_a_b`: b 좌표계의 점을 a 좌표계로 바꾸는 4×4 행렬이다. `@`는 행렬 곱이다. T_base_cam은 카메라 좌표를 베이스 좌표로 바꾼다.
- 손-눈 보정: 카메라가 로봇 손목에 달린 위치를 미리 잰 일이다. 그 결과 T_tool_cam.json은 강사가 준다.
- 홈 포즈: D5에서 쓴 것과 같다. 카메라가 작업대를 수직으로 내려다보는 로봇 자세다(아래 「홈 포즈와 `1_save_home.py`」).
- 작업 범위(`workspace_mm`): 끝단이 움직여도 되는 X, Y, Z 구간이다. 로봇이 닿는 범위가 아니다.
- 띄우는 높이(`CLEARANCE_MM`): 물체 윗면 위로 끝단을 띄우는 높이다. 최저 허용 높이(`z_min_mm`): 끝단이 내려가도 되는 가장 낮은 Z다.

2부 · 비전알고리즘 기반 로봇 어플리케이션 · 12/18(금)

## 실습 진행 방식

- `t01`~`t15`: 15~25줄짜리 짧은 파일이다. 한 파일에 빈칸(`____`)이 한 곳이고 개념도 하나다. **실행하기 전에** 표의 「실행 전에 말해 볼 것」 칸의 질문에 조원에게 말로 예상한다. 그다음 빈칸을 채우고 실행해 예상과 비교한 뒤, 출력을 보고 「실행 뒤 볼 것」 칸의 질문에 답해 본다. 정답 코드와 출력은 강사가 슬라이드로 보여 준다. 카메라와 로봇이 없어도 된다.
- 표의 「난이도」 열은 1~5다. 1은 출력 읽기나 값 하나 바꾸기, 2는 식 하나(산술·비교·인덱싱), 3은 함수 호출 하나나 라이브러리 인자, 4는 조건이나 반복이 든 줄, 5는 앞 t파일에서 채운 줄을 `2_to_base.py`의 빈칸에 옮겨 연결하는 것이다. 오늘은 3에 연쇄 비교 하나도 든다.
- `2_to_base.py`, `3_move_above.py`: 실습에서 실행하는 파일이다. `2_to_base.py`의 빈칸 두 곳은 앞의 t파일에서 채운 줄과 같다. `3_move_above.py`에는 빈칸이 없고 t파일에서 연습한 줄이 들어 있다.
- **장면 과제**: 실습마다 하나씩 있는 필수 과제다. 우리 조 target.json, intrinsics.json, base_target.json, robot.json 값으로 풀어야 답이 나온다. 조마다 답이 다르다. 로봇이 없어도 풀 수 있게 계산과 이동 전 출력만 쓴다.
- **로봇이 움직이는 단계**: 이동 전에 출력되는 「목표」 줄을 먼저 보고, 검사 통과 후, 비상정지 옆 사람 확인 후에만 움직인다. 예상은 이동 전에 조원에게 말로 한다. 로봇 차례를 기다리는 조원은 표에 나온 t파일, 장면 과제를 한다.
- **강사 확인**: 실습이 끝날 때 강사가 조마다 질문 1개를 한다. 조원 누구나 우리 조 파일과 코드로 답할 수 있어야 한다.
- **역할**: 좌표 담당은 `2_to_base.py`와 조 파일 4개(intrinsics.json, T_tool_cam.json, T_base_cam.json, robot.json)를 맡는 조원이다. 모션 담당은 D7에서 로봇을 움직이는 코드를 맡을 조원이다. D5의 검출 담당과는 따로 정한다. 조에서 실습 1 시작 때 정하고, 한 사람이 둘 다 맡아도 된다.
- **제출**: 제출은 파일이다. 실습이 끝나면 `python submit.py`를 실행해 그 실습 줄이 모두 통과인지 본다. 자로 잰 값(5회 오차와 통과 기준)만 `submit.py` 맨 위 변수에 숫자로 넣는다.
- AI를 써도 된다. 예상은 AI에게 묻기 전에 조원에게 말하고, 장면 과제의 값은 직접 잰다.
- 시간은 필수 단계 기준이다. 실습 3·4·5의 시각 구간에는 15분 쉬는 시간이 들어 있어, 구간에서 15분을 빼면 각 실습의 「전체」 시간과 같다. 남는 시간에는 각 실습 끝의 「도전」을 한다.

## 목차

- [0. 준비](#0-준비)
- [실습 1. 내부 파라미터 저장하고 빈칸 1 채우기 (10:00–10:30)](#실습-1-내부-파라미터-저장하고-빈칸-1-채우기-10001030)
- [실습 2. 빈칸 2 채우고 검산하기 (11:00–11:45)](#실습-2-빈칸-2-채우고-검산하기-11001145)
- [실습 3. 연습 로봇으로 거부를 확인하고 첫 이동 (13:20–14:25)](#실습-3-연습-로봇으로-거부를-확인하고-첫-이동-13201425)
- [실습 4. 물체 자리를 바꿔 5회 오차 측정 (14:40–15:45)](#실습-4-물체-자리를-바꿔-5회-오차-측정-14401545)
- [실습 5. 오차 원인 정리하고 결과 보고 (16:00–17:20)](#실습-5-오차-원인-정리하고-결과-보고-16001720)
- [활동 A1. 조별 오차 발표 (17:20–17:40)](#활동-a1-조별-오차-발표-17201740)
- [생각해보기](#생각해보기)
- [잘 안 될 때](#잘-안-될-때)
- [마무리](#마무리)

## 0. 준비

10:00 실습 1을 시작하기 전에 끝낸다.

### 폴더 배치

1. 저장소 폴더(D1에서 `git clone`으로 받은 폴더)에서 `git stash` → `git pull` → `git stash pop` 순서로 강사가 고친 내용을 받는다. 앞 날 빈칸을 채운 파일이 있을 때 `git pull`만 하면 「Your local changes … would be overwritten」을 띄우고 멈추기 때문이다. 고친 파일이 없는 날에는 `git stash`가 「No local changes to save」, `git stash pop`이 「No stash entries found」라고 나오는데 오류가 아니다. 무시하고 다음 줄로 간다. 자세한 방법은 저장소 맨 위 README.md에 있다. code/D6은 code/D5 옆에 이미 있다. 2_to_base.py는 ../D5/target.json을 읽는다. 연습(`python 2_to_base.py sample`)은 ../D5/captures/sample/target.json을 읽는다.

```text
code/
  D5/   2_pick_target.py, target.json …
  D6/   2_to_base.py, 0_make_sample.py, 1_save_intrinsics.py, 1_save_home.py, robot_io.py, 3_move_above.py, robot_template.json
        t01_pixel_x.py ~ t15_mean_error.py   짧은 연습 파일, 빈칸 1곳씩
        submit.py   제출 확인 (python submit.py)
```

> 참고: 연습 target.json이 없으면 D5 폴더에서 `python 0_make_sample.py`, `python 2_pick_target.py sample`로 연습 target.json(`code/D5/captures/sample/target.json`)을 먼저 만든다. 실제 D5 `target.json`은 건드리지 않는다. code/D3이 code/D5 옆에 있어야 하고, code/D5에 model.pt가 있어야 한다. model.pt는 D4에서 만든 것이거나 강사가 나눠 주는 예비 파일이고, 받은 파일은 code/D5 폴더에 `model.pt`라는 이름으로 둔다. model.pt를 끝내 못 받았으면 `2_pick_target.py`를 돌릴 수 없다. 이때 연습은 `code/D5/README.md`의 「실습 3. 빈칸 2 채우고 target.json 만들기」 안 「실행 결과」에 있는 「target.json 예시」 JSON을 그대로 `code/D5/captures/sample/target.json`으로 저장한 뒤(`captures/sample` 폴더가 없으면 만든다), 이 README의 실습 1(D6 폴더의 `0_make_sample.py`)부터 `python 2_to_base.py sample`로 이어 간다. 그 예시는 D5 연습 장면 0번 값이라 이 README의 연습 숫자(−98.0, 535.5 등)와 같다. 실습실 로봇에 쓸 target.json은 이 방법으로 만들 수 없으니 model.pt와 함께 강사에게 받는다.

> 준비: 오늘 코드는 numpy를 쓴다. `import numpy`에서 멈추면 `python -m pip install numpy`를 실행한다. D1에서 Python 3.11을 따로 깔았다면 `python`을 `py -3.11`로 바꿔 `py -3.11 -m pip install numpy`로 실행한다. D5 연습 target.json을 만들려면 torch도 필요하다. D4에서 쓴 설치 줄은 `python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cu128`이다.

> 참고: 오늘 쓰는 조 파일 4개(intrinsics.json, T_tool_cam.json, T_base_cam.json, robot.json) 중 연습 파일은 `python 0_make_sample.py`(intrinsics.json, T_tool_cam.json, robot.json)와 `python 1_save_home.py`(T_base_cam.json)가 만든다. 실습실 값은 intrinsics.json은 `1_save_intrinsics.py`가 만들고, **T_tool_cam.json(손-눈 보정 결과)과 robot.json은 실습 1을 시작할 때 강사에게 받는다.** T_base_cam.json과 robot.json의 홈 포즈는 홈 포즈에 서 있는 로봇에서 `python 1_save_home.py real`이 만든다(실습 1). 값을 모르면 추측해 넣지 말고 강사에게 묻는다. `robot_template.json`은 빈 양식이라 그대로 `robot.json`으로 쓰면 비어 있다고 멈춘다.

### 오늘 확인받을 것

오늘 18시 전에 아래 3가지를 조별로 확인받는다. 로봇은 물체 위 띄우는 높이까지만 가고 내려가지 않는다.

| 제출물 | 해당 실습 |
|---|---|
| `base_target.json`(실습실 intrinsics.json, T_base_cam.json으로 계산한 것), `captures/base_log.csv` | 실습 1, 2 |
| `captures/first_move.jpg`(실습실 로봇 첫 이동 사진. 끝단이 물체 위에 선 모습), `captures/move_log.csv` | 실습 3 |
| `captures/move_log.csv`의 5회 이동, `submit.py` 변수(5회 오차, 통과 기준), practice가 false인 조 파일 4개와 robot.json의 홈 포즈 | 실습 4, 5 |

`python submit.py`가 `모두 통과`를 출력하면 끝이다. 반드시 `cd code/D6`로 이동한 폴더에서 실행한다. 실습 5를 하기 전에는 「남은 항목」이 나오는 것이 정상이다.

## 실습 1. 내부 파라미터 저장하고 빈칸 1 채우기 (10:00–10:30)

목표: 픽셀 (u, v)와 depth Z로 카메라 좌표 (X, Y, Z)를 구하고, 손계산과 맞춰 본다. 홈 포즈를 저장해 `T_base_cam.json`을 만든다.

시간: 필수 25분 / 전체 30분

| 순서 | 파일 | 난이도 | 빈칸 | 실행 전에 말해 볼 것 | 실행 뒤 볼 것 | 분 |
|---|---|---|---|---|---|---|
| 1 | 강사에게 받은 `T_tool_cam.json`·`robot.json`, `0_make_sample.py`, `1_save_intrinsics.py`, `1_save_home.py` | — | — | 0_make_sample.py가 저장하는 파일 수는? | 만든 파일의 practice 값은 무엇이고, 실습실 로봇 실행에 어떤 영향을 주나? 1_save_home.py는 robot.json에 어떤 두 키를 저장했나? | 5 |
| 2 | `t01_pixel_x.py` | 2 | X 식 (u, cx, Z, fx) | u가 cx보다 작을 때 X의 부호는? | u 427.7 줄의 X 부호는 물체가 사진 어느 쪽에 있다는 뜻인가? | 3 |
| 3 | `t02_pixel_y.py` | 2 | Y 식 (v, cy, Z, fy) | v 700일 때 Y의 부호는? | v 326.8 줄과 v 700.0 줄 중 \|Y\|가 더 큰 줄은 어느 쪽이고, cy에서 몇 px 떨어졌나? | 3 |
| 4 | `t03_intrinsics_check.py` | 2 | 값이 0 이하인지 묻기 | False가 나오는 줄은 몇 줄인가? (3줄 중) | False가 나온 줄은 각각 어느 키 때문에 걸렸나? | 3 |
| 5 | `2_to_base.py` 빈칸 1 | 5 | t02와 같은 줄 | 카메라 좌표 Y는 몇 mm인가? | 출력 Y와 손계산 Y의 차이는 몇 mm인가. 0.1 mm보다 크면 v, cy, fy, Z 중 어느 값을 의심하나? | 2 |
| 6 | 손계산 | — | 아래 「손계산 확인」 | — | — | 3 |
| 7 | 장면 과제 | — | 아래 「장면 과제: 우리 조 물체의 X, Y 부호」 | — | — | 3 |
| 8 | 강사 확인 | — | 질문 1개에 답하기 | — | — | 3 |

> 참고: 1번에서 카메라를 연결한 노트북 한 대가 `1_save_intrinsics.py`를 실행하는 동안, 나머지 조원은 2번 `t01_pixel_x.py`를 먼저 시작한다. 홈 포즈 저장(`1_save_home.py real`)도 조에서 노트북 한 대가 하고 결과 파일을 나눈다.

예제 코드: `0_make_sample.py`, `1_save_intrinsics.py`, `2_to_base.py`

### 주요 함수와 역할

- `main()` (0_make_sample.py): 카메라와 로봇 없이 연습할 intrinsics.json, T_tool_cam.json, robot.json을 만든다. 세 파일에 practice가 true로 붙고, practice가 false인 실습실 값 파일이 이미 있으면 덮어쓰지 않는다. T_base_cam.json은 만들지 않는다. 홈 포즈에서 계산하는 `1_save_home.py`가 만든다.
- `main()` (1_save_intrinsics.py): 실습실 Mech-Eye에서 depth map의 내부 파라미터 fx, fy, cx, cy를 읽어 intrinsics.json에 저장한다.
- `main()` (1_save_home.py): 지금 로봇의 끝단 위치·자세와 관절값을 읽고(상태만 읽는다. 로봇은 움직이지 않는다), 끝단이 수직인지 확인한 뒤 `T_base_cam = T_base_tool(홈 포즈) @ T_tool_cam`을 계산한다. robot.json에 홈 포즈(`home_joints_deg`, `home_tool_pose`)를, T_base_cam.json에 계산한 행렬을 저장한다.
- `load_intrinsics()` (2_to_base.py): intrinsics.json에서 fx, fy, cx, cy를 읽고 비었거나 0 이하면 멈춘다.
- `pixel_to_camera()` (2_to_base.py, 빈칸 1): 픽셀 (u, v)와 depth Z(mm)를 카메라 좌표 (X, Y, Z) mm로 바꾼다. X 줄은 주어져 있고 Y 줄을 채운다.
- `main()` (2_to_base.py): target.json을 읽어 카메라 좌표와 베이스 좌표를 출력하고 base_target.json에 저장한다.

### 홈 포즈와 `1_save_home.py`

카메라는 로봇 손목에 달려 있다(eye-in-hand). 로봇이 움직이면 카메라도 같이 움직인다. 그래서 D1~D5에서 찍은 사진, D3 학습 사진, D4 모델, D5 바닥 depth, 오늘 만드는 `T_base_cam`은 모두 **같은 로봇 자세**에서 찍고 계산한 것이어야 한다. 이 자세를 **홈 포즈**라고 부른다. D1~D5에서 로봇은 움직이지 않았다. 강사가 홈 포즈에 세워 둔 채 그대로였다.

> 참고: 다른 수업에서 잰 사례다(우리 사진이 아니다). 우리 D3 학습 사진과 D5 검출 사진은 모두 수직 홈 포즈에서 찍었다. 이 사례에서는 학습 사진을 찍은 자세(카메라가 31° 기울고 작업대에서 약 480 mm)와 다른 자세(수직, 350 mm)에서 검출 사진을 찍었더니 피규어 점수가 0.99에서 0.62로 떨어졌다. 자세가 다르면 같은 물체가 다르게 보이고, 그 자세의 T_base_cam도 다르다.

홈 포즈 조건:

- 끝단이 수직으로 아래를 본다(자세 rx 180, ry 0). 자세 rx, ry, rz는 베이스 X, Y, Z축 차례로 돈 각도(°)다. `1_save_home.py`는 수직에서 2° 넘게 벗어나면 저장하지 않는다.
- 작업 범위가 카메라 화면에 다 들어온다.
- 특이점에서 먼 자세다. 특이점은 팔이 일직선에 가깝게 펴져, 끝단을 직선으로 움직이려면 관절이 한꺼번에 크게 돌아야 하는 자세다.

실습실 홈 포즈 예(강사 장비에서 잰 값이고 우리 장비 값은 다를 수 있다): 끝단 X −120.5, Y 209.8, Z 275.0 mm, 자세 (180, 0, −60)°, 관절 (157.8, −67.9, −47.1, −155.0, 90.0, 127.8)°. 카메라는 작업대 위 약 350 mm에서 약 247 × 198 mm를 본다. 홈 포즈의 Y 209.8은 작업 범위 Y 220~320 밖이지만 오류가 아니다. 작업 범위 검사는 물체 위로 가는 이동에만 쓰고 홈 포즈에는 쓰지 않는다.

강사가 홈 포즈를 잡는 순서(수업 전에 한 번. 학생은 하지 않는다. 펜던트는 로봇을 조작하는 손에 드는 단말이다):

1. 펜던트로 끝단을 작업대 가운데 위로 옮기고 자세를 rx 180, ry 0(수직)으로 맞춘다.
2. Mech-Eye 화면으로 작업 범위가 다 보이는 높이로 맞춘다.
3. 팔이 일직선에 가깝지 않은지 본다. 가까우면 관절을 바꿔 다시 잡는다.
4. 그 자세 그대로 두고 D1 촬영부터 D5까지 한다.

`python 1_save_home.py real`이 하는 일:

1. 로봇 상태만 읽는다. 로봇은 움직이지 않고 펜던트 스크립트도 필요 없다.
2. 끝단이 수직인지 확인한다(2° 안).
3. `T_base_cam = T_base_tool(홈 포즈) @ T_tool_cam`을 계산한다. T_base_tool은 홈 포즈의 끝단 위치·자세로 만든 4×4 행렬이고, T_tool_cam은 카메라 → 끝단 4×4 행렬이다(`T_tool_cam.json`, 손-눈 보정 결과. 강사에게 받는다). 이름 `T_a_b`는 「b 좌표계의 점을 a 좌표계로 바꾸는 행렬」이라고 읽는다. T_base_cam은 카메라 좌표를 베이스 좌표로 바꾼다.
4. `robot.json`에 `home_joints_deg`(관절 6개)와 `home_tool_pose`(x, y, z, rx, ry, rz)를, `T_base_cam.json`에 계산한 행렬을 저장한다.

> 참고: 실습실에서 이 계산으로 만든 T_base_cam은 손-눈 보정으로 직접 구한 T_base_cam과 0.04 mm 안에서 같았다. T_tool_cam은 홈 포즈 주변 자세로 구한 값이어야 한다. 홈 포즈 주변 11자세로 구한 값은 검증 중앙값 0.93 mm, 최대 2.21 mm(3장을 뺀 결과)였고, 다른 자세 주변에서 구한 값을 쓰면 3.6~5.9 mm 어긋났다.

홈 포즈를 바꾸면 다시 해야 하는 것(그래서 수업 중에는 바꾸지 않는다):

| 바뀌는 것 | 다시 할 일 |
|---|---|
| D5 바닥 depth | 새 홈 포즈에서 D5 바닥을 다시 찍는다 |
| D3 학습 사진 | 새 홈 포즈에서 다시 찍는다 |
| D4 모델 | 새 사진으로 다시 학습한다 |
| T_base_cam | `1_save_home.py`를 다시 실행한다 |

### 순서

1. 강사에게 실습실 파일 두 개를 받아 `code/D6`에 둔다. 조에서 노트북 한 대가 받아 조원에게 나눈다. 연습만 하는 노트북은 이 단계를 건너뛰고 2번으로 간다.

- `T_tool_cam.json`: 손-눈 보정 결과(카메라 → 끝단, 이동 성분 mm). 조마다 장비가 다르면 조별 파일을 받는다.
- `robot.json`: 안전값(작업 범위, 속도 상한 등). 홈 포즈 칸(`home_joints_deg`, `home_tool_pose`)은 `null`이다. 4번의 `1_save_home.py real`이 채운다.

> 참고: robot.json은 한 번만 받는다. 다시 받아 덮어쓰면 저장한 홈 포즈가 지워진다. 다시 받았다면 로봇이 홈 포즈에 서 있을 때 4번의 `python 1_save_home.py real`을 다시 실행한다.

2. 연습 파일 3개를 만든다. 실습실 값 파일(practice가 false)이 이미 있으면 덮어쓰지 않는다.

```bash
cd code/D6
python 0_make_sample.py
```

3. 조에서 카메라를 연결한 노트북 한 대로 실습실 카메라의 내부 파라미터를 저장하고, intrinsics.json을 조원에게 나눈다.

```bash
python 1_save_intrinsics.py
```

> 참고: `1_save_intrinsics.py`는 depth map의 내부 파라미터를 읽는다. target.json의 u, v와 Z가 depth map 기준이고, 컬러 영상과 depth map의 픽셀 위치가 맞는다고 보고 계산한다. 물체가 사진에서 보이는 위치와 계산한 X, Y 부호가 일관되게 어긋나면 강사에게 알린다.

4. 홈 포즈를 저장하고 T_base_cam.json을 만든다. 실습실은 강사가 로봇을 홈 포즈에 세워 둔 상태에서 조에서 노트북 한 대가 `real`로 실행하고, T_base_cam.json과 robot.json을 조원에게 나눈다. 인자 없는 줄은 연습 로봇이 서 있는 자세로 계산하는 연습이다. 1번에서 받은 실습실 robot.json이 있으면 robot.json을 덮어쓰지 않고, T_base_cam.json도 실습실 값(practice가 false)이면 덮어쓰지 않는다. 덮어쓰지 않는 파일은 화면에 계산만 보여 준다. T_base_cam.json이 없으면 연습 값(practice가 true)으로 새로 만들고, 뒤의 `real` 실행이 그 파일을 덮는다.

```bash
python 1_save_home.py
python 1_save_home.py real
```

> 참고: 두 번째 줄(`real`)은 실습실에서만 실행한다. T_tool_cam.json이나 robot.json이 연습 파일이면 멈춘다. T_tool_cam의 이동 성분이 모두 10보다 작으면(m 단위로 보임) 멈추니 강사에게 mm 단위 파일을 받는다. 끝단이 수직에서 2° 넘게 기울어 있으면 저장하지 않으니 강사에게 알린다.

5. 2_to_base.py의 `pixel_to_camera()`에서 빈칸 1을 채운다.

```python
x = (u - k["cx"]) * z / k["fx"]
# TODO(빈칸 1): 위 줄과 같은 방식으로 세로 방향 Y를 쓴다 (v, k["cy"], k["fy"]).
y = ____
```

6. 실행한다. 카메라 좌표 줄이 나온 뒤 NameError가 나면 빈칸 2 때문이다. 실습 2에서 채운다.

```bash
python 2_to_base.py
```

카메라와 로봇 없이 연습 파일로 하면 `python 2_to_base.py sample`로 실행한다. D5의 연습 target.json(`../D5/captures/sample/target.json`)을 읽고, 결과는 항상 연습 파일(practice true)로 만든다.

7. 우리 target.json 값과 intrinsics.json 값으로 X, Y를 손으로 계산하고 출력과 비교한다.

### 실행 결과

`0_make_sample.py`의 출력:

```text
연습 파일 저장: intrinsics.json
연습 파일 저장: T_tool_cam.json
연습 파일 저장: robot.json
```

`1_save_home.py`의 출력(연습):

```text
지금 끝단: X 450.0  Y 60.0  Z 526.0 mm  자세 (180.0, 0.0, 0.0)°
지금 관절: (0.0, -90.0, 90.0, -90.0, -90.0, 0.0)°
수직 확인: 끝단 Z축이 바로 아래에서 0.0° (허용 2°)
T_base_cam = T_base_tool(홈) @ T_tool_cam
[[  0.  -1.   0. 450.]
 [ -1.   0.   0.   0.]
 [  0.   0.  -1. 596.]
 [  0.   0.   0.   1.]]
카메라 위치(베이스): X 450.0  Y 0.0  Z 596.0 mm
저장: robot.json (home_joints_deg, home_tool_pose), T_base_cam.json
```

연습 파일로 실행한 `2_to_base.py sample` 출력 예시:

```text
목표 물체: 상자  u 427.7  v 326.8  Z 553.7 mm  각도 -27.9°
연습 파일로 계산합니다(intrinsics.json, T_base_cam.json, D5 연습 장면 target.json). 실습실 로봇에는 쓰지 않습니다.
카메라 좌표 (mm): X   -98.0  Y      …  Z   553.7
```

`…` 자리는 빈칸 1을 채우고 실행하면 나오는 Y 값이다. 실행 전에 한 예상, 손계산과 비교한다.

### 손계산 확인

식에 넣는 값은 `../D5/target.json`의 u, v, Z와 `intrinsics.json`의 fx, fy, cx, cy다. X와 Y를 손으로 계산해 출력과 비교한다. 출력한 카메라 좌표는 `base_target.json`의 `camera_mm`에 저장된다.

> 참고: 연습 예: X = (427.7 − 640) × 553.7 / 1200 = -98.0 mm. 손계산과 출력이 0.1 mm 안에서 같으면 맞다.

> 참고: 이 README의 연습 숫자(-98.0, 535.5, 42.3 등)는 D5 README의 target.json 예시(u 427.7, v 326.8, Z 553.7 mm)에서 나온 값이다. 연습 장면에는 점수가 비슷한 상자가 둘 있어서 어느 쪽이 목표가 될지는 model.pt마다 다르므로, 내 출력이 이 숫자와 달라도 오류가 아니다. 숫자를 맞춰 보려면 D5 README의 target.json 예시를 `../D5/captures/sample/target.json`으로 저장하고 `python 2_to_base.py sample`을 실행한다.

> 참고: RealSense 예제 [3_click_to_3d.py](https://github.com/portal301/ur-python-tutorial/blob/main/Session2_openCV_and_3D_camera/2_3d_data/3_click_to_3d.py)는 이 계산을 `rs.rs2_deproject_pixel_to_point(intrin, [x, y], depth)` 한 줄로 한다. 함수 안에서는 X = (u − cx)·Z / fx와 같은 방식으로 계산한다(Y는 세로 방향이라 v, cy, fy를 쓴다). 단위는 m이다(우리 코드는 mm).
>
> 라이브러리 함수가 없는 카메라도 fx, fy, cx, cy만 있으면 이 두 줄로 계산할 수 있다. 그래서 오늘은 이 두 줄을 직접 쓴다.

### 장면 과제: 우리 조 물체의 X, Y 부호

로봇은 필요 없다. 우리 조 `../D5/target.json`의 u, v와 `intrinsics.json`의 cx, cy로 푼다.

1. u, v, cx, cy를 읽는다.
2. `2_to_base.py`를 실행하기 전에 X와 Y가 양수일지 음수일지 조원에게 말로 예상한다. u가 cx보다 작으면 X는 음수이고, v가 cy보다 작으면 Y는 음수다.
3. 출력과 비교한다. 예상과 다르면 어느 값을 잘못 읽었는지 강사 확인에서 말한다. 출력 부호는 `base_target.json`의 `camera_mm`에 저장된다.

> 참고: 실습실 intrinsics.json이 아직 없으면 연습 파일 값으로 풀고, 연습 파일 값이라고 강사에게 말한다.

### 도전 (5분)

`t01_pixel_x.py`의 fx를 1200.0에서 2400.0으로 바꿔 실행한다. 실행 전에 X가 −98.0에서 얼마로 바뀔지 조원에게 말로 예상한다. 확인한 뒤 fx를 원래 값으로 되돌린다. `2_to_base.py`가 읽는 intrinsics.json은 건드리지 않는다.

## 실습 2. 빈칸 2 채우고 검산하기 (11:00–11:45)

목표: 카메라 좌표에 4×4 행렬 T_base_cam을 곱해 로봇 베이스 좌표를 구하고, 물체를 옮겨 방향이 맞는지 확인한다.

시간: 필수 40분 / 전체 45분

| 순서 | 파일 | 난이도 | 빈칸 | 실행 전에 말해 볼 것 | 실행 뒤 볼 것 | 분 |
|---|---|---|---|---|---|---|
| 1 | `t04_move_delta.py` | 2 | 옮긴 뒤 − 옮기기 전 | X 방향이 반대 줄에서 ΔX의 부호는? | ΔX, ΔY가 (+50, 0) 모양이 아닌 두 줄은 각각 어느 축이 잘못됐나? | 4 |
| 2 | `t05_matmul.py` | 3 | 4×4 행렬 곱하고 앞 3개 남기기 | 1을 붙인 X와 0을 붙인 X의 차이는 몇 mm인가? | 1을 붙인 줄과 0을 붙인 줄의 X, Z 차이는 T의 어느 열 값과 같은가? | 4 |
| 3 | `t06_rotation_check.py` | 3 | r @ r.T | `r @ r.T` 검사를 통과(True)하는 줄은 몇 줄인가? (3줄 중) | 행렬식이 −1.0인 줄은 r @ r.T 검사를 통과했다. 이 줄이 왜 문제인가? | 3 |
| 4 | `t07_unit_mm.py` | 3 | 이동 성분의 가장 큰 값이 10보다 작은지 | 멈춤이 나오는 줄은 몇 줄인가? (3줄 중) | 값이 m도 mm도 아닌 「전부 0」 줄은 왜 멈추나? | 4 |
| 5 | `2_to_base.py` 빈칸 2 | 5 | t05와 같은 줄 | 베이스 좌표 X는 몇 mm인가? | 베이스 Z가 카메라 Z와 크게 다른 것은 T의 어느 값 때문인가? | 8 |
| 6 | 파일 확인 | — | 아래 「남는 파일」 | — | — | 4 |
| 7 | 장면 과제 | — | 아래 「장면 과제: +X, +Y 50 mm 검산」 | — | — | 10 |
| 8 | 강사 확인 | — | 질문 1개에 답하기 | — | — | 3 |

용어: 회전 행렬 r이면 `r @ r.T`(r과 r을 뒤집은 행렬의 곱)가 단위행렬(대각선만 1인 행렬)이고 행렬식(행렬에서 나오는 숫자 하나)이 1이다. 행렬식이 −1이면 좌표 방향이 거울처럼 뒤집힌 것이다.

예제 코드: `2_to_base.py` (D5의 `1_capture_scene.py`, `2_pick_target.py`를 검산에 다시 쓴다)

### 주요 함수와 역할

- `load_extrinsic()` (2_to_base.py): T_base_cam.json에서 4×4 행렬을 읽고 마지막 줄이 [0, 0, 0, 1]인지, 왼쪽 위 3×3(방향 R)이 회전 행렬(축 방향만 돌리고 길이는 바꾸지 않는 행렬)인지, 이동 성분 단위가 mm인지 검사한다. T_base_cam은 카메라와 로봇 베이스 사이의 위치 관계(extrinsic)를 4×4 행렬로 쓴 것이고, 실습 1의 `1_save_home.py`가 홈 포즈에서 계산해 저장했다. 파일의 모양이 다르면 이 함수만 고친다.
- `camera_to_base()` (2_to_base.py, 빈칸 2): 카메라 좌표 (X, Y, Z)를 로봇 베이스 좌표로 바꾼다. 행렬에 곱하려고 끝에 1을 붙인 값에 `t_base_cam`을 곱한 뒤 앞 3개만 남기는 줄을 채운다.
- `main()` (2_to_base.py): 두 변환 결과를 출력하고 base_target.json에 저장한다. target.json이 없으면 지난 base_target.json을 지우고 멈춘다.

### 순서

1. T_base_cam.json을 확인한다. 실습 1의 `1_save_home.py`가 아래 형식(단위 mm)으로 저장한 파일이다. 없으면 `python 1_save_home.py`(연습이면 0_make_sample.py 다음에)를 먼저 실행한다.

```json
{
  "T_base_cam": [
    [r, r, r, tx],
    [r, r, r, ty],
    [r, r, r, tz],
    [0, 0, 0, 1]
  ]
}
```

> 참고: 이동 성분은 mm이고, 행렬은 카메라 좌표를 베이스 좌표로 바꾸는 방향(T_base_cam)이다. 손으로 옮겨 적은 값이 반대 방향(베이스 → 카메라)이거나 단위가 m이면 `load_extrinsic()`이 멈추거나 좌표가 틀리게 나오니, 손으로 고치지 말고 `1_save_home.py`를 다시 실행한다.

2. 2_to_base.py의 `camera_to_base()`에서 빈칸 2를 채운다.

```python
p = np.append(p_cam, 1.0)  # (X, Y, Z, 1)
# TODO(빈칸 2): 4×4 행렬 t_base_cam과 p를 곱한 결과(@)에서 앞 3개만 남긴다.
p_base = ____
```

3. 실행한다.

```bash
python 2_to_base.py
```

4. 위 3번의 실행 결과를 확인한다. 실습실 intrinsics.json, T_base_cam.json으로 계산한 우리 값은 `base_target.json`에 저장되고, `captures/base_log.csv`에 한 줄 덧붙는다. 같은 명령을 한 번 더 실행하지 않는다. 한 번 더 하면 같은 줄이 두 개 쌓여 5번 검산의 마지막 세 줄이 어긋난다.

5. 검산: 물체를 작업대의 베이스 +X 화살표 방향으로 50 mm 옮기고 D5부터 다시 실행한다. 이어서 +Y로도 50 mm 옮겨 본다. 옮기기 전 값은 순서 4의 실행이 남긴 줄이고, 옮길 때마다 `2_to_base.py`를 실행해 모두 세 줄(옮기기 전, +X 50 mm, +Y 50 mm)이 쌓이게 한다.

```bash
cd ../D5
python 1_capture_scene.py
python 2_pick_target.py
cd ../D6
python 2_to_base.py
```

> 참고: +X로 옮겼는데 X가 줄면 축 방향이 반대다. Y가 바뀌면 X와 Y가 바뀌었다. 같은 물체 윗면 Z가 자리마다 크게 다르면 카메라 기울기(회전)를 의심한다. 강사에게 알린다.

> 참고: 작업대에 베이스 +X, +Y 방향 표시가 없으면 강사에게 어느 쪽인지 묻고 표시를 붙인다.

### 실행 결과

연습 파일로 실행한 출력 예시:

```text
카메라 좌표 (mm): X   -98.0  Y   -85.5  Z   553.7
베이스 좌표 (mm): X      …  Y    98.0  Z    42.3
저장: base_target.json
```

`…` 자리는 빈칸 2를 채우고 실행하면 나오는 X 값이다. 실행 전에 한 예상과 비교한다.

base_target.json 예시:

```json
{
  "name": "상자",
  "x_mm": "…",
  "y_mm": 98.0,
  "z_mm": 42.3,
  "angle_deg": -27.9,
  "camera_mm": [-98.0, "…", 553.7],
  "practice": true
}
```

> 참고: 연습 T_base_cam은 카메라가 작업대 위 596 mm에서 아래를 보는 배치다. 그래서 베이스 X = −카메라 Y + 450, 베이스 Y = −카메라 X, 베이스 Z = −카메라 Z + 596이다. 슬라이드 22가 행마다 풀어 보여 준다.

> 참고: z_mm는 물체 윗면 중심의 베이스 Z다. D5 target.json의 z_mm(카메라에서 윗면까지의 거리)와 뜻이 다르다. practice가 true면 연습 파일로 계산한 것이라 실습실 로봇에 쓰지 않는다.

### 저장되는 파일

`2_to_base.py`를 실행할 때마다 `captures/base_log.csv`에 이름, 베이스 X, Y, Z, practice가 한 줄 덧붙는다. 검산은 마지막 세 줄의 차이(옮긴 뒤 − 옮기기 전)로 본다. `python submit.py`는 practice가 False인 줄(실습실 값으로 계산한 줄)만 센다. 연습 파일로 계산한 줄은 세지 않는다. `python submit.py`가 그 차이를 ΔX, ΔY로 보여 준다. 이 차이는 base_log.csv의 마지막 세 줄로 계산하므로, 검산을 끝낸 직후 submit 화면으로 확인한다. 그 뒤 실습 4와 5에서 `2_to_base.py`를 또 실행하면 마지막 세 줄이 바뀌어 ΔX, ΔY도 달라진다. 「base_log.csv에 실습실 값으로 계산한 세 줄 이상」 통과 판정은 줄이 더 쌓여도 그대로다. +X로 옮긴 줄은 ΔX가 약 +50이고 ΔY가 거의 0이면 맞다. +Y로 옮긴 줄은 반대다.

> 참고: 카메라를 어디에 붙이느냐에 따라 좌표를 로봇에 넘기는 방법이 달라진다.
>
> - 우리 실습실: 카메라가 로봇 손목에 달려 있다(eye-in-hand). 카메라 위치는 로봇 자세에 따라 달라지므로 T_base_cam은 홈 포즈 한 자세에서만 맞는다. 그래서 사진을 홈 포즈에서 찍고, 이동이 끝나면 홈 포즈로 돌아온다. 홈 포즈를 바꾸면 T_base_cam을 다시 만든다. 카메라를 작업대 위에 고정하는 방식(eye-to-hand)이면 T_base_cam을 한 번 구해 두고 로봇 자세와 상관없이 쓰지만, 우리는 그 방식이 아니다.
> - 같은 저장소 Session4 예제 [move_to_obj_center.script](https://github.com/portal301/ur-python-tutorial/blob/main/Session4_AI_robot/4_pick_and_place/scripts/move_to_obj_center.script)도 카메라를 그리퍼에 붙였다(eye-in-hand). 노트북이 카메라 기준 좌표만 로봇에 보내고, 로봇이 `set_tcp(tcp_camera)`로 카메라 위치(손으로 잰 오프셋 `p[-0.03, -0.06, 0.03, 0, 0, 0]`, m)를 도구 끝으로 지정한 뒤 `pose_trans(get_actual_tcp_pose(), p_rel)`로 현재 자세 기준 목표를 만든다. 촬영한 순간의 로봇 자세를 기준으로 계산한다는 점은 우리와 같다. 다른 점은 우리는 홈 포즈에서 4×4 행렬 T_base_cam을 계산해 두고 쓴다는 것이다. 촬영 뒤 로봇을 움직이면 다시 찍어야 하고 손으로 잰 오프셋의 오차가 그대로 위치 오차가 된다.
> - 그 예제는 depth의 절반 높이(`buf[3]/2`)까지만 내려간다. 우리 `3_move_above.py`가 물체 위 띄우는 높이(CLEARANCE_MM)에서 멈추는 것과 같은 목적이다.

### 장면 과제: +X, +Y 50 mm 검산

로봇은 쓰지 않는다. 로봇이 멈춰 있고 움직이는 명령이 없는 것을 확인한 뒤에만 물체를 손으로 옮긴다.

1. 순서 5의 검산을 한다. 물체를 +X로 50 mm 옮겨 D5부터 다시 실행하고, 이어서 +Y로 50 mm 옮겨 다시 실행한다.
2. 결과는 `captures/base_log.csv`에 남는다. 옮기기 전과 옮긴 뒤의 차이는 `t04_move_delta.py`의 ΔX, ΔY와 같은 방식으로 뺀다. `python submit.py`가 계산해 보여 준다.
3. 우리 조 결과가 t04 출력의 세 줄(방향이 맞음, X 방향이 반대, X와 Y가 바뀜) 중 어느 줄과 닮았는지 강사 확인에서 말한다.

### 도전 (5분)

`t07_unit_mm.py`의 「mm로 적음」 줄 값을 `[8.0, 0.0, 5.0]`으로 바꿔 실행한다. 실행 전에 통과인지 멈춤인지 조원에게 말로 예상한다. 값이 mm여도 멈추는 경우가 있다는 점을 조원에게 한 줄로 설명하고, 확인한 뒤 원래 값으로 되돌린다.

## 실습 3. 연습 로봇으로 거부를 확인하고 첫 이동 (13:20–14:25)

목표: 안전 검사가 위험한 명령을 막는 것을 연습 로봇으로 확인한 뒤, 강사와 함께 실습실 로봇을 물체 위 띄우는 높이로 보낸다.

시간: 필수 45분 / 전체 50분. 13:20–14:25 중 15분은 쉬는 시간이다.

| 순서 | 파일 | 난이도 | 빈칸 | 실행 전에 말해 볼 것 | 실행 뒤 볼 것 | 분 |
|---|---|---|---|---|---|---|
| 1 | `t08_target_z.py` | 3 | 목표 자세 Pose 만들기 (Z = 물체 윗면 Z + CLEARANCE_MM) | 띄우는 높이 −20 mm일 때 끝단 Z는 몇 mm인가? | 작업 범위 밖이 나온 두 줄은 범위 끝에서 각각 몇 mm 벗어났나? | 4 |
| 2 | `t09_practice_gate.py` | 3 | practice가 False가 아닌지 | 거부되는 줄은 몇 줄인가? (4줄 중) | practice 항목이 없는 줄과 글자 'false'인 줄이 거부되는 이유는 무엇인가? | 4 |
| 3 | `t10_workspace.py` | 3 | low <= value <= high | 거부되는 줄은 몇 줄인가? (4줄 중) | 숫자가 아님(nan) 줄은 왜 거부됐나? | 4 |
| 4 | `t11_timeout.py` | 3 | 지금 시각이 deadline을 넘었는지 | 20 s 걸리는 이동의 결과는? | 20 s 이동은 도착과 제한 시간 초과 중 어느 쪽이 나왔고, TIMEOUT_S(15.0)와 이동 시간 중 무엇이 더 길어서인가? TIMEOUT_S를 25로 바꾸면 결과가 어떻게 달라지나? | 4 |
| 5 | `3_move_above.py` 연습 로봇 | — | 빈칸 없음. 값 3개를 바꿔 거부 확인 | 바꾼 값마다 아래 「거부 확인 표」의 출력 마지막 줄을 가리고 먼저 말해 본다 | 바꾼 값마다 어느 검사가 걸렸나. 출력의 어느 숫자가 그 검사의 한계인가? | 10 |
| 6 | `3_move_above.py real` 실습실 첫 이동 | — | 이동 전에 출력되는 목표 줄을 먼저 보고, 검사 통과 후, 비상정지 옆 사람 확인 후에만 실행 | 이동 전에 출력되는 목표 줄의 Z는 몇 mm인가? | 목표 줄의 Z에서 base_target.json의 z_mm를 빼면 CLEARANCE_MM과 같은가? 자로 잰 뒤 Enter를 누르면 끝단이 홈 포즈로 돌아오는가? | 8 |
| 7 | 장면 과제 | — | 아래 「장면 과제: CLEARANCE_MM 한계」 | — | — | 8 |
| 8 | 강사 확인 | — | 질문 1개에 답하기 | — | — | 3 |

> 참고: 조마다 로봇이 한 대라 6번 차례가 오기 전에는 7번 장면 과제를 먼저 한다. 로봇 차례가 아닌 조원은 5번의 거부 확인을 연습 로봇으로 해 본다.

예제 코드: `3_move_above.py` (공용 파일: `robot_io.py`)

### 주요 함수와 역할

- `main()` (3_move_above.py): 연결한 뒤 `require_home()`으로 로봇이 홈 포즈인지 확인하고, base_target.json의 물체 중심 위로 띄우는 높이(CLEARANCE_MM, 100 mm)를 목표로 `move_to()`를 부른다. 도착하면 목표를 move_log.csv에 남기고, 자로 잰 뒤 Enter를 받으면 `move_home()`으로 홈 포즈에 돌아온다. 안전 검사에 걸리면 `안전 검사: …` 메시지를 내고 멈춘다. 내려가서 집지 않는다.
- `load_limits()` (robot_io.py): robot.json에서 최저 허용 높이, 작업 범위, 속도 상한, 제한 시간을 읽는다. 값이 하나라도 비었거나 숫자가 아니면 멈춘다.
- `check_pose()` (robot_io.py): 목표 Z가 최저 허용 높이 이상인지, 목표가 작업 범위 안인지, 속도가 0보다 크고 상한 이하인지 검사한다.
- `move_to()` (robot_io.py): 비상정지 상태와 `check_pose()`를 통과하면 직선 이동을 시작하고, 도착을 기다리며 비상정지와 제한 시간을 계속 본다. 제한 시간을 넘으면 정지 명령을 보내고 멈춘다. 연습 로봇은 이 정지가 듣지만, 실습실 로봇은 이동 중에 정지 명령을 받지 못한다. 이동 중 정지는 펜던트 비상정지로 한다.
- `connect()` (robot_io.py): 연습 로봇(`FakeRobot`)이나 실습실 로봇(`RealRobot`)에 연결한다. practice가 true인 robot.json으로는 실습실 로봇에 연결하지 않는다.
- `FakeRobot` (robot_io.py): 이동 명령을 화면에 출력만 하는 연습 로봇이다.
- `RealRobot` (robot_io.py): 실습실 HCR-3A 로봇이다. 실제 로봇 API를 부르는 곳은 이 클래스뿐이다. 비상정지·위치·관절 상태는 컨트롤러의 상태 포트에서 읽고, 이동 명령은 펜던트에서 실행 중인 브리지 스크립트(강사가 펜던트에 넣어 둔 스크립트)로 보낸다. 그래서 `python 3_move_above.py real`을 실행하면 「펜던트에서 브리지 스크립트를 실행하세요」가 나오고, 강사가 펜던트에서 그 스크립트를 실행해야 접속한다. 위치만 읽는 `1_save_home.py real`은 브리지 스크립트가 필요 없다.
- `at_home()`, `require_home()`, `move_home()` (robot_io.py): `at_home()`은 관절 6개가 robot.json의 홈 관절값과 0.5° 안인지 본다. `require_home()`은 홈이 아니면 홈으로 돌려놓고 「홈 포즈로 돌려놓았으니 D5 촬영부터 다시 하세요」로 멈춘다(사진을 홈 포즈에서 찍어야 T_base_cam이 맞아서). `move_home()`은 지금 X, Y에서 작업 범위 Z 최대까지 곧게 올린 뒤 홈 관절값으로 관절 이동한다(관절 이동은 작업 범위를 검사하지 않아서, 작업대 가까이에서 바로 가면 물체를 칠 수 있다). 직선 이동은 특이점에 걸릴 수 있어서 홈으로는 관절 이동으로 간다. 이미 홈이면 움직이지 않는다.

### 순서

1. 연습 로봇으로 실행한다. 로봇은 움직이지 않고 보낼 명령만 출력한다.

```bash
python 3_move_above.py
```

2. 3_move_above.py 맨 위 값을 하나씩 바꿔 실행하고, 거부되는지 본다. 확인하면 원래 값으로 되돌린다. 바꿀 값과 기대 출력은 아래 「거부 확인 표」에 있다.

원래 값: CLEARANCE_MM = 100.0, SPEED_MM_S = 20.0

> 참고: 3_move_above.py는 robot.json에 홈 포즈가 없으면 「robot.json에 홈 포즈가 없습니다」로 멈춘다. 실습 1의 `1_save_home.py`를 먼저 실행한다.

> 참고: 모드 인자는 소문자 `real` 하나만 쓴다. `Real`, `--real`처럼 다른 인자를 쓰면 연습 모드로 돌지 않고 「모드는 소문자 real만 쓴다」로 멈춘다. 연습은 인자 없이 실행한다.

> 참고: robot.json은 실습 1에서 받았다. 코드는 실행한 폴더의 `robot.json`을 읽는다(`robot_io.py`의 `ROBOT_PATH`). ip, z_min_mm, workspace_mm, speed_max_mm_s, timeout_s, tool_rotation_deg 중 `null`인 칸이 있으면 실행하지 않고 강사에게 알린다. `home_joints_deg`, `home_tool_pose`는 `1_save_home.py real`이 채운 값이다. 강사에게 robot.json을 다시 받았다면 홈 포즈가 지워졌으니, 로봇이 홈 포즈에 서 있을 때 `python 1_save_home.py real`을 다시 실행한다.

3. 실습실 로봇 첫 이동. 아래를 모두 확인한 뒤 실행하고 Enter를 누른다.

- 강사가 옆에 있다
- 비상정지 버튼 옆에 한 사람이 서 있다
- 로봇이 홈 포즈에 있다(아니면 `3_move_above.py`가 홈으로 돌려놓고 멈춘다)
- 로봇 주변과 이동 경로에 사람과 물건이 없다
- base_target.json의 practice가 false다

```bash
python 3_move_above.py real
```

> 참고: 예상과 다르게 움직이면 바로 비상정지 버튼을 누른다. 끝단이 물체 위에 서면 사진을 찍어 `captures/first_move.jpg`로 저장한다. 도착하면 목표가 `captures/move_log.csv`에 한 줄 덧붙는다. 자로 잰 뒤 Enter를 누르면 `move_home`이 관절 이동으로 홈 포즈에 돌아온다. 실측 예: 관절이 최대 61° 움직이는 이동을 속도 5 °/s로 12.7 s에 마쳤고 도착 관절 오차는 0.01°였다.

> 참고: 첫 이동 전에 강사가 로봇이 홈 포즈에 서 있는지, 끝단 설정(로봇 컨트롤러에 끝단 위치를 알려 주는 TCP 설정)과 CLEARANCE_MM 100 mm가 끝단에 맞는지 확인한다. 로봇은 조마다 1대다. 강사가 옆에서 지켜보는 조 순서는 수업 때 정한다.

> 참고: 실습실 robot.json 실측 예(강사 장비): z_min 38 mm, 작업 범위 X −280~−80, Y 220~320, Z 38~220 mm, speed_max 20 mm/s, tool_rotation (180, 0, −60). 우리 장비 값은 강사가 안내한다. 기본값 SPEED_MM_S 20.0은 실습실 상한 20 mm/s와 같아 그대로 통과한다. 우리 speed_max_mm_s가 20보다 작으면 「속도 20 mm/s가 … 상한 … 이하여야 합니다」로 거부되니 SPEED_MM_S를 그 상한 이하로 낮춘다.

### 실행 결과

1번 연습 로봇 출력 예시:

```text
목표: 상자 중심 위 100 mm  X 535.5  Y 98.0  Z 142.3 mm
연습 로봇으로 실행합니다. 실습실 로봇은 움직이지 않습니다.
연습 로봇: 직선 이동 X 535.5  Y 98.0  Z 142.3 mm  자세 (180, 0, 0)°  속도 20 mm/s
도착. 끝단 바로 아래와 물체 중심 표시 사이를 자로 잰다(실습 4).
연습: 자로 재는 단계입니다. Enter를 누른 것으로 보고 홈 포즈로 돌아갑니다.
연습 로봇: 직선 이동 X 535.5  Y 98.0  Z 400.0 mm  자세 (180, 0, 0)°  속도 100 mm/s
연습 로봇: 홈 포즈로 관절 이동 (0.0, -90.0, 90.0, -90.0, -90.0, 0.0)°  속도 5 °/s
홈 포즈로 돌아왔습니다.
```

> 참고: 위 숫자는 연습 파일 기준이다. 실습 1에서 실습실 파일을 받았다면 목표 좌표와 Z 숫자가 다르게 나온다.

### 거부 확인 표

연습 robot.json 기준 숫자다. 실습실 robot.json(예: 작업 범위 Z 38~220 mm, 최저 허용 높이 38 mm, 속도 상한 20 mm/s)이면 같은 검사가 걸리지만 숫자가 다르다. 출력 마지막 줄의 한계 숫자가 우리 robot.json 값과 같은지 본다.

| 바꾼 값 | 걸리는 검사 | 출력 마지막 줄 |
|---|---|---|
| CLEARANCE_MM = 500.0 | 작업 범위 | 안전 검사: Z 542.3 mm가 작업 범위 30~400 mm 밖입니다. |
| CLEARANCE_MM = -20.0 | 최저 허용 높이 | 안전 검사: Z 22.3 mm가 최저 허용 높이 30 mm보다 낮습니다. |
| SPEED_MM_S = 300.0 | 속도 상한 | 안전 검사: 속도 300 mm/s가 0보다 크고 상한 100 mm/s 이하여야 합니다. |

### 장면 과제: CLEARANCE_MM 한계

로봇은 움직이지 않는다. 연습 로봇(`python 3_move_above.py`, `real` 없이)으로만 확인한다.

1. 우리 조 `base_target.json`의 `z_mm`, `robot.json`의 `z_min_mm`와 `workspace_mm`의 Z 범위를 읽는다. robot.json이 아직 연습 파일이면 연습 값으로 푼다.
2. 실행하기 전에 계산한다.
   - 최대 CLEARANCE_MM = Z 상한 − `z_mm`
   - 최소 CLEARANCE_MM = (`z_min_mm`(최저 허용 높이)와 작업 범위 Z 하한 중 큰 값) − `z_mm`
3. `3_move_above.py` 맨 위 CLEARANCE_MM에 넣어 실행해 본다. 끝나면 CLEARANCE_MM을 100.0으로 되돌린다.
   - 최대값: 소수점 아래를 버린 값을 넣어 통과하는지 본다. 그 값에 1을 더하면 거부되는지 본다.
   - 최소값: 소수점 아래를 올린 값(−12.3이면 −12처럼 수직선에서 오른쪽 정수)을 넣어 통과하는지 본다. 그 값에서 1을 빼면 거부되는지 본다.

계산한 최대값과 최소값, 통과하는 값과 거부되는 값은 강사 확인에서 말로 답한다.

> 참고: 연습 값(`z_mm` 42.3, Z 범위 30~400 mm, 최저 허용 높이 30 mm)이면 최대는 357.7 mm, 최소는 −12.3 mm다. 우리 조 값은 다르다.

### 도전 (5분)

`3_move_above.py` 맨 위 SPEED_MM_S를 robot.json의 속도 상한과 같은 값으로 바꿔 통과하는지 본다. 상한보다 0.1 mm/s 큰 값에서 거부되는지도 본다. 연습 로봇으로만 하고, 확인한 뒤 20.0으로 되돌린다.

## 실습 4. 물체 자리를 바꿔 5회 오차 측정 (14:40–15:45)

목표: 끝단이 물체 중심에서 X, Y로 얼마나 벗어났는지 자로 5번 잰다.

시간: 필수 40분 / 전체 50분. 14:40–15:45 중 15분은 쉬는 시간이다.

| 순서 | 파일 | 난이도 | 빈칸 | 실행 전에 말해 볼 것 | 실행 뒤 볼 것 | 분 |
|---|---|---|---|---|---|---|
| 1 | `t12_unlink_old.py` | 3 | 지난 결과 파일 지우기 | 실행 뒤 남은 결과 파일이 있나? | 남은 결과 파일이 있으면 3_move_above.py는 어느 회의 값으로 움직이나? | 3 |
| 2 | `t13_distance.py` | 3 | √(ΔX² + ΔY²) | 가장 큰 거리는 몇 mm인가? | 가장 큰 거리가 나온 회는 몇 회이고, ΔX와 ΔY 중 어느 쪽이 더 컸나? | 3 |
| 3 | `t14_worst_trial.py` | 4 | 가장 큰 거리의 회 번호 | 가장 큰 회 번호는? | 가장 큰 회와 나머지 4회 최대는 몇 mm 차이인가. 실습 5 원인 표의 어느 줄을 의심하나? | 4 |
| 4 | 5회 측정 (회마다 4분) | — | 이동 전에 출력되는 목표 줄을 먼저 보고, 검사 통과 후, 비상정지 옆 사람 확인 후에만 `3_move_above.py real` | 회마다 이동 전에 출력되는 목표 X, Y를 조원과 함께 읽는다 | 거리가 가장 큰 회의 물체 자리는 작업 범위 가운데인가 가장자리인가? | 20 |
| 5 | 장면 과제 | — | 아래 「장면 과제: 작업 범위 가장자리까지 남은 거리」 | — | — | 7 |
| 6 | 강사 확인 | — | 질문 1개에 답하기 | — | — | 3 |

> 참고: 4번에서 로봇이 움직이는 동안 나머지 조원은 지난 회의 ΔX, ΔY로 거리를 손으로 계산해 본다. 거리 식은 `t13_distance.py`와 같고, `python submit.py`가 5회 거리를 계산해 보여 준다.

예제 코드: `3_move_above.py`, `2_to_base.py` (D5의 `1_capture_scene.py`, `2_pick_target.py`를 다시 쓴다. 연습: D5 `0_make_sample.py`, `2_pick_target.py sample` 다음 `2_to_base.py sample`)

### 주요 함수와 역할

- `main()` (D5 1_capture_scene.py): 물체 자리를 바꾼 장면을 새로 찍는다.
- `main()` (D5 2_pick_target.py): 새 장면에서 목표 물체를 찾아 target.json을 만든다.
- `main()` (2_to_base.py): 새 target.json을 베이스 좌표로 바꿔 base_target.json을 만든다.
- `main()` (3_move_above.py): 새 base_target.json의 물체 위 띄우는 높이로 끝단을 보낸다.

### 순서

1. 물체 윗면 중심에 + 표시를 붙인다.

2. 물체 자리와 각도를 바꾸고 D5 1_capture_scene.py, 2_pick_target.py와 D6 2_to_base.py를 다시 실행한 뒤 물체 위로 보낸다. 자리는 작업 범위 가운데와 가장자리를 섞는다. 도착하면 목표 X, Y가 `captures/move_log.csv`에 한 줄 덧붙는다. 다 잰 뒤 Enter를 누르면 로봇이 홈 포즈로 돌아오고, 돌아온 뒤에 다음 회의 D5 촬영을 한다(사진은 홈 포즈에서 찍는다).

```bash
cd ../D5
python 1_capture_scene.py
python 2_pick_target.py
cd ../D6
python 2_to_base.py
python 3_move_above.py real
```

3. 끝단이 멈추면 바로 위에서 내려다보고, 끝단 바로 아래와 + 사이를 잰다. 다 잴 때까지 Enter를 누르지 않는다(누르면 홈 포즈로 돌아간다). ΔX = 끝단 위치 − 물체 중심이고, 부호는 작업대의 베이스 +X, +Y 화살표 기준이다. 잰 값은 회마다 `submit.py` 맨 위 `ERROR_DX_MM`, `ERROR_DY_MM`의 해당 자리에 숫자로 넣는다.

> 참고: 2단계 통과 기준(5회 모두 거리가 몇 mm 이내여야 하는지)은 강사가 칠판에 적는다. 그 값(mm)을 `submit.py`의 `PASS_LIMIT_MM`에 넣는다.

> 참고: 로봇을 기다리는 동안 연습 장면으로 `python 2_to_base.py sample`을 실행해 볼 수 있다. D5의 연습 target.json(`code/D5/captures/sample/target.json`)을 읽고, 조 파일이 실습실 값이어도 결과를 항상 practice true로 만든다. `base_log.csv`에도 practice true 줄로 쌓여 `submit.py`가 세지 않고, `3_move_above.py real`은 그 `base_target.json`을 거부한다. 다만 `base_target.json` 파일 자체는 덮어쓰므로, 로봇을 움직이기 전에 실제 target.json으로 `python 2_to_base.py`를 다시 실행한다.

### 실행 결과

연습 장면 0~4번의 베이스 좌표:

```text
0  u 427.7  v 326.8  →  X 535.5  Y   98.0  Z  42.3 mm
1  u 215.1  v 659.7  →  X 382.1  Y  195.4  Z  44.1 mm
2  u 647.8  v 690.6  →  X 365.2  Y   -3.7  Z  26.3 mm
3  u 909.0  v 191.1  →  X 602.5  Y -127.8  Z  25.8 mm
4  u 422.5  v 230.1  →  X 579.5  Y   99.9  Z  44.6 mm
```

### 저장되는 파일

회마다 `captures/move_log.csv`에 목표 X, Y, Z가 남는다. 자로 잰 ΔX, ΔY와 통과 기준은 `submit.py` 변수에 넣는다. `python submit.py`가 회별 거리 √(ΔX² + ΔY²)와 5회 평균, 최대 거리를 계산해 보여 준다.

### 장면 과제: 작업 범위 가장자리까지 남은 거리

로봇은 필요 없다. 각 회의 목표 X, Y는 `captures/move_log.csv`에 남는다. 이동 전에는 `base_target.json`의 `x_mm`, `y_mm`이고, 이 파일은 회마다 새 값으로 바뀐다.

1. 회마다 X와 Y가 작업 범위 네 가장자리(X 하한·상한, Y 하한·상한)까지 몇 mm 남았는지 계산해, 가장 작은 값을 구한다. 작업 범위는 robot.json의 `workspace_mm`이고, 연습 값은 X 250~750 mm, Y −350~350 mm다.
2. 남은 거리가 가장 작은 회를 고르고, 그 회의 거리가 다른 회보다 큰지 본다.

`python submit.py`의 「가장자리까지」 열이 같은 값을 보여 준다. 손으로 구한 값과 맞춰 보고, 작업 범위 가장자리에 가장 가까운 회는 강사 확인에서 말한다.

### 도전 (10분)

`t13_distance.py`를 복사해 dx, dy를 우리 조 5회 ΔX, ΔY로 바꾸고, `t14_worst_trial.py`를 복사해 dist를 그 결과로 바꾼다. 실행 전에 가장 큰 회가 몇 번일지 조원에게 말로 예상하고, `python submit.py`가 보여 주는 거리와 같은지 확인한다. 원본 t파일은 고치지 않는다.

## 실습 5. 오차 원인 정리하고 결과 보고 (16:00–17:20)

목표: 5회 결과에서 오차의 방향과 크기를 보고 원인을 추정한다. 오늘은 T_base_cam을 다시 만들지 않는다(홈 포즈를 바꾸지 않는다).

시간: 필수 55분 / 전체 65분. 16:00–17:20 중 15분은 쉬는 시간이다.

| 순서 | 파일 | 난이도 | 빈칸 | 실행 전에 말해 볼 것 | 실행 뒤 볼 것 | 분 |
|---|---|---|---|---|---|---|
| 1 | `t15_mean_error.py` | 4 | ΔX 부호가 5회 모두 같은지 | ΔX 부호가 모두 같은가? | ΔX 평균 +4.8, ΔY 평균 +0.1이고 부호가 모두 같다. 원인 표의 어느 줄에 가까운가? | 5 |
| 2 | 평균·최대 | — | `python submit.py`가 보여 주는 5회 평균, 최대 거리 | — | — | 8 |
| 3 | 장면 과제 | — | 아래 「장면 과제: 원인 줄 고르고 근거 말하기」 | — | — | 15 |
| 4 | 조 파일 4개와 D5 `target.json`을 조원 모두의 `code/D6`, `code/D5`에 같은 값으로 맞추고 `2_to_base.py` 다시 실행 (로봇은 움직이지 않는다) | — | 빈칸 없음 | 조원 모두 같은 베이스 좌표가 나오나? | 베이스 좌표가 실습 4 마지막 회와 다르면 어느 파일 값이 달라졌나? | 10 |
| 5 | 결과 보고 | — | 활동 A1 발표를 말로 준비 | — | — | 14 |
| 6 | 강사 확인 | — | 질문 1개에 답하기 | — | — | 3 |

예제 코드: 없음. `python submit.py`의 5회 표로 계산한다.

### 순서

1. 5회 ΔX, ΔY 평균과 가장 큰 거리를 구한다. `python submit.py`가 같은 값을 보여 주니 맞춰 본다.

2. 아래 원인 표에서 맞는 줄을 고른다.

3. 좌표 담당이 실습 1~4에서 쓴 조 파일 4개와 D5 `target.json`을 조원 모두에게 같은 값으로 맞춘다(조 파일은 code/D6에, target.json은 code/D5에). robot.json의 홈 포즈도 같아야 한다. D7부터 이 파일과 robot_io.py를 그대로 쓴다.

4. 조원 모두 `2_to_base.py`를 한 번 실행한다. 「연습 파일로 계산합니다」 줄이 나오지 않는지, 베이스 좌표가 실습 4 마지막 회와 같은지 본다. `python submit.py`가 `captures/base_log.csv` 마지막 줄과 마지막 이동 목표를 비교해 보여 준다. 로봇은 움직이지 않는다.

5. 결과 보고를 말로 준비한다. 활동 A1에서 1분 발표한다.

### 원인 표와 조 파일

| 5회 결과에서 보이는 것 | 의심할 곳 |
|---|---|
| 모든 회가 같은 방향으로 비슷하게 벗어난다 | extrinsic 이동 성분 t |
| 자리마다 벗어나는 방향과 크기가 다르다 | extrinsic 회전 R, 내부 파라미터 |
| 한 회만 크게 벗어난다 | 1단계 검출 (그 회의 captures/target.png) |
| 끝단이 +와 반대쪽으로 간다 | 축 방향, 행렬 방향 |

| 조 파일 | 어디서 |
|---|---|
| intrinsics.json | 1_save_intrinsics.py |
| T_tool_cam.json | 강사에게 실습 1에서 받음(손-눈 보정 결과) |
| T_base_cam.json | 1_save_home.py (홈 포즈 @ T_tool_cam) |
| robot.json | 강사에게 실습 1에서 받음. 홈 포즈 칸은 1_save_home.py가 채운다. 다시 받으면 홈 포즈가 지워지니 `1_save_home.py real`을 다시 실행한다 |

네 파일의 practice가 false인지, robot.json에 홈 포즈가 있는지는 `python submit.py`가 본다.

> 참고: 모든 회가 같은 방향으로 벗어나면 T_tool_cam이 홈 포즈 주변 자세로 구한 값인지도 본다. 다른 자세 주변에서 구한 값을 쓰면 3.6~5.9 mm 어긋난 사례가 있다.

### 장면 과제: 원인 줄 고르고 근거 말하기

로봇은 필요 없다. 실습 4의 우리 조 5회 결과(`python submit.py`의 표)로 푼다.

1. 위 원인 표에서 맞는 줄을 고른다.
2. 근거 숫자를 2개 찾는다. 예: 5회 중 몇 회에서 ΔX가 같은 부호인가, ΔX 평균과 ΔY 평균은 얼마인가.
3. 그 원인이 맞다면 다음에 어느 파일의 어느 값을 확인할지 한 줄로 정한다.

고른 원인, 근거 숫자, 다음에 확인할 것은 강사 확인에서 말로 답한다.

### 도전 (10분)

가장 큰 거리가 나온 회의 `../D5/captures/target.png`를 열어 그 회에서 검출이 어떻게 틀렸는지 한 줄로 말한다. D5에서 정리한 실패 이름이 있으면 그 이름을 붙인다. 남는 시간에 활동 A1의 1분 발표를 한 번 연습한다.

## 활동 A1. 조별 오차 발표 (17:20–17:40)

조별로 1분씩 발표한다. 평균 오차와 최대 오차, 고른 원인과 근거, D7 모션 담당이 알아야 할 점을 말한다.

## 생각해보기

1. `3_move_above.py`는 물체 윗면이 아니라 물체 위 CLEARANCE_MM 높이에서 멈춘다. 첫 이동에서 내려가지 않고 위에서 멈추게 하는 이유는 무엇일까?
2. `0_make_sample.py`가 만든 연습 파일로 계산한 base_target.json으로는 `python 3_move_above.py real`이 거부된다. 이 검사가 없으면 어떤 일이 생길 수 있을까?
3. T_base_cam.json의 이동 성분이 mm가 아니라 m 단위로 들어 있으면 `load_extrinsic()`이 멈춘다. 이 검사가 없으면 베이스 좌표는 어떻게 될까?
4. 홈 포즈가 아닌 자세에서 사진을 찍고 홈 포즈의 T_base_cam을 그대로 쓰면 베이스 좌표는 어떻게 될까? `3_move_above.py`는 이를 어떻게 막을까?

## 잘 안 될 때

| 증상 | 확인할 것 |
|---|---|
| NameError: name '____' is not defined | 빈칸을 아직 채우지 않았다. 카메라 좌표 뒤에 나면 빈칸 2 |
| ../D5/target.json이 없습니다 | D5 2_pick_target.py를 먼저 실행한다. 연습이면 `python 2_to_base.py sample`로 실행하고, D5에서 `python 2_pick_target.py sample`을 먼저 실행한다 |
| intrinsics.json이 없습니다 | 0_make_sample.py 또는 1_save_intrinsics.py를 실행한다 |
| T_base_cam.json이 없습니다 | `python 1_save_home.py`를 실행한다(연습이면 0_make_sample.py 다음에, 실습실이면 `real`) |
| 끝단이 수직에서 …° 기울어 있습니다 | 강사가 펜던트로 rx 180, ry 0에 맞춘 뒤 `1_save_home.py`를 다시 실행한다 |
| T_tool_cam의 이동 성분이 모두 10보다 작습니다 | T_tool_cam.json이 m 단위다. 강사에게 mm 단위 파일을 받고 `1_save_home.py real`을 다시 실행한다 |
| T_base_cam의 이동 성분이 모두 10보다 작습니다 | 손으로 고친 T_base_cam.json이 m 단위다. 손으로 고치지 말고 `1_save_home.py`로 다시 만든다 |
| T_base_cam의 방향 R(왼쪽 위 3×3)이 회전 행렬이 아닙니다 | T_tool_cam.json 값이 맞는지 확인하고 `1_save_home.py`로 다시 만든다 |
| robot.json의 …가 비어 있거나 숫자가 아닙니다 | 강사에게 실습실 robot.json을 받는다 |
| base_target.json을 연습 파일로 계산했습니다 | 실습실 intrinsics.json과 `1_save_home.py real`이 만든 T_base_cam.json으로 2_to_base.py를 다시 실행한다 |
| 안전 검사: … 작업 범위 … 밖입니다 | 물체를 작업 범위 안쪽으로 옮긴다 |
| 안전 검사: 비상정지가 눌려 있습니다 | 주변을 확인하고 강사와 함께 비상정지를 푼다 |
| robot.json이 연습 파일입니다 / T_tool_cam.json이 연습 파일입니다 | 강사에게 실습실 파일을 받는다(실습 1 순서 1) |
| robot.json에 홈 포즈가 없습니다 | 실습 1의 `python 1_save_home.py`(실습실이면 `real`)로 홈 포즈를 저장한다 |
| 로봇이 홈 포즈가 아니었습니다 | 로봇을 홈 포즈로 돌려놓았다. D5 촬영부터 다시 한다 |
| 끝단 Z …가 최저 허용 높이보다 낮아 홈으로 가지 않습니다 | 강사가 펜던트로 끝단을 올린다 |
| 펜던트에서 브리지 스크립트를 실행하세요 / 브리지 스크립트가 접속하지 않았습니다 | 강사가 펜던트에 넣어 둔 스크립트를 실행한다. 스크립트의 PC_IP가 이 PC인지 확인한다 |
| 로봇 연결 실패: …가 응답하지 않습니다 / 연결을 거부했습니다 | robot.json의 ip가 맞는지, 이 PC가 로봇과 같은 네트워크에 연결돼 있는지 강사에게 확인한다 |
| 이 PC의 포트 12345를 쓸 수 없습니다 | 앞서 실행한 python 창(3_move_above.py 등)을 닫고 다시 실행한다 |
| 모드는 소문자 real만 쓴다 | `3_move_above.py`에 `real` 말고 다른 인자를 줬다. 연습은 인자 없이, 실습실은 `real`(소문자)로 실행한다 |
| code/D6 폴더에서 실행하세요 | `submit.py`를 다른 폴더에서 실행했다. `cd code/D6` 다음에 다시 실행한다 |
| submit.py에 「base_log.csv에 실습실 값으로 계산한 세 줄 이상」이 없음으로 나온다 | 연습 파일로 계산한 줄은 세지 않는다. 실습실 intrinsics.json, T_base_cam.json으로 `2_to_base.py`를 실행한 줄이 세 줄 필요하다 |
| t12를 실행하면 captures 폴더가 생긴다 | 정상이다. `2_to_base.py`, `3_move_above.py`도 제출 파일을 이 폴더에 쓴다. t12는 연습용 파일을 한 개 쓰고 지운다 |

## 마무리

오늘은 target.json의 픽셀과 depth를 카메라 좌표로, 다시 T_base_cam으로 로봇 베이스 좌표로 바꿔 base_target.json을 만들었다. T_base_cam은 홈 포즈에서 `1_save_home.py`로 만들었다. 연습 로봇으로 안전 검사를 확인한 뒤 실습실 로봇을 물체 위 띄우는 높이로 보내 5회 오차를 쟀고, 이동이 끝날 때마다 홈 포즈로 돌아왔다. D7부터는 조 파일 4개(intrinsics.json, T_tool_cam.json, T_base_cam.json, robot.json)와 robot_io.py를 그대로 쓴다.
