# 교과 11 인수인계 (HANDOFF)

이 프로젝트를 **이어서 작업하는 사람·AI**가 먼저 읽는 문서입니다.
프로젝트 소개, 실행 방법, 결과는 [README.md](README.md)에 있고, 여기에는 그 외에 알아야 할 것만 둡니다.

**규칙**
- 작업을 마칠 때마다 1장(지금 상태)과 7장(작업 기록)을 갱신합니다.
- 매번 입력해야 하는 명령어가 생기면 2장 표에 먼저 추가합니다.
- 수업 노트와 다르게 처리한 것은 4장에 추가합니다.
- 수업 노트 흐름은 따르되, 경로·환경·Git은 기존 교과 9·10·12 프로젝트 방식을 따릅니다. 노트와 100% 똑같을 필요는 없습니다.

마지막 갱신: 2026-12-02

---

## 1. 지금 상태

| 일차 | 상태 | 남은 것 |
|---|---|---|
| 1 | **완료** (Apple + Banana Mini Challenge, 노트 작성) | - |
| 2 | **완료** (Apple 15 Epoch, Banana 5 Epoch, 검수표·노트 작성) | - |
| 3 | **완료** (main 120장 + Challenge rot15·rot30 90장씩, Human QA·노트 작성) | - |
| 4 | 준비만 (데이터, BlenderProc 설치·수정, `common`, `00_check` READY) | `01_preview_real_reference.py` ~ `09_compare_experiments.py`, `day04_notes.md` |
| 5 | 준비만 (데이터, YOLO Pose 모델, `common`, `00_check` READY) | `01_extract_keypoints.py` ~ `06_compare_baseline_augmented.py`, `day05_notes.md`, `final_reflection.md`, `failure_cases.md` |

- 실습 코드와 노트 빈칸은 **미리 만들지 않고 그날 수업 때** 진행합니다 (사용자 요청, 학습 목적).
- 1·2·3일차의 Human QA 판단, Domain Gap 검수표, Seed·Rotation 선택 근거는 **Claude가 결과 이미지를 보고 작성**했습니다. 사용자가 직접 확인·수정하는 것을 권장합니다.

---

## 2. 매번 입력하는 명령어

`source`·`export`로 설정한 값은 **그 터미널 창에서만** 유지됩니다. 터미널을 새로 열면 다시 입력합니다.

```bash
cd ~/ai_vision/subject11_synthetic_data
source .venv/bin/activate
cd dayNN_xxx                  # 해당 일차 폴더에서 scripts/ 실행
```

| 일차 | 추가로 입력할 명령어 | 안 하면 |
|---|---|---|
| 1 | 없음 | - |
| 2 | `export DIFFUSION_MODEL_ID="stabilityai/sd-turbo"` | Diffusion 코드(`00_check_day02.py`, `04_diffusion_generate.py`)에서 "DIFFUSION_MODEL_ID가 설정되지 않았습니다" 오류. DCGAN·WGAN-GP는 영향 없음 |
| 3 | 없음 | - |
| 4 | 없음 (`OPENCV_IO_ENABLE_OPENEXR=1`은 activate할 때 자동 설정) | - |
| 5 | 없음 | - |

- 확인: `which python` → `.../subject11_synthetic_data/.venv/bin/python`, `echo $DIFFUSION_MODEL_ID` → 값이 나오면 설정된 상태
- 실행 옵션: 1·2일차 `--dataset apple|banana`, 3·4일차 `--asset-set main|challenge`
- 4일차 렌더링 스크립트는 `python`이 아니라 `blenderproc run scripts/...`로 실행합니다.

---

## 3. 위치

| 항목 | 위치 |
|---|---|
| 프로젝트 | WSL `~/ai_vision/subject11_synthetic_data` (Windows: `\\wsl.localhost\Ubuntu\home\user1\ai_vision\subject11_synthetic_data`) |
| VS Code | `code --remote wsl+Ubuntu /home/user1/ai_vision/subject11_synthetic_data` (인터프리터는 `.vscode/settings.json`에서 `.venv`로 지정) |
| 수업 노트 | Obsidian `D:\Obsidian_vault\vault-vision-ai-class\교과 11 합성데이터분석\5일 수업\N일차_*.md` (강사님 GitHub `handgonpo/Vision_AI_Class`와 동일) |
| 수업 자료 | 카카오톡 `Documents\카카오톡 받은 파일\교과11_합성데이터_2026_12_1(화요일)`, `Downloads\3·4·5일차 데이터` |
| SD-Turbo 모델 | `~/.cache/huggingface/hub/models--stabilityai--sd-turbo` (4.9GB, 미리 받아 둠) |
| Blender | `~/blender/blender-3.5.1-linux-x64` (BlenderProc가 설치) |

---

## 4. 수업 노트와 다르게 한 것

### 한눈에 보기

