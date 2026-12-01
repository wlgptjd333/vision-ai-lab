# Day02 Mini Challenge - Banana 1

## 1. 데이터

- Banana Train 수: 417장 (100 x 100)
- 사용한 데이터: 1일차 Banana Train 재사용 (Validation·Test는 사용하지 않음)

## 2. DCGAN

- Epoch: 5
- 생성 특징: Banana 형태가 전혀 나타나지 않고, 16장 모두 화면 전체에 같은 색 노이즈 패턴
- 다양성: 없음 (16장이 사실상 같은 이미지)
- 대표 실패: 학습 붕괴. 마지막 Epoch에서 D Loss 0.0085, G Loss 8.12 → Discriminator가 너무 쉽게 이겨서 Generator가 학습할 신호를 받지 못함

## 3. WGAN-GP

- Epoch: 5
- 생성 특징: 노란색·갈색의 길쭉한 가로 덩어리. Banana의 대략적인 색과 길이 방향은 나타남
- DCGAN과 달랐던 점: 같은 5 Epoch에서도 학습이 무너지지 않았고, 샘플마다 위치·크기·두께가 달라 다양성이 있음
- 대표 실패: 배경 전체에 색 점 노이즈, 휘어진 형태와 꼭지는 표현되지 않음

## 4. GAN 비교

- 현재 5 Epoch에서 더 안정적으로 보인 방법: WGAN-GP
- 판단 이유: DCGAN은 Banana 특징 없이 노이즈만 생성했지만, WGAN-GP는 학습이 무너지지 않고 Banana의 색·길쭉한 형태까지는 학습함. Apple(15 Epoch)보다 Epoch가 짧고 형태가 복잡해서 차이가 더 크게 드러남

## 5. Diffusion

- Model: stabilityai/sd-turbo
- 비교한 Seed: 300 / 301 / 302 / 303
- 선택한 기준 Seed: 300
- 선택 이유: 네 Seed 모두 "single banana" 조건을 완전히 만족하지 못함. 301·303은 여러 개가 가장자리에서 잘리고, 302는 과도한 확대. 300은 바나나 2개가 겹쳤지만 전체가 프레임 중앙에 들어오고 형태가 자연스러워 비교 기준에 가장 가까움
- Prompt 변경 결과: neutral / dim / strong 조명 차이가 거의 반영되지 않음 (dim은 약간 어둡고, strong은 그림자 대비가 조금 강함). 형태와 배치는 세 장 모두 그대로 유지
- 대표 Artifact: 객체 수 오류 (1개 요청 → 2~3개), 프레임 잘림, 흰 배경 요청인데 회색 질감 배경

## 6. Domain Gap / QA

- DCGAN과 Real의 가장 큰 차이: 객체 자체가 없음 (노이즈)
- WGAN-GP와 Real의 가장 큰 차이: 흰 배경이 아니라 색 점이 섞인 배경, 휘어진 형태·꼭지 없음
- Diffusion과 Real의 가장 큰 차이: 해상도와 선명도는 높지만 배경(회색 질감)·구도(여러 개, 확대)·객체 수가 Real과 다름
- Automatic QA Total / Pass / Fail: 39 / 37 / 2 (`same_prompt_seed300`과 `neutral_light_seed300`이 같은 Prompt·Seed라 Exact Duplicate)
- Human QA에서 발견한 문제: DCGAN 학습 붕괴, Diffusion 객체 수 오류·잘림. Automatic QA는 DCGAN 노이즈 이미지도 통과시킴 → 사람 검수가 반드시 필요

## 7. 학습데이터 사용 판단

- DCGAN:
  - rejected
  - 이유: Banana 형태가 없는 노이즈 이미지

- WGAN-GP:
  - needs_review
  - 이유: 색과 대략적인 형태는 있지만 배경 노이즈가 심하고 형태가 부정확. 더 긴 학습 후 재검토 필요

- Diffusion:
  - 일부 사용
  - 이유: Seed 300 계열만 후보 (바나나 2개라는 점을 라벨링에서 고려해야 함). 301~303은 rejected. 중복 파일은 하나만 사용

## 8. 최종 결론

- 이번 Banana 실험에서 가장 적합해 보인 생성 방법: Diffusion (단, Seed별 Human QA 필수)
- 그대로 사용하기 어려운 방법과 이유: DCGAN (5 Epoch에서 학습 붕괴), WGAN-GP (배경 노이즈와 형태 부정확)
- 품질이 부족하다면 다음에 시도할 개선 또는 다른 생성모델: GAN은 Epoch 증가(Apple처럼 15 이상)와 DCGAN Discriminator 학습률 낮추기, Diffusion은 Seed를 더 많이 생성해 Human QA로 고르기, negative prompt("multiple bananas, cropped") 사용, img2img로 Real 배경에 맞추기
