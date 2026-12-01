# Day01 Mini Challenge - Banana 1

## 1. 데이터
- Source Training: 490장 (원본 폴더명 `Trainning/Banana 1`, 100 x 100)
- Source Test: 166장
- Train: 417장
- Validation: 73장 (Seed 42, 15%)
- Test: 166장 (그대로 유지)

## 2. Augmentation
- 비교한 Rotation: 10° / 15°
- 선택한 Rotation: 10°
- 선택 이유: 바나나는 길고 휘어져 있어서 15°로 돌리면 끝부분이 프레임 밖으로 잘리고, 모서리에 반사된 조각(`BORDER_REFLECT_101`)이 더 크게 생김. 10°는 형태가 거의 유지됨
- 생성된 Augmented Image 수: 834장 (417 x 2)
- Metadata 확인 결과: 834행, 모든 행에 `source`·`source_hash`·`parameter`·`seed` 기록됨

## 3. VAE
- 고정 Epoch: 10
- 비교한 Latent: 32 / 16
- Latent 32 Validation 결과: Train 0.0126 / Val 0.0121
- Latent 16 Validation 결과: Train 0.0277 / Val 0.0301
- 선택한 Latent: 32
- 선택 이유: Val Loss가 약 2.5배 낮고, 복원 이미지에서 휘어진 바나나 윤곽과 노란색이 더 분명함. Latent 16은 색이 탁하고 형태가 뭉개짐
- Final Test Reconstruction 결과: `results/banana/vae/reconstruction_test_latent32_e10.png` (Latent 32, `--eval-only`로 Test 한 번만 확인)

## 4. QA
- Automatic QA: 834장 중 834장 통과
- Human QA: `results/banana/augmentation/human_qa_grid.jpg` 확인
- 학습용으로 사용하기 어려운 이미지가 있었는가?: 심각한 이미지는 없음. 다만 Brightness가 낮은 이미지는 흰 배경이 회색으로 변함
- 이유: `convertScaleAbs`가 배경까지 같은 비율로 어둡게 만들기 때문

## 5. Leakage
- Leakage Check: PASS (중복 0, 생성 이미지 원본 오류 0)
- Test를 Train에 섞지 않은 이유: Latent 선택은 Validation으로 하고, Test는 선택된 최종 조건을 마지막에 한 번 확인하는 용도이기 때문

## 6. Apple과 Banana 비교
- Augmentation에서 공통으로 적용할 수 있었던 점: Brightness·Blur·Noise 범위와 Seed·Metadata 기록 방식은 그대로 사용 가능
- Banana에서 다시 판단해야 했던 점: Rotation 범위 (긴 형태는 회전에 더 민감함)
- Apple VAE 결과와 Banana VAE 결과의 차이: 같은 10 Epoch에서 Apple Val 0.0085, Banana Val 0.0121. 바나나는 놓인 방향이 다양해서 복원이 평균적인 덩어리 모양으로 흐려짐

## 7. 오늘의 결론
- Augmentation과 VAE의 가장 큰 차이: Augmentation은 원본을 직접 변형하고, VAE는 특징을 학습해서 다시 만들어냄
- Validation을 사용한 이유: 조건(Latent)을 고를 때 Test를 쓰면 Test가 사실상 학습 과정에 들어가기 때문
- 오늘 가장 중요하다고 생각한 데이터 관리 원칙: Test 분리 + 생성 이력(Metadata) 기록
