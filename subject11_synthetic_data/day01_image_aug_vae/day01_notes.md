# Subject 11 - Day 01

## 1. 본 실습 데이터

- Dataset: Fruits-360
- Class: Apple Red 1
- Source Training: 492장 (100 x 100)
- Source Test: 164장 (100 x 100)
- Train: 419장
- Validation: 73장 (Training의 15%, Seed 42)
- Test: 164장 (Fruits-360 Test 그대로 유지)

## 2. 사용한 Augmentation

원본 1장당 2장 생성 (`--aug-per-image 2`), 방법은 무작위 선택

- Brightness: `alpha` 0.8 ~ 1.2 (`convertScaleAbs`)
- Rotation: -10° ~ +10° (`BORDER_REFLECT_101`)
- Blur: Gaussian kernel 3 또는 5
- Noise: Gaussian sigma 5 / 10 / 15

## 3. Metadata

- 생성 이미지 수: 838장 (419 x 2)
- 기록한 주요 항목: `file`, `method`, `source`, `source_hash`, `parameter`, `seed`, `approved`
- Seed: 42

## 4. VAE

Validation으로 Epoch를 비교하고, Test는 마지막에 한 번만 확인 (`--eval-only`)

| Epoch | Latent | Train Loss | Val Loss |
|---|---|---|---|
| 1 | 32 | 0.1061 | 0.0882 |
| 5 | 32 | 0.0217 | 0.0175 |
| 10 | 32 | 0.0091 | 0.0085 |
| 100 | 32 | 0.0026 | 0.0027 |

- Epoch: 10 (수업 기준 조건), 100은 비교 실험
- Latent: 32
- Train Loss 특징: 1 → 10 Epoch에서 크게 감소하고, 100 Epoch까지 계속 조금씩 감소
- Validation Loss 특징: Train Loss와 거의 같은 수준으로 함께 감소 → 100 Epoch에서도 과적합 징후는 보이지 않음
- Reconstruction에서 유지된 특징: 둥근 외곽 형태, 빨간색 계열, 위쪽 꼭지 위치
- 사라지거나 흐려진 특징: 세로 줄무늬 질감, 하이라이트, 스티커 같은 작은 세부정보 (Epoch 10에서는 거의 매끈한 공 모양). 100 Epoch에서는 줄무늬와 꼭지가 상당히 살아남
- Random Sample에서 확인한 특징: Epoch 10은 사과 색의 얼룩진 덩어리 수준. Epoch 100은 대부분 사과 형태가 보이지만 일부는 배경과 섞인 깨진 패턴 → 무작위 샘플은 바로 학습데이터로 쓰기 어렵고 QA가 필요

## 5. QA

- Automatic QA 결과: 838장 중 838장 통과 (파일 존재·읽기·크기·원본 연결 확인)
- Human QA에서 확인한 내용 (`results/apple/augmentation/human_qa_grid.jpg` 16장):
  - Brightness를 낮추면 흰 배경까지 회색으로 변함 → 실제 촬영 조명 변화와는 약간 다름
  - Rotation은 `BORDER_REFLECT_101` 때문에 모서리에 꼭지·과일 조각이 반사되어 보이는 경우가 있음
  - Blur·Noise는 사과 형태와 색이 유지되어 학습용으로 사용 가능
  - 원본에 있던 스티커가 생성 이미지에도 그대로 남음 (원본 특성)

## 6. Leakage

- Leakage Check 결과: PASS (Train-Val 0, Train-Test 0, Val-Test 0, 생성 이미지 원본 오류 0)
- Test를 그대로 유지한 이유: Test 이미지가 학습이나 조건 선택에 쓰이면 마지막 성능이 실제보다 좋게 보이기 때문. 조건 비교는 Validation으로만 함

## 7. Mini Challenge

자세한 내용은 `reports/banana/challenge_notes.md`

- Dataset: Banana 1
- 선택한 Rotation: 10°
- Latent 32 Validation 결과: Val Loss 0.0121
- Latent 16 Validation 결과: Val Loss 0.0301
- 선택한 Latent: 32
- 선택 근거: Val Loss가 약 2.5배 낮고, 복원 이미지에서 바나나의 휘어진 윤곽이 더 분명함
- Final Test Reconstruction: `results/banana/vae/reconstruction_test_latent32_e10.png`
- Apple과 다른 점: 길고 휘어진 형태라 회전하면 프레임 밖으로 잘리는 부분이 생기고, 방향이 다양한 이미지는 VAE가 평균적인 덩어리로 복원함

## 8. 오늘의 결론

- Augmentation: 원본을 직접 변형하므로 결과를 예측·통제하기 쉽지만, 원본에 없는 새로운 형태는 만들지 못함
- VAE: 이미지 특징을 Latent로 압축했다가 복원·샘플링하므로 새로운 이미지를 만들 수 있지만, 세부정보가 흐려지고 품질이 들쭉날쭉함
- 가장 중요한 데이터 관리 원칙: Test는 마지막까지 분리해 두고, 생성 이미지는 Metadata로 원본·방법·파라미터·Seed를 기록해 추적 가능하게 만든다
