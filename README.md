# Subject 11 - Synthetic Data

교과 11 합성데이터 생성·보강 실습 프로젝트입니다. 5일 동안 서로 다른 합성·보강 방법을 다루고, 모든 날짜가 루트의 `.venv` 하나를 같이 씁니다.

| 일차 | 폴더 | 내용 |
|---|---|---|
| 1 | [`day01_image_aug_vae/`](day01_image_aug_vae/) | 일반 Augmentation + VAE (Fruits-360 Apple Red 1, Mini Challenge Banana 1) |
| 2 | (예정) | GAN · WGAN-GP · Diffusion |
| 3 | (예정) | Cut-Paste + YOLO BBox 자동 생성 |
| 4 | (예정) | 3D Rendering + Segmentation (BlenderProc, YCB-V) |
| 5 | (예정) | KTH Keypoint Sequence Augmentation + QA·성능검증 |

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
