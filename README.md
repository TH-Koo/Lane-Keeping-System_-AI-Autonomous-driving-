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

## 작동 방식

1. OpenCV로 프레임을 읽고 카메라 장착 방향에 맞춰 180° 회전합니다.
2. 화면 하단을 잘라 YUV로 변환한 뒤 가우시안 블러를 적용하고 `200×66` 크기로 줄입니다.
3. 픽셀 값을 정규화해 모델에 입력합니다. 예측 각도가 85° 미만이면 좌회전, 95° 초과면 우회전, 그 사이면 직진합니다.
4. 조향 명령을 좌우 모터의 GPIO 방향 신호와 PWM으로 실행합니다.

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