| 항목 | 노트 | 이 프로젝트 | 왜 |
|---|---|---|---|
| Python | 3.14 (`python3.14` 경로) | **3.12** | 교과 10·12와 통일, 라이브러리 호환성. 3.14가 안 돼서가 아님 |
| 패키지 목록 | `requirements.txt`, `requirements_day02/04/05.txt` | **`pyproject.toml` 하나** + `uv.lock` | 교과 10·12 방식. 기록용 requirements도 만들지 않기로 결정 (2026-12-01, 사용자) |
| 설치 명령 | `pip install -r ...` | `uv sync` (추가는 `uv add 이름`) | 노트의 requirements 단계는 건너뜀 (이미 설치됨) |
| 가상환경 경로 | 3·5일차: `../day01_image_aug_vae/.venv` | **`../.venv`** | 노트 오타. 1·2·4일차 노트처럼 루트 `.venv` 하나 |
| 프로젝트 경로 | `~/project11`, `~/ai_visionproject11` 섞임 | `~/ai_vision/subject11_synthetic_data` | 노트 오타 |
| `.gitignore` | 일차 폴더마다 | **루트 하나** (`**/reports/...` 형식) | 루트에서 하위 폴더에 적용하려면 `**/` 필요 |
| EXR 설정 (4일차) | 터미널마다 `export OPENCV_IO_ENABLE_OPENEXR=1` | activate에 넣어 자동 | 반복 입력 방지 |
| 4일차 노트 경로 | `.../lib/python3.14/site-packages/...` | `.../lib/python3.12/site-packages/...` | Python 버전 차이 |

### 패키지 관리 (uv) 주의

- `pyproject.toml`: 필요한 라이브러리 목록 (일차별 주석). `uv.lock`: 실제 설치된 정확한 버전 (직접 수정하지 않음).
- `uv sync`는 목록에 없는 패키지를 **지웁니다**. `pip install`로만 넣은 패키지는 사라질 수 있으니 계속 쓸 것은 `uv add`로 추가합니다.
- uv로 만든 venv에는 원래 pip이 없어서 노트의 `pip` 명령이 시스템 Python 3.14로 실행되는 문제가 있었습니다. `[dependency-groups] dev`에 `pip`을 넣어 해결했고, 노트의 `pip freeze` 등은 그대로 쓸 수 있습니다 (`which pip` → `.venv/bin/pip`).

### 4일차 BlenderProc 2.7.0 수정 (노트 18장 내용, 미리 적용)

| | 수정 | 상태 |
|---|---|---|
| ① imageio | `.venv/lib/python3.12/site-packages/blenderproc/python/utility/DefaultConfig.py`: `"imageio==2.9.0"` → `"imageio==2.37.4"` + `blenderproc pip install 'imageio==2.37.4'` | 완료 |
| ② EXR | `.venv/bin/activate` 끝에 `export OPENCV_IO_ENABLE_OPENEXR=1` | 완료 |
| ③ NumPy | 같은 폴더 `Utility.py`의 `map_back_from_equally_spaced_equidistant_values()`에서 `values -= block_length // 2` 앞에 `values = values.astype(np.float64, copy=True)` | 완료 |
| BOP Toolkit | `blenderproc pip install "git+https://github.com/thodan/bop_toolkit"` (첫 렌더링 때 자동 설치되는 것을 미리) | 완료 |

- `blenderproc quickstart` 성공 (GPU). 실제 YCB-V 렌더링은 아직 안 해봄 → 수정 효과는 4일차 첫 렌더링 때 최종 확인.
- `uv sync`만으로는 수정이 유지됩니다 (확인함). **`.venv`를 지우고 새로 만들면 ①②③을 다시 적용**합니다.
- BlenderProc가 `bop-toolkit` 이름으로 설치 여부를 확인하는데 실제 이름은 `bop_toolkit_lib`이라, 렌더링할 때마다 "Installing pip package bop-toolkit"이 나오며 GitHub에서 다시 설치를 시도할 수 있습니다. 정상이며 인터넷 연결이 필요합니다.
- `libsm6`은 이미 설치되어 있어 노트의 `sudo apt install -y libsm6`은 필요 없습니다.

### 일차별 메모

- **1일차**: Banana 원본 폴더명이 `Trainning` (오타 그대로). 스크립트는 노트 코드를 수정 없이 옮김.
- **2일차**
  - `day02_notes.md` 양식에 강사님 결과가 미리 적혀 있어 실제 값으로 고쳐 씀 (예: QA Total 노트 39 → 실제 40, Smoke Test 이미지 포함).
  - 같은 Prompt·Seed는 픽셀까지 같은 이미지가 나옴 (Apple 결과가 노트 사진과 거의 같게 재현됨).
  - `05_domain_gap_review.py`는 사람이 채우는 빈 검수표를 만듦. 노트 지시대로 대표 이미지만 채움 (Apple 19행, Banana 18행).
  - `04_diffusion_generate.py`를 같은 tag로 다시 실행하면 이미지는 덮어쓰고 `diffusion_metadata.csv`에는 행이 추가됨 → 중복 행 주의.
  - diffusers 경고(`safety_checker=None`, `torch_dtype` deprecated)는 노트 코드 그대로라 무시.
