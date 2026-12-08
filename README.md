# 비전AI 로봇실습 — 실습 코드

9일 동안 카메라로 물체를 찾고, 로봇 좌표로 바꾸고, 집어서 옮기는 과정을 만든다. D9에는 조마다 연속 시연을 한다.

| 날 | 폴더 | 오늘 하는 일 |
|---|---|---|
| D1 | [code/D1](code/D1/README.md) | 실습 장비 구성, 깊이 영상 읽기 |
| D2 | [code/D2](code/D2/README.md) | 바닥을 빼고 물체 찾기 |
| D3 | [code/D3](code/D3/README.md) | 라벨링 |
| D4 | [code/D4](code/D4/README.md) | 전이학습 |
| D5 | [code/D5](code/D5/README.md) | 1단계: 검출하고 목표 물체 고르기 |
| D6 | [code/D6](code/D6/README.md) | 2단계: 카메라 좌표를 로봇 좌표로 바꾸기 |
| D7 | [code/D7](code/D7/README.md) | 3단계: 모션 |
| D8 | [code/D8](code/D8/README.md) | 4단계: 그리퍼 통합 |
| D9 | [code/D9](code/D9/README.md) | 통합 시연 |

실습 안내는 각 날 폴더(code/D1~code/D9)의 README.md에 있다. 아침에 그날 README를 열고 위에서부터 따라 한다.

## 처음 한 번: 저장소 받기

D1 아침에 노트북마다 한 번 한다.

```bash
git clone https://github.com/nickjeong-michelo/vision-ai-robot-lab.git
cd vision-ai-robot-lab
```

## 매일 아침: 고친 내용 받기

강사가 README나 코드를 고치면 저장소에 올린다. 실습을 시작하기 전에 받는다. 내가 고친 파일(빈칸을 채운 파일)이 있으면 `git pull`이 「local changes would be overwritten」으로 멈춘다. 그래서 내 변경을 잠시 치워 두고 받은 뒤 되돌린다.

```bash
git stash
git pull
git stash pop
```

- `git stash pop`에서 충돌(conflict)이 나면 강사가 같은 파일을 고친 것이다. 고치지 말고 강사에게 말한다.
- 찍은 사진과 깊이(`captures/`), 학습한 모델(`*.pt`), 데이터셋(`dataset/`)은 `.gitignore`에 들어 있어 저장소에 올라가지 않는다. 조원에게 나눌 때는 강사 안내를 따른다.

## 큰 파일

- 사전학습 가중치(약 170 MB): D4에서 처음 학습할 때 torchvision이 인터넷에서 받는다.
- 예비 model.pt와 예비 라벨 데이터: D4 학습이 안 됐을 때 쓴다. 이 저장소의 Releases에서 받는다.

[확인 필요] 실습실 인터넷 연결, Releases에 올릴 예비 파일
