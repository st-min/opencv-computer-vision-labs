# 01. Photo-to-Cartoon — 양방향 필터 & 적응형 엣지 마스킹

- **수행 시기(YYYY.MM)**: 2024.03
- **출처/맥락**: 서울과학기술대학교 3학년 1학기 `컴퓨터비전` 실습 과제 (HW2 · 기존 단독 레포 `Photo-to-Cartoon` 정제 통합본)
- **한 줄 요약**: 양방향 필터(Bilateral Filter)의 에지 보존 색상 평활화와 국소 적응형 임계값(Adaptive Threshold) 윤곽선 마스크를 결합해 일반 사진과 필름 사진을 만화풍 스타일로 변환하는 OpenCV 파이프라인
- **기술 스택**: Python 3, OpenCV (`opencv-python`), NumPy
- **주요 구조 및 실행 방법**: `photo_to_cartoon.py`, `samples/sample_photo.jpg`, `assets/`. `python3 photo_to_cartoon.py --input samples/sample_photo.jpg --output outputs/cartoon.jpg --no-gui` **로컬 실행 검증 완료**

---

## 핵심 이론 쉽게 이해하기 (Why & How)

만화(Cartoon) 스타일 이미지의 핵심 특징은 **① 넓고 단순화된 색상 면**과 **② 또렷한 검은색 외곽선**의 대비입니다. 일반 가우시안 블러(`GaussianBlur`)만 적용하면 면은 부드러워지지만 물체의 경계선까지 함께 뭉개져 흐릿해집니다.

1. **윤곽선 마스크 추출 (`medianBlur` → `adaptiveThreshold`)**
   - 입력 이미지를 그레이스케일로 변환한 뒤 `cv.medianBlur(ksize=5)`로 필름 그레인·센서 점 잡음을 억제합니다.
   - 전역 고정 임계값 대신 `cv.adaptiveThreshold(..., ADAPTIVE_THRESH_MEAN_C, blockSize=9, C=9)`를 사용해 각 픽셀 주변 $9\times 9$ 평균 밝기보다 $C=9$ 이상 어두운 지점만 검은 선(`0`)으로 추출합니다.
2. **에지 보존 평활화 (`bilateralFilter`)**
   - 양방향 필터는 픽셀 간 **공간 거리($\sigma_s$)** 가중치와 **색상/밝기 차이($\sigma_r$)** 가중치를 동시에 곱합니다:
     $$I^{\text{filtered}}(x) = \frac{1}{W_p} \sum_{x_i \in \Omega} I(x_i)\, G_{\sigma_s}(\|x_i - x\|)\, G_{\sigma_r}(|I(x_i) - I(x)|)$$
   - 그 결과 색상이 비슷한 면 내부는 강하게 평활화되지만, 색 차이가 큰 경계선 너머는 섞이지 않아 선명한 컬러 영역이 유지됩니다.
3. **최종 합성 (`bitwise_and`)**
   - 평활화된 컬러 이미지에 이진 윤곽선 마스크를 `cv.bitwise_and(color, color, mask=edges)`로 씌워 만화풍 이미지를 완성합니다.

---

## 이론-코드 매핑

| 파이프라인 단계 | 구현 위치 (`photo_to_cartoon.py`) | 기본 파라미터 | 역할 |
| :--- | :--- | :---: | :--- |
| 그레이스케일 + 미디언 디노이징 | `cv.cvtColor`, `cv.medianBlur` | `blur_ksize=5` | 미세 잡음(필름 그레인 등) 제거 |
| 국소 적응형 윤곽선 검출 | `cv.adaptiveThreshold` | `block_size=9`, `c_value=9` | 조명 변화에 강인한 엣지 마스크 생성 |
| 에지 보존 컬러 평활화 | `cv.bilateralFilter` | `d=9`, `sigma=250` | 경계를 유지하며 색상 면 단순화 |
| 컬러 + 윤곽선 합성 | `cv.bitwise_and` | `mask=edges` | 최종 카툰 스타일 출력 및 저장 |

---

## 실행 결과 (`./assets/`)

### 1. 동봉 COCO 공개 샘플 실측 결과 (`--no-gui` 로컬 실행 검증)

| 원본 입력 (`./assets/sample_input.jpg`) | 카툰 변환 결과 (`./assets/sample_cartoon.jpg`) |
| :---: | :---: |
| ![Sample Original](./assets/sample_input.jpg) | ![Sample Cartoon](./assets/sample_cartoon.jpg) |

### 2. 필름 사진 Good Case vs Bad Case 한계 분석

> 촬영 장비: Canon QL17 G3 / Kodak Gold 200 필름 스캔본

| 구분 | 원본 (`Original`) | 카툰 변환 결과 (`Cartoon`) | 분석 및 관찰 |
| :---: | :---: | :---: | :--- |
| **Good Case** *(고대비·뚜렷한 구조)* | ![Film Good Original](./assets/film_good_original.jpg) | ![Film Good Cartoon](./assets/film_good_cartoon.jpg) | 노출이 고르고 건물·차량·간판 경계가 뚜렷해 필름 그레인이 자연스럽게 정리되고 선명한 카툰 효과가 나타남 |
| **Bad Case** *(저대비·완만한 그라데이션)* | ![Film Bad Original](./assets/film_bad_original.jpg) | ![Film Bad Cartoon](./assets/film_bad_cartoon.jpg) | 하늘·구름처럼 밝기 변화가 완만하거나 저조도·흐린 영역에서는 적응형 엣지가 거의 검출되지 않아 변화 폭이 제한적임 *(향후 국소 대비 향상 CLAHE 전처리로 개선 가능)* |

---

## 직접 실행해보기 (Quick Start)

```bash
# 1. 저장소 루트에서 의존성 설치
pip install -r ../requirements.txt

# 2. 헤드리스 즉시 실행 (동봉 COCO 샘플 — 로컬 실행 검증 완료)
python3 photo_to_cartoon.py \
  --input samples/sample_photo.jpg \
  --output outputs/cartoon_output.jpg \
  --no-gui

# 3. GUI 단계별 프리뷰 실행 (단계별 창 확인, ESC로 종료)
python3 photo_to_cartoon.py --input samples/sample_photo.jpg --output outputs/cartoon_output.jpg

# 4. 파라미터 커스텀 실험 (윤곽선 민감도 / 평활화 강도 조절)
python3 photo_to_cartoon.py \
  --input samples/sample_photo.jpg \
  --output outputs/cartoon_tuned.jpg \
  --block-size 11 --c-value 7 --bilateral-d 9 --sigma-color 200 --no-gui
```