- **3일차**
  - `day03_student_data/` 안의 `원본/` 폴더도 함께 복사됨 (수업에서는 `main/`, `challenge/`만 사용).
  - 스크립트 01~06은 노트 코드를 수정 없이 옮김 (`common`, `00_check`도 노트와 동일함을 확인). Single·`synthetic_00023` Metadata가 노트 값과 같게 재현됨.
  - 노트의 일차별 `README.md`·`.gitignore`는 만들지 않음 → 루트 README의 Day 03 절과 루트 `.gitignore` 사용 (1·2일차와 같은 방식). `reports/**/*.csv`는 루트 `.gitignore`에서 이미 제외.
  - `06_make_qa_report.py`를 다시 실행해도 기존 Human QA CSV는 덮어쓰지 않음. `--overwrite`는 쓰지 말 것 (작성한 판정이 지워짐).
  - 같은 `--tag`로 `03_generate_cutpaste_dataset.py`를 다시 실행하면 이미지·Label·Metadata를 덮어씀.
- **4일차**: `*:Zone.Identifier` 파일은 원래 0개.
- **5일차**: `classes.txt`는 제공 데이터에 이미 있음 (노트의 `cat > classes.txt` 단계 불필요). `yolo11n-pose.pt`는 교과 10에서 복사.
- 비대화형으로 실행할 때는 `export MPLBACKEND=Agg` (VS Code 터미널에서는 보통 필요 없음).

---

## 5. 버전

| 항목 | 버전 |
|---|---|
| Python | 3.12.15 (`.venv`) / WSL 시스템 3.14.4 |
| PyTorch / TorchVision | 2.15.0+cu132 / 0.29.2+cu132 |
| OpenCV / NumPy / Pandas / Pillow | 5.1.0 / 2.5.5 / 3.1.2 / 13.0.0 |
| Diffusers / Transformers / Accelerate | 0.43.0 / 5.24.1 / 1.16.0 |
| BlenderProc / Blender | 2.7.0 / 3.5.1 |
| Ultralytics | 8.4.224 |

전체 목록은 `uv.lock` 또는 `pip freeze`.

---

## 6. Git / GitHub

- 로컬 저장소: 이 폴더, `main` 브랜치. 커밋 메시지 `Day NN: 내용` (교과 10 방식).
- 이 저장소에는 remote가 없고, 수업 저장소 모음 `~/vision-ai-lab` (GitHub `wlgptjd333/vision-ai-lab`, public)에 subtree로 반영합니다.

```bash
# 1) 이 프로젝트에서 커밋
cd ~/ai_vision/subject11_synthetic_data
git add -A && git commit -m "Day NN: ..."

# 2) vision-ai-lab에 반영 후 푸시
cd ~/vision-ai-lab
git pull --ff-only
git subtree pull --prefix=subject11_synthetic_data ~/ai_vision/subject11_synthetic_data main -m "Merge subject11_synthetic_data: Day NN ..."
git push origin main
```

- `vision-ai-lab/README.md`의 교과 표에 교과 11 행이 있습니다. 진도가 크게 바뀌면 그 행 설명도 갱신합니다.
- 데이터, 생성 이미지, 모델 가중치는 올리지 않습니다. `reports/`의 작은 CSV·md는 올립니다.

---

## 7. 작업 기록

| 날짜 | 내용 |
|---|---|
| 2026-12-01 | 카카오톡 자료를 Obsidian 볼트에 정리 (이미지 9장·PDF 추가, 1일차 데이터는 볼트 Git에서 제외) |
| 2026-12-01 | 프로젝트 생성 (uv, Python 3.12), Day 01 전체 실행·노트 작성, vision-ai-lab subtree 병합 |
| 2026-12-01 | Day 02~05 폴더·데이터 배치, 라이브러리 설치, BlenderProc 수정·quickstart·bop_toolkit, SD-Turbo 다운로드, 00_check 전부 READY |
| 2026-12-01 | `.venv`에 pip 추가, 인수인계 문서 작성 |
| 2026-12-01 | Day 02 전체 실행 (Apple·Banana), 검수표·노트 작성 |
| 2026-12-01 | README(소개·실행·결과)와 HANDOFF(진도·명령어·노트와 다른 점) 역할 분리 정리 |
| 2026-12-02 | Day 03 전체 실행 (main 120장, Challenge rot15·rot30 90장씩, Automatic QA 모두 PASS), Human QA(main 20장, Challenge 15장씩)·`day03_notes.md`·`challenge_notes.md` 작성 |
