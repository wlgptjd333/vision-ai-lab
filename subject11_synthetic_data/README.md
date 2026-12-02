# Subject 11 - Synthetic Data

교과 11 합성데이터 생성·보강 실습 프로젝트입니다.
5일 동안 서로 다른 합성·보강 방법을 다루고, 모든 일차가 루트의 `.venv` 하나를 같이 씁니다.

> 이어서 작업할 때 필요한 것(현재 진도, 매번 입력하는 명령어, 수업 노트와 다른 점)은 [HANDOFF.md](HANDOFF.md)에 있습니다.

| 일차 | 폴더 | 내용 | 상태 |
|---|---|---|---|
| 1 | [`day01_image_aug_vae/`](day01_image_aug_vae/) | 이미지 Augmentation · Metadata · VAE | 완료 |
| 2 | [`day02_generative_models/`](day02_generative_models/) | DCGAN · WGAN-GP · Diffusion 비교, Domain Gap 검수 | 완료 |
| 3 | [`day03_detection_cutpaste/`](day03_detection_cutpaste/) | Cut-Paste + YOLO BBox 자동 생성 | 완료 |
| 4 | [`day04_3d_segmentation/`](day04_3d_segmentation/) | 3D Rendering + Segmentation (BlenderProc · YCB-V) | 준비됨 |
| 5 | [`day05_keypoint_sequence/`](day05_keypoint_sequence/) | KTH Keypoint Sequence Augmentation + 성능 검증 | 준비됨 |

---

## 실행 준비

```bash
cd ~/ai_vision/subject11_synthetic_data
uv sync                       # 처음 한 번 (pyproject.toml + uv.lock 대로 설치)
source .venv/bin/activate     # 터미널마다
```

