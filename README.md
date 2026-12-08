# Raspberry Pi Lane Keeping

라즈베리파이와 카메라를 장착한 소형 RC카의 차선 유지 프로젝트입니다. 카메라로 모형 트랙을 촬영하고, 학습된 CNN으로 조향각을 예측해 좌우 모터를 제어합니다.

## 주행 시연

사진을 클릭하면 해당 영상 파일을 열 수 있습니다. 모든 시연 영상은 무음입니다.

<table>
  <tr>
    <th>트랙 주행 · 32초</th>
    <th>차량 근접 · 21초</th>
  </tr>
  <tr>
    <td><a href="docs/demo/track-run.mp4"><img src="docs/demo/track-run.png" width="480" alt="곡선 모형 트랙 위를 주행하는 라즈베리파이 차량"></a></td>
    <td><a href="docs/demo/car-closeup.mp4"><img src="docs/demo/car-closeup.png" width="270" alt="라즈베리파이 보드와 카메라 케이블이 보이는 차량 근접 화면"></a></td>
  </tr>
</table>

[보조 영상 1](docs/demo/track-short-01.mp4) · [보조 영상 2](docs/demo/track-short-02.mp4)

## 모델과 주행 코드

### 조향각 예측 모델

[`lane_navigation_final.h5`](model/lane_navigation_final.h5)는 카메라 이미지 한 장에서 조향각 하나를 예측하는 Keras `Sequential` CNN입니다. 저장된 모델의 구조와 학습 설정은 다음과 같습니다.

| 단계 | 모델 구성 |
| --- | --- |
| 입력 | 높이 66 × 너비 200 × YUV 3채널. 픽셀 값을 0~1로 정규화합니다. |
| 특징 추출 | `Conv2D` 5개가 차선과 트랙의 시각적 특징을 추출합니다. 필터 수는 `24 → 36 → 48 → 64 → 64`이며, 각 층에 ELU를 적용합니다. |
| 조향각 회귀 | `Flatten`으로 특징을 벡터로 펼친 뒤 `Dense` 계층 `100 → 50 → 10 → 1`을 거쳐 각도를 출력합니다. 마지막 계층은 선형 활성화를 사용합니다. |
| 학습 설정 | 예측 각도와 라벨의 차이를 평균제곱오차(MSE)로 계산하며, 저장된 옵티마이저는 Adam입니다. |

### 예측값을 모터 명령으로 바꾸는 과정

1. [`hardware.py`](hardware.py)는 OpenCV로 읽은 프레임을 카메라 장착 방향에 맞춰 180° 회전합니다. 화면 하단 절반을 잘라 YUV로 변환하고, 가우시안 블러를 적용한 뒤 모델 입력 크기로 줄입니다.
2. [`run_lane_keeping.py`](run_lane_keeping.py)는 모델을 불러와 전처리된 프레임으로 조향각을 예측합니다. 예측값을 정수로 변환해 아래 기준으로 좌우 모터에 GPIO 방향 신호와 PWM을 보냅니다.

| 조향각 | 주행 | 왼쪽 모터 | 오른쪽 모터 |
| --- | --- | --- | --- |
| 85° 미만 | 좌회전 | 정지 | 전진 |
| 85°~95° | 직진 | 전진 | 전진 |
| 95° 초과 | 우회전 | 전진 | 정지 |

## 파일 구성

| 파일 | 용도 |
| --- | --- |
| [`run_lane_keeping.py`](run_lane_keeping.py) | 카메라 입력으로 조향각을 예측하고 주행 |
| [`collect_training_data.py`](collect_training_data.py) | 수동 주행 중 이미지와 조향 라벨 수집 |
| [`hardware.py`](hardware.py) | 두 스크립트가 공유하는 카메라 전처리와 모터 제어 |
| [`model/lane_navigation_final.h5`](model/lane_navigation_final.h5) | 추론에 사용하는 학습된 Keras 모델 |
| [`experiments/`](experiments/) | 초기 LED, 모터, 카메라, 시리얼 실험 코드 |

## Raspberry Pi에서 실행

OpenCV 창을 띄울 수 있는 Raspberry Pi 환경과 연결된 카메라, GPIO 모터 드라이버가 필요합니다. Python과 TensorFlow 버전은 Raspberry Pi OS 및 CPU 아키텍처와 호환되는 조합을 사용하세요. [TensorFlow 설치 안내](https://www.tensorflow.org/install/pip)

| 모터 | PWM (BCM) | 방향 1 (BCM) | 방향 2 (BCM) |
| --- | --- | --- | --- |
| 왼쪽 | 18 | 22 | 27 |
| 오른쪽 | 23 | 25 | 24 |

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run_lane_keeping.py
```

카메라 창에 초점을 맞추고 `W` 또는 ↑로 자동 주행을 시작합니다. `S` 또는 ↓로 정지하고 `Q`로 종료합니다. 프로그램은 처음에 정지 상태로 시작합니다.

### 주행 데이터 수집

```bash
python collect_training_data.py
```

`A`·`W`·`D` 또는 방향키로 좌회전·직진·우회전을 선택합니다. 해당 프레임을 `045`, `090`, `135` 라벨과 함께 `data/captures/` 아래에 저장합니다. 실행마다 새 세션 폴더를 만들어 이전 캡처를 보존합니다. 저장소는 학습된 모델로 주행하고 새 데이터를 수집하는 데 필요한 파일을 제공합니다. 모델을 다시 학습하려면 학습 스크립트와 데이터셋을 별도로 준비해야 합니다.
