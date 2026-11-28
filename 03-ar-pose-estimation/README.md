# 03. 3D AR Pose Estimation — PnP 카메라 포즈 추정 및 3D→2D AR 오버레이

- **수행 시기(YYYY.MM)**: 2024.04
- **출처/맥락**: 서울과학기술대학교 3학년 1학기 `컴퓨터비전` 실습 과제 (HW4 · 기존 단독 레포 `What-s-the-chessboard-saying-` 정제 통합본)
- **한 줄 요약**: [02-camera-calibration](../02-camera-calibration/README.md)에서 구한 내부 파라미터 $K$와 `cv.solvePnP()`를 이용해 체스보드 대비 카메라의 6-DoF 3D 포즈$(\mathbf{R}, \mathbf{t})$를 추정하고, 체스보드 평면 위에 입체 3D `"Hi"` 와이어프레임을 실시간 AR 투영하는 OpenCV 구현
- **기술 스택**: Python 3, OpenCV (`opencv-python`), NumPy
- **주요 구조 및 실행 방법**: `pose_estimation_chessboard.py`, `assets/`. CLI 인자(`--video`, `--image`, `--no-gui`) 및 문법 검증 완료; 실시간 체스보드 영상 재실행은 사용자 촬영 영상 입력 필요

---

## 핵심 이론 쉽게 이해하기 (Why & How)

### 1. Perspective-n-Point (PnP) 문제와 6-DoF 포즈 복원
카메라 내부 행렬 $K$와 왜곡 계수를 이미 알고 있을 때([02-camera-calibration](../02-camera-calibration/README.md) 결과), 3D 좌표를 아는 $n$개의 체스보드 코너 점들과 현재 프레임에서 검출된 2D 픽셀 좌표 쌍을 `cv.solvePnP()`에 넣으면 **현재 카메라가 체스보드를 어느 각도(회전 벡터 `rvec`)와 거리(이동 벡터 `tvec`)에서 바라보고 있는지** 역산할 수 있습니다.

### 2. 로드리게스 변환과 월드 좌표계 기준 카메라 위치 계산
- `cv.Rodrigues(rvec)`로 3차원 회전 벡터를 $3\times 3$ 회전 행렬 $\mathbf{R}$로 변환합니다.
- 월드(체스보드) 좌표계에서의 카메라 3D 위치 $\mathbf{p}$는 다음과 같이 계산되어 화면 좌상단(`XYZ: [...]`)에 실시간 표시됩니다:
  $$\mathbf{p} = -\mathbf{R}^\top \mathbf{t}$$

### 3. 3D 가상 물체(`"Hi"`)의 2D 이미지 평면 투영
체스보드 격자 좌표($Z=0$ 바닥면, $Z=-\text{cellsize}$ 상단면) 위에 글자 **`H`**, **`i`(점)**, **`i`(기둥)** 3개 다각형 기둥의 3D 꼭짓점을 정의한 뒤 `cv.projectPoints()`로 현재 카메라 시점의 2D 픽셀 좌표에 투영합니다. 바닥면(파랑)·상단면(빨강)·수직 기둥(초록)을 선분으로 연결하면 카메라가 움직여도 체스보드에 단단히 고정된 3D 증강현실(AR) 오버레이가 완성됩니다.

---

## 이론-코드 매핑

| 핵심 개념 | 구현 위치 (`pose_estimation_chessboard.py`) | 설명 |
| :--- | :--- | :--- |
| 3D `"Hi"` 기하 모델 정의 | `build_hi_wireframes()` | 체스보드 셀 단위(`0.029 m`)로 `H`·`i` 점·`i` 기둥의 하단($Z=0$)/상단($Z=-1$) 꼭짓점 생성 |
| 체스보드 검출 및 6-DoF 포즈 추정 | `draw_ar_overlay()` (`cv.findChessboardCorners`, `cv.solvePnP`) | 프레임별 `rvec`, `tvec` 실시간 추정 |
| 3D→2D AR 와이어프레임 렌더링 | `cv.projectPoints`, `cv.polylines`, `cv.line` | 파란 밑면, 빨간 윗면, 초록 수직선으로 입체 문자 투영 |
| 카메라 3D 위치 표시 | `cv.Rodrigues`, `-R.T @ tvec` | 체스보드 기준 카메라 `XYZ` 좌표(m 단위) 오버레이 |

---

## 실행 결과 (`./assets/` — 4개 시점 실측 AR 오버레이)

카메라 시점과 각도를 바꾸어도 3D `"Hi"` 와이어프레임이 체스보드 평면 위에 일관되게 고정되며, 좌상단에 실시간 추정 카메라 위치 `XYZ`가 갱신됩니다.

| 시점 1 (`XYZ: [0.148, 0.194, -0.313]`) | 시점 2 (`XYZ: [-0.015, 0.060, -0.232]`) |
| :---: | :---: |
| ![AR View 1](./assets/ar_hi_view1.png) | ![AR View 2](./assets/ar_hi_view2.png) |

| 시점 3 (`XYZ: [0.132, 0.096, -0.236]`) | 시점 4 (`XYZ: [0.178, 0.133, -0.247]`) |
| :---: | :---: |
| ![AR View 3](./assets/ar_hi_view3.png) | ![AR View 4](./assets/ar_hi_view4.png) |

---

## 직접 실행해보기 (Quick Start)

```bash
# 1. 체스보드 영상 위 실시간 3D "Hi" AR 포즈 추정 (Space: 일시정지, ESC: 종료)
python3 pose_estimation_chessboard.py \
  --video path/to/chessboard.mp4 \
  --board-cols 8 --board-rows 6 --cell-size 0.029

# 2. 단일 체스보드 이미지 헤드리스 AR 투영
python3 pose_estimation_chessboard.py \
  --image path/to/chessboard_frame.png \
  --output outputs/ar_pose_output.png \
  --no-gui
```

> **확장 아이디어**: `build_hi_wireframes()`의 꼭짓점 배열만 교체하면 원하는 영문자·숫자·3D 폴리곤을 체스보드 위에 바로 투영할 수 있습니다.
