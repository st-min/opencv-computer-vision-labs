# 02. Camera Calibration & Distortion Correction — 핀홀 카메라 모델과 렌즈 왜곡 보정

- **수행 시기(YYYY.MM)**: 2024.04
- **출처/맥락**: 서울과학기술대학교 3학년 1학기 `컴퓨터비전` 실습 과제 (HW3 · 기존 단독 레포 `Look-the-world-straight-in-the-eye` 정제 통합본)
- **한 줄 요약**: 다양한 각도에서 촬영한 체스보드 영상에서 2D 코너를 검출해 핀홀 카메라 내부 행렬 $K$와 렌즈 왜곡 계수를 추정하고, `initUndistortRectifyMap`/`remap`으로 기하학적 렌즈 왜곡을 실시간 보정하는 OpenCV 도구
- **기술 스택**: Python 3, OpenCV (`opencv-python`), NumPy
- **주요 구조 및 실행 방법**: `camera_calibration.py`, `distortion_correction.py`, `assets/`. CLI 인자(`--video`, `--image`, `--no-gui`) 및 문법 검증 완료; 실시간 체스보드 영상 재실행은 사용자 촬영 영상 입력 필요

---

## 핵심 이론 쉽게 이해하기 (Why & How)

### 1. 핀홀 카메라 투영 모델과 내부 행렬 $K$
3차원 공간 점 $(X, Y, Z)$가 카메라 이미지 평면의 픽셀 좌표 $(u, v)$로 투영되는 과정은 내부 행렬 $K$와 외부 파라미터 $[\mathbf{R}\mid \mathbf{t}]$의 곱으로 모델링됩니다:

$$s \begin{bmatrix} u \\ v \\ 1 \end{bmatrix} = \underbrace{\begin{bmatrix} f_x & 0 & c_x \\ 0 & f_y & c_y \\ 0 & 0 & 1 \end{bmatrix}}_{K} \begin{bmatrix} \mathbf{R} & \mathbf{t} \end{bmatrix} \begin{bmatrix} X \\ Y \\ Z \\ 1 \end{bmatrix}$$

- **$f_x, f_y$**: 픽셀 단위의 초점거리(Focal Length)
- **$c_x, c_y$**: 광축이 이미지 센서와 만나는 주점(Principal Point)

### 2. 렌즈 왜곡 모델 (방사 왜곡 & 접선 왜곡)
실제 카메라 렌즈는 이상적인 핀홀과 달리 가장자리 직선이 휘어지는 **방사 왜곡($k_1, k_2, k_3$)**과 렌즈-센서 평행 오차에 의한 **접선 왜곡($p_1, p_2$)**을 발생시킵니다.
- 격자 크기(`0.029 m`)를 정확히 아는 $8\times 6$ 체스보드를 여러 시점에서 촬영한 뒤, `cv.findChessboardCorners()`로 찾은 2D 코너와 3D 격자 좌표를 `cv.calibrateCamera()`에 입력하면 재투영 오차(RMS)를 최소화하는 $K$와 왜곡 계수 $(k_1, k_2, p_1, p_2, k_3)$를 추정합니다.
- 보정 단계에서는 `cv.initUndistortRectifyMap()`으로 픽셀 역매핑 테이블을 1회 생성하고 매 프레임 `cv.remap()`으로 빠르게 왜곡을 펴줍니다.

---

## 이론-코드 매핑

| 핵심 개념 | 구현 파일 · 함수 | 설명 |
| :--- | :--- | :--- |
| 대화형 체스보드 프레임 선별 | `camera_calibration.py` (`select_img_from_video`) | `Space`(코너 프리뷰) → `Enter`(프레임 채택) → `ESC`(계산 시작), `--select-all` 헤드리스 지원 |
| 내부 행렬 $K$ 및 왜곡 계수 추정 | `camera_calibration.py` (`calib_camera_from_chessboard`) | 3D 평면 좌표(`Z=0`)와 2D 코너 대응 후 `cv.calibrateCamera()` 수행 |
| 실시간/정지 영상 렌즈 왜곡 보정 | `distortion_correction.py` (`run_video_rectification`, `rectify_image`) | `initUndistortRectifyMap` + `remap`, 영상 재생 중 `Tab` 키로 Original/Rectified 즉시 전환 |

---

## 실행 결과 (`./assets/`)

### 1. 체스보드 코너 검출 및 캘리브레이션 실측 출력 (24프레임, `RMS = 0.7788`)

![Chessboard Corner Detection](./assets/calib_corners.png)

![Calibration Console Output](./assets/calib_console_output.png)

### 2. 렌즈 왜곡 보정 전후 비교 (`Tab` 전환)

| 보정 전 (`Original`) | 보정 후 (`Rectified`) |
| :---: | :---: |
| ![Distortion Original](./assets/distortion_original.png) | ![Distortion Rectified](./assets/distortion_rectified.png) |

> 보정 후(`Rectified`) 프레임 상단의 검은 곡선 테두리는 방사 왜곡을 역보정하면서 바깥쪽으로 당겨진 기하 보정 흔적이며, 체스보드 외곽 직선이 바르게 정렬됩니다.

---

## 직접 실행해보기 (Quick Start)

```bash
# 1. 체스보드 영상으로 카메라 캘리브레이션 수행 (대화형: Space 확인 / Enter 선택 / ESC 완료)
python3 camera_calibration.py --video path/to/chessboard.mp4 --board-cols 8 --board-rows 6 --cell-size 0.029

# 2. 캘리브레이션 결과를 활용한 실시간 영상 왜곡 보정 (Tab: 원본/보정 토글, Space: 일시정지, ESC: 종료)
python3 distortion_correction.py --video path/to/chessboard.mp4

# 3. 단일 정지 이미지 헤드리스 왜곡 보정
python3 distortion_correction.py --image path/to/frame.png --output outputs/rectified.png --no-gui
```

> **주의**: 본인 카메라의 체스보드 규격에 맞게 `--board-cols`, `--board-rows`(내부 코너 개수)와 `--cell-size`(한 칸 변 길이, 단위 m)를 조정하고, 추정된 `K`와 `dist_coeff`를 `distortion_correction.py`의 `DEFAULT_K`, `DEFAULT_DIST_COEFF`에 반영해 사용합니다.
