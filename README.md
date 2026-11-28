# OpenCV Computer Vision Labs (`opencv-computer-vision-labs`)

- **수행 시기(YYYY.MM)**: 2024.03 ~ 2024.04
- **출처/맥락**: 서울과학기술대학교 3학년 1학기(`2024 1학기`) `컴퓨터비전` 단독 전공 실습 프로젝트 3종 통합 포트폴리오 *(기존 개별 레포 `Photo-to-Cartoon`, `Look-the-world-straight-in-the-eye`, `What-s-the-chessboard-saying-`을 단일 구조로 통폐합·정제)*
- **한 줄 요약**: 2D 에지 보존 카툰 렌더링(양방향 필터·적응형 엣지 마스킹), 핀홀 카메라 내부 파라미터($K$) 추정 및 렌즈 왜곡 보정, PnP 기반 3D→2D AR 포즈 추정을 단계적으로 구현한 OpenCV/Python 컴퓨터비전 실습 모음
- **기술 스택**: Python 3, OpenCV (`opencv-python`), NumPy
- **주요 구조 및 실행 방법**: `01-photo-to-cartoon/`, `02-camera-calibration/`, `03-ar-pose-estimation/`, 공통 `requirements.txt`. `pip install -r requirements.txt` 후 각 하위 폴더의 `README.md` 내 **직접 실행해보기 (Quick Start)** 참조 *(01번 `--no-gui` 헤드리스 실행은 동봉 COCO 샘플로 로컬 검증 완료; 02·03번 실시간 체스보드 영상/GUI 실행은 사용자 영상 입력 필요)*

---

## 프로젝트 비교 인덱스 (3-Stage Vision Pipeline)

컴퓨터비전의 핵심 기초 흐름인 **2D 이미지 필터링 → 카메라 기하학 보정 → 3D 공간 포즈 복원(AR)** 순서로 3개 프로젝트를 구성했습니다.

| # | 프로젝트 | 핵심 이론 | 주요 OpenCV API | 대표 결과 / 검증 상태 | 바로가기 |
| :-: | :--- | :--- | :--- | :--- | :---: |
| **01** | **Photo-to-Cartoon** | 에지 보존 평활화(양방향 필터) + 국소 적응형 윤곽선 마스킹 | `medianBlur`, `adaptiveThreshold`, `bilateralFilter`, `bitwise_and` | 동봉 COCO 샘플 **로컬 실행 검증 완료** + 필름 사진 Good/Bad Case 비교 | [01-photo-to-cartoon](01-photo-to-cartoon/README.md) |
| **02** | **Camera Calibration & Undistortion** | 핀홀 카메라 모델, 내부 행렬 $K$, 방사·접선 렌즈 왜곡 추정 및 보정 | `findChessboardCorners`, `calibrateCamera`, `initUndistortRectifyMap`, `remap` | 24프레임 실측 `RMS = 0.7788`, 보정 전후 비교 *(CLI/문법 검증 완료; 영상 재실행은 입력 영상 필요)* | [02-camera-calibration](02-camera-calibration/README.md) |
| **03** | **3D AR Pose Estimation** | Perspective-n-Point(PnP) 외부 파라미터 $(\mathbf{R}, \mathbf{t})$ 복원 및 3D→2D 투영 | `solvePnP`, `projectPoints`, `Rodrigues`, `polylines` | 체스보드 위 3D `"Hi"` 와이어프레임 다각도 AR 오버레이 *(CLI/문법 검증 완료; 영상 재실행은 입력 영상 필요)* | [03-ar-pose-estimation](03-ar-pose-estimation/README.md) |

---

## 대표 실행 결과 프리뷰

| 01. 양방향 필터 카툰화 (Film Good Case) | 02. 체스보드 8×6 코너 검출 & 캘리브레이션 | 03. PnP 3D `"Hi"` AR 포즈 추정 |
| :---: | :---: | :---: |
| ![Photo-to-Cartoon](01-photo-to-cartoon/assets/film_good_cartoon.jpg) | ![Camera Calibration](02-camera-calibration/assets/calib_corners.png) | ![3D AR Pose Estimation](03-ar-pose-estimation/assets/ar_hi_view1.png) |

---

## 빠른 시작 (Quick Start)

```bash
# 1. 의존성 설치
pip install -r requirements.txt

# 2. [01] 동봉 샘플로 카툰 변환 즉시 체험 (헤드리스 — 로컬 실행 검증 완료)
python3 01-photo-to-cartoon/photo_to_cartoon.py \
  --input 01-photo-to-cartoon/samples/sample_photo.jpg \
  --output 01-photo-to-cartoon/outputs/cartoon_output.jpg \
  --no-gui

# 3. [02] 체스보드 영상으로 카메라 캘리브레이션 및 왜곡 보정 (사용자 체스보드 영상 필요)
python3 02-camera-calibration/camera_calibration.py --video path/to/chessboard.mp4
python3 02-camera-calibration/distortion_correction.py --video path/to/chessboard.mp4

# 4. [03] 체스보드 위 3D "Hi" AR 포즈 추정 (사용자 체스보드 영상 필요)
python3 03-ar-pose-estimation/pose_estimation_chessboard.py --video path/to/chessboard.mp4
```

---

## 디렉터리 구조

```text
opencv-computer-vision-labs/
├── .gitignore
├── requirements.txt
├── README.md
├── 01-photo-to-cartoon/
│   ├── README.md
│   ├── photo_to_cartoon.py
│   ├── samples/sample_photo.jpg
│   └── assets/
├── 02-camera-calibration/
│   ├── README.md
│   ├── camera_calibration.py
│   ├── distortion_correction.py
│   └── assets/
└── 03-ar-pose-estimation/
    ├── README.md
    ├── pose_estimation_chessboard.py
    └── assets/
```