Python 3.12, PyTorch CUDA (RTX 3060) 환경입니다. 일차별로 추가로 입력할 명령어는 [HANDOFF.md 2장](HANDOFF.md#2-매번-입력하는-명령어)에 있습니다.

## 데이터 (Git에 올리지 않음)

수업 자료에서 아래 위치로 복사합니다. 1일차는 하위 폴더 없이 이미지만 넣습니다.

| 위치 | 넣을 파일 |
|---|---|
| `day01_image_aug_vae/data/apple/source_train/` | `1일차 데이터/class/Training/Apple Red 1/` 이미지 492장 |
| `day01_image_aug_vae/data/apple/source_test/` | `1일차 데이터/class/Test/Apple Red 1/` 이미지 164장 |
| `day01_image_aug_vae/data/banana/source_train/` | `1일차 데이터/mini_Challenge/Trainning/Banana 1/` 이미지 490장 |
| `day01_image_aug_vae/data/banana/source_test/` | `1일차 데이터/mini_Challenge/Test/Banana 1/` 이미지 166장 |
| `day02_generative_models/` | 없음 (1일차 `data/*/split/train` 사용) |
| `day03_detection_cutpaste/data/day03_student_data/` | `3일차 데이터/day03_student_data/` 폴더 전체 |
| `day04_3d_segmentation/data/day04_student_data/` | `4일차 데이터/day04_student_data/` 폴더 전체 |
| `day05_keypoint_sequence/data/day05_student_data/` | `5일차 데이터/day05_student_data/` 폴더 전체 |
| `day05_keypoint_sequence/models/yolo11n-pose.pt` | 교과 10 프로젝트의 `yolo11n-pose.pt` |

---

## Day 01 - Augmentation · VAE

```text
Real Image → Train / Validation / Test
    ├─ Train Augmentation → Metadata
    └─ 원본 Train → VAE → Reconstruction · Random Sample
→ Augmented Image QA → Leakage Check
```

`day01_image_aug_vae/`에서 실행합니다. `--dataset banana`로 바꾸면 Mini Challenge입니다.

```bash
python scripts/00_check_env.py
python scripts/01_check_dataset.py --dataset apple
python scripts/02_prepare_split.py --dataset apple          # Train/Val/Test (Seed 42, Val 15%)
python scripts/03_augment_preview.py --dataset apple        # 한 장으로 4가지 변형 미리보기
python scripts/04_augment_train.py --dataset apple          # Train 전체 보강 + Metadata
python scripts/05_train_vae.py --dataset apple --epochs 10 --latent 32 --eval-split val
python scripts/05_train_vae.py --dataset apple --epochs 10 --latent 32 --eval-split test --eval-only
python scripts/06_qa_images.py --dataset apple              # Automatic QA + Human QA Grid
python scripts/07_check_leakage.py --dataset apple
```

| 항목 | Apple Red 1 | Banana 1 |
|---|---|---|
| Train / Val / Test | 419 / 73 / 164 | 417 / 73 / 166 |
| Augmented (원본당 2장) | 838 (Rotation ±10°) | 834 (Rotation ±10°, 15°와 비교 후 선택) |
| VAE Val Loss (10 Epoch) | Latent 32: 0.0085 (100 Epoch: 0.0027) | Latent 32: 0.0121 / Latent 16: 0.0301 → 32 선택 |
| Automatic QA | 838 / 838 통과 | 834 / 834 통과 |
| Leakage Check | PASS | PASS |

정리: [`day01_notes.md`](day01_image_aug_vae/day01_notes.md) · [`challenge_notes.md`](day01_image_aug_vae/reports/banana/challenge_notes.md)

## Day 02 - DCGAN · WGAN-GP · Diffusion

1일차 Train을 그대로 사용합니다. Diffusion은 학습하지 않고 사전학습 SD-Turbo에 Prompt · Seed를 넣어 생성합니다.

`day02_generative_models/`에서 실행합니다.

```bash
export DIFFUSION_MODEL_ID="stabilityai/sd-turbo"     # 터미널마다 (Diffusion 코드에서 필요)
python scripts/00_check_day02.py --dataset apple
python scripts/01_train_dcgan.py --dataset apple --epochs 15
python scripts/02_train_wgan_gp.py --dataset apple --epochs 15
python scripts/03_compare_gan_results.py --dataset apple
python scripts/04_diffusion_generate.py --dataset apple --prompt "a single red apple on a clean white background, centered object, realistic product photography, neutral lighting" --seed 100 --steps 4 --guidance 0.0 --count 4 --tag same_prompt
python scripts/05_domain_gap_review.py --dataset apple   # 사람이 채우는 검수표 CSV 생성
python scripts/06_synthetic_qa.py --dataset apple
```

| 항목 | Apple Red 1 (15 Epoch) | Banana 1 (5 Epoch) |
|---|---|---|
| DCGAN | 붉은 둥근 형태, 16장 거의 동일 (Mode Collapse) | 학습 붕괴 (D Loss 0.0085), 노이즈만 생성 |
| WGAN-GP | 형태 다양, 일부 찌그러짐 | 노란 길쭉한 덩어리, 배경 노이즈 |
| Diffusion 기준 Seed | 102 (101은 사과 2개, strong light는 꼭지 2개) | 300 (300~303 모두 여러 개·잘림, 그중 가장 나음) |
| Automatic QA | 40 / 38 통과 (Fail 2 = 같은 Prompt·Seed 중복) | 39 / 37 통과 (같은 이유) |

정리: [`day02_notes.md`](day02_generative_models/day02_notes.md) · [`challenge_notes.md`](day02_generative_models/reports/banana/challenge_notes.md) · 검수표 `reports/*/domain_gap_review.csv`

## Day 03 - Cut-Paste + YOLO BBox

배경 JPG에 투명 객체 PNG를 붙여 합성 이미지, YOLO Label, 생성 이력(Metadata)을 함께 만들고 자동·수동으로 검수합니다.
Class ID: `0 drill` · `1 fire_extinguisher` · `2 wet_floor_sign`

`day03_detection_cutpaste/`에서 실행합니다. `--asset-set challenge`로 바꾸면 Mini Challenge입니다.

```bash
python scripts/00_check_day03.py --asset-set main
python scripts/01_preview_assets.py --asset-set main
python scripts/02_cutpaste_single.py --asset-set main --background bg_001.jpg --class-name drill --object drill_001.png --scale 0.18 --rotation 10 --x-ratio 0.50 --y-ratio 0.50
python scripts/03_generate_cutpaste_dataset.py --asset-set main --tag baseline --count 120 --seed 42 --scale-min 0.08 --scale-max 0.22 --rotation 15
python scripts/04_visualize_yolo_bbox.py --asset-set main --tag baseline --count 20
python scripts/05_validate_yolo_labels.py --asset-set main --tag baseline
python scripts/06_make_qa_report.py --asset-set main --tag baseline   # 빈 Human QA 표 (이미 있으면 덮어쓰지 않음)
```

| 항목 | main `baseline` | challenge `rot15` | challenge `rot30` |
|---|---|---|---|
| 원본 | 배경 20, 객체 15 | 배경 10, 객체 9 | 같음 |
| 생성 (Class별) | 120 (40씩), Seed 42 | 90 (30씩), Seed 2026 | 90 (30씩), Rotation만 ±30° |
| Automatic QA | 120 / 120 통과 | 90 / 90 통과 | 90 / 90 통과 |
| Human QA (승인/검토/거절) | 20장: 1 / 3 / 16 | 15장: 2 / 2 / 11 | 15장: 2 / 0 / 13 |

BBox는 모두 정확하지만 대부분 객체가 공중에 떠 있어 거절했습니다. ±30°는 서 있는 소화기·표지판이 넘어지는 모습이 되어 ±15°를 선택했습니다.

정리: [`day03_notes.md`](day03_detection_cutpaste/day03_notes.md) · [`challenge_notes.md`](day03_detection_cutpaste/reports/challenge/challenge_notes.md) · Human QA 표 `reports/*/*_human_qa.csv`는 Git 제외

## Day 04 ~ 05

데이터 배치와 환경 준비, 데이터 확인 스크립트(`scripts/00_check_dayNN.py`)까지 되어 있습니다. 실습 코드는 수업 때 추가합니다.

---

## 폴더 구조 (일차 공통)

```text
dayNN_xxx/
├─ src/        ← 공통 경로·함수 (dayNN_common.py)
├─ scripts/    ← 00~NN 순서대로 실행
├─ data/       ← 입력 데이터 (Git 제외)
├─ models/     ← 모델 가중치 (Git 제외)
├─ results/    ← 생성 이미지·시각화 (Git 제외)
├─ reports/    ← Manifest·Metadata·QA·Notes
└─ dayNN_notes.md
```
