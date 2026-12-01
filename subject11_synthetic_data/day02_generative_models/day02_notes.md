# Subject 11 - Day 02
## GAN · WGAN-GP · Diffusion

## 1. Apple 데이터

- Dataset: Apple Red 1
- 사용 데이터: 1일차 Train 재사용 (419장)
- GAN 학습: Train만 사용
- Validation / Test: GAN 학습에 사용하지 않음

---

## 2. DCGAN 결과

- Epoch: 15 (1 Epoch Smoke Test 후 실행)
- 마지막 Loss: D 0.93 / G 4.48
- 빨간 Apple 특징: 나타남 (붉은색, 둥근 외곽)
- 형태: 16장 모두 거의 같은 둥근 형태
- 다양성: 매우 낮음 → Mode Collapse로 판단
- 반복 패턴: 많이 보임 (격자 무늬 노이즈)
- 표면: 거칠고 흐림. 줄무늬·꼭지 없음

### 판단

Apple의 큰 특징(색, 둥근 형태)은 학습했지만
생성 결과가 서로 거의 같아서
현재 결과를 그대로 합성 학습데이터로 사용하기에는
다양성이 부족했다.

---

## 3. WGAN-GP 결과

- Epoch: 15
- 마지막 Loss: Critic -14.60 / G -17.31
- 빨간 Apple 특징: 나타남
- 다양성: DCGAN보다 높음 (형태·하이라이트 위치가 샘플마다 다름)
- 형태: 더 다양한 형태가 생성됨
- 실패 사례: 일부 이미지가 찌그러지거나 각진·사각형에 가까운 외곽, 하이라이트가 비스듬한 띠 모양

### 판단

DCGAN보다 다양성은 증가했지만
형태 안정성이 충분하지 않았다.

현재 결과 전체를 그대로 학습데이터로 사용하기보다는
추가 개선과 검수가 필요하다.

---

## 4. Diffusion 결과

- Model: stabilityai/sd-turbo
- Steps: 4
- Guidance: 0.0
- Smoke Test: Seed 42 (`base`)
- Prompt 고정 Seed 비교: 100 / 101 / 102 / 103
- 비교 기준으로 선택한 Seed: 102

### 실제 관찰

- Seed 42: 선명한 Apple 1개, 다만 흰 배경 요청인데 회색 질감 배경
- Seed 100: 꼭지 주변이 초록색으로 과장되어 구조가 다소 부자연스러움
- Seed 101: 한 개의 Apple Prompt인데 Apple 2개 생성 (객체 수 오류)
- Seed 102: 비교적 자연스러운 한 개의 Apple 생성
- Seed 103: Apple은 한 개지만 흰 점 무늬가 과함

Seed 102 고정 후 조명 Prompt 비교:

- neutral lighting: same_prompt_seed102와 픽셀까지 완전히 동일 (같은 Prompt·Seed → 재현성 확인)
- dim lighting: 거의 차이 없음 (어두운 조명이 잘 반영되지 않음)
- strong overhead lighting and reflections: 꼭지가 2개 생성되는 구조적 Artifact

조명 Prompt를 바꾸면 밝기뿐 아니라 Apple 구조(꼭지)까지 달라질 수 있었다.

### 판단

Diffusion은 가장 선명하고 사실적인 결과를 만들었지만
모든 생성 이미지를 그대로 사용할 수는 없었다.
또한 모든 결과에서 배경이 Real Apple(흰 배경)과 달랐다.

Human QA를 통과한 이미지 일부(Seed 102 neutral)만
학습데이터 후보로 사용할 수 있다고 판단했다.

---

## 5. Automatic QA 결과

- QA Total: 40 (DCGAN 16 + WGAN-GP 16 + Diffusion 8)
- QA Pass: 38
- QA Fail: 2

Exact Duplicate:

- neutral_light_seed102_step4.png
- same_prompt_seed102_step4.png

두 이미지는 같은 Prompt와 Seed 조건으로 생성되어
파일 내용이 완전히 동일했다.

### 중요한 해석

Automatic QA 통과는
좋은 학습데이터라는 의미가 아니다.
(Mode Collapse된 DCGAN 16장도 모두 통과함)

Automatic QA
→ 파일·크기·밝기·중복 검사

Human QA
→ 객체 수·형태·Artifact·현실성 검사

Domain Gap 검수: `reports/apple/domain_gap_review.csv`에 대표 이미지 19장
(Real 3, DCGAN 4, WGAN-GP 4, Diffusion 8) 판단 기록

---

## 6. 생성방법 비교

| 방법 | 이번 실험에서 확인한 결과 |
|---|---|
| Augmentation | Real Image를 현실적인 범위에서 직접 변형 |
| VAE | Apple의 특징은 보였지만 Random Sample이 흐림 |
| DCGAN | Apple은 생성했지만 다양성이 낮음 (Mode Collapse) |
| WGAN-GP | 다양성은 증가했지만 일부 형태 왜곡 발생 |
| Diffusion | 가장 선명하지만 구조적 Artifact, 배경 차이, 중복 가능 |

---

## 7. Banana Mini Challenge

자세한 내용은 `reports/banana/challenge_notes.md`

- Banana Train 수: 417
- DCGAN Epoch: 5
- DCGAN 결과: 학습 붕괴 (D Loss 0.0085), Banana 형태 없는 노이즈
- WGAN-GP Epoch: 5
- WGAN-GP 결과: 노란 길쭉한 덩어리, 배경 노이즈
- 현재 더 안정적으로 보인 방법: WGAN-GP
- Diffusion 기준 Seed: 300 (Seed 300~303 모두 single 조건 불만족, 그중 가장 나음)
- Diffusion 대표 Artifact: 객체 수 오류, 프레임 잘림, 과도한 확대
- Automatic QA Total / Pass / Fail: 39 / 37 / 2 (Seed 300 중복)
- Human QA 판단: DCGAN rejected, WGAN-GP needs_review, Diffusion Seed 300 계열만 needs_review
- 현재 가장 사용 가능성이 높은 방법: Diffusion (Human QA 필수)

---

## 8. 최종 결론

이번 실험에서는
VAE·DCGAN·WGAN-GP 결과를 그대로 합성 학습데이터로 사용하기에는
품질 또는 다양성 측면에서 부족한 부분이 있었다.

Diffusion은 더 현실적인 결과를 생성했지만
Artifact와 중복, 배경 차이가 발생했기 때문에
Human QA를 통과한 일부 결과만 사용 후보가 될 수 있었다.

Banana처럼 형태가 복잡하고 학습이 짧으면
DCGAN은 학습 자체가 무너질 수 있다는 것도 확인했다.

따라서 합성데이터는 생성 후 바로 사용하는 것이 아니라

생성
→ 기록
→ Real과 비교
→ Automatic QA
→ Human QA
→ 사용 여부 판단

과정을 거쳐야 한다.

현재 모델의 품질이 부족하다면
다른 생성모델이나 생성 조건을 같은 기준으로 다시 실험하고
업무 목적에 맞는 방법을 선택해야 한다.
