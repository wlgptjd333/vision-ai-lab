# Subject 11 - Synthetic Data

교과 11 합성데이터 생성·보강 실습 프로젝트입니다. 5일 동안 서로 다른 합성·보강 방법을 다루고, 모든 날짜가 루트의 `.venv` 하나를 같이 씁니다.

> 수업 노트와 다른 점, 현재 진도, 이어서 작업할 때 주의사항은 [HANDOFF.md](HANDOFF.md)에 있습니다.

| 일차 | 폴더 | 내용 |
|---|---|---|
| 1 | [`day01_image_aug_vae/`](day01_image_aug_vae/) | 일반 Augmentation + VAE (Fruits-360 Apple Red 1, Mini Challenge Banana 1) |
| 2 | [`day02_generative_models/`](day02_generative_models/) | DCGAN · WGAN-GP · Diffusion(SD-Turbo) 비교, Domain Gap 검수, Synthetic QA (완료) |
| 3 | [`day03_detection_cutpaste/`](day03_detection_cutpaste/) | Cut-Paste + YOLO BBox 자동 생성 (환경·데이터 준비됨) |
| 4 | [`day04_3d_segmentation/`](day04_3d_segmentation/) | 3D Rendering + Segmentation, BlenderProc · YCB-V (환경·데이터 준비됨) |
| 5 | [`day05_keypoint_sequence/`](day05_keypoint_sequence/) | KTH Keypoint Sequence Augmentation + QA·성능검증 (환경·데이터 준비됨) |

## 실행 준비

```bash
cd ~/ai_vision/subject11_synthetic_data
uv sync
source .venv/bin/activate
```

Python 3.12, PyTorch CUDA (RTX 3060)에서 확인했습니다.

## 데이터 (Git에 올리지 않음)

수업 자료 `교과11_합성데이터/5일수업/1일차 데이터/`에서 이미지를 꺼내 하위 폴더 없이 바로 넣습니다.

| 위치 | 넣을 파일 |
|---|---|
| `day01_image_aug_vae/data/apple/source_train/` | `class/Training/Apple Red 1/` 이미지 492장 |
| `day01_image_aug_vae/data/apple/source_test/` | `class/Test/Apple Red 1/` 이미지 164장 |
| `day01_image_aug_vae/data/banana/source_train/` | `mini_Challenge/Trainning/Banana 1/` 이미지 490장 |
| `day01_image_aug_vae/data/banana/source_test/` | `mini_Challenge/Test/Banana 1/` 이미지 166장 |
| `day02_generative_models/` | 별도 데이터 없음 (1일차 `data/*/split/train` 사용, SD-Turbo는 첫 실행 때 Hugging Face에서 받음) |
| `day03_detection_cutpaste/data/day03_student_data/` | `3일차 데이터/day03_student_data/` 폴더 전체 |
| `day04_3d_segmentation/data/day04_student_data/` | `4일차 데이터/day04_student_data/` 폴더 전체 (`*:Zone.Identifier` 삭제) |
| `day05_keypoint_sequence/data/day05_student_data/` | `5일차 데이터/day05_student_data/` 폴더 전체 |
| `day05_keypoint_sequence/models/yolo11n-pose.pt` | 교과 10 `~/ai_vision/subject10_pose_action/yolo11n-pose.pt` 복사 |

### BlenderProc 2.7.0 호환성 수정 (4일차)

`uv sync`로 BlenderProc를 다시 설치하면 아래 수정이 사라지므로 다시 적용합니다.

- `.venv/lib/python3.12/site-packages/blenderproc/python/utility/DefaultConfig.py`: `"imageio==2.9.0"` → `"imageio==2.37.4"`
- 같은 폴더 `Utility.py`의 `map_back_from_equally_spaced_equidistant_values()`: `values -= block_length // 2` 앞에 `values = values.astype(np.float64, copy=True)` 추가
- `.venv/bin/activate` 끝에 `export OPENCV_IO_ENABLE_OPENEXR=1` 추가 (Depth·Segmentation EXR 읽기)

## Day 01 - Augmentation · VAE

```text
Real Image
→ Train / Validation / Test
        ├─ Train Augmentation → Metadata
        └─ 원본 Train → VAE
                    → Reconstruction
                    → Random Sample
→ Augmented Image QA
→ Leakage Check
```

### 실행 순서

`day01_image_aug_vae/`에서 실행합니다. `--dataset banana`로 바꾸면 Mini Challenge입니다.

```bash
cd day01_image_aug_vae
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

### 결과

| 항목 | Apple Red 1 | Banana 1 |
|---|---|---|
| Train / Val / Test | 419 / 73 / 164 | 417 / 73 / 166 |
| Augmented (원본당 2장) | 838 (Rotation ±10°) | 834 (Rotation ±10°, 15°와 비교 후 선택) |
| VAE Val Loss (10 Epoch) | Latent 32: 0.0085 | Latent 32: 0.0121 / Latent 16: 0.0301 → 32 선택 |
| Automatic QA | 838 / 838 통과 | 834 / 834 통과 |
| Leakage Check | PASS | PASS |

Apple은 Epoch 1 / 5 / 10 / 100을 Validation으로 비교했습니다 (100 Epoch Val Loss 0.0027).
정리 내용은 [`day01_notes.md`](day01_image_aug_vae/day01_notes.md), [`challenge_notes.md`](day01_image_aug_vae/reports/banana/challenge_notes.md)에 있습니다.

### 폴더

```text
day01_image_aug_vae/
├─ src/day01_common.py   ← 공통 경로·이미지 목록 함수
├─ scripts/00~07_*.py
├─ data/                 ← 원본·Split·보강 이미지 (Git 제외)
├─ models/               ← VAE 가중치 (Git 제외)
├─ results/              ← Preview·Reconstruction·Sample 이미지 (Git 제외)
└─ reports/              ← Split Manifest, Leakage, Notes (큰 CSV는 Git 제외)
```

## Day 02 - DCGAN · WGAN-GP · Diffusion

1일차 `data/*/split/train`을 그대로 사용합니다. Diffusion은 학습하지 않고 사전학습 SD-Turbo에 Prompt·Seed를 넣어 생성합니다.

```bash
cd day02_generative_models
export DIFFUSION_MODEL_ID="stabilityai/sd-turbo"     # 터미널마다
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

정리: [`day02_notes.md`](day02_generative_models/day02_notes.md), [`challenge_notes.md`](day02_generative_models/reports/banana/challenge_notes.md), 검수표 `reports/*/domain_gap_review.csv`
