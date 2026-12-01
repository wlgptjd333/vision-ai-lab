# 교과 11 인수인계 (HANDOFF)

이 프로젝트를 이어서 작업하는 사람·AI가 처음에 읽는 문서입니다.
**수업 노트와 실제 환경이 다른 점, 현재 진도, 주의사항**을 모았습니다.

> **규칙: 작업을 마칠 때마다 이 문서의 "현재 진도"와 "작업 기록"을 갱신합니다.**
> 노트와 다르게 처리한 것이 생기면 "노트와 다른 점"에 추가합니다.

마지막 갱신: 2026-12-01 (Day 01·02 완료, Day 03~05 환경·데이터 준비 완료)

---

## 1. 기본 정보

| 항목 | 값 |
|---|---|
| 프로젝트 위치 | WSL Ubuntu `~/ai_vision/subject11_synthetic_data` (= `/home/user1/ai_vision/subject11_synthetic_data`) |
| Windows에서 열기 | `\\wsl.localhost\Ubuntu\home\user1\ai_vision\subject11_synthetic_data` |
| VS Code | `code --remote wsl+Ubuntu /home/user1/ai_vision/subject11_synthetic_data` (인터프리터는 `.vscode/settings.json`에서 `.venv`로 지정) |
| 수업 노트 (원본) | Obsidian `D:\Obsidian_vault\vault-vision-ai-class\교과 11 합성데이터분석\5일 수업\N일차_*.md` |
| 수업 자료 원본 | 카카오톡 `C:\Users\user1\Documents\카카오톡 받은 파일\교과11_합성데이터_2026_12_1(화요일)`, 다운로드 `C:\Users\user1\Downloads\3·4·5일차 데이터` |
| GitHub | 별도 저장소 없음. `vision-ai-lab` 저장소의 `subject11_synthetic_data/` 폴더로 subtree 병합 (아래 7장) |
| GPU | NVIDIA GeForce RTX 3060 12GB, PyTorch CUDA 사용 가능 |

## 2. 매번 입력하는 명령어 (터미널을 새로 열 때마다)

`export`나 `source`로 설정한 값은 **그 터미널 창에서만** 유지됩니다. 터미널을 닫거나 새 탭을 열면 다시 입력합니다.

### 공통 (모든 일차)

```bash
cd ~/ai_vision/subject11_synthetic_data
source .venv/bin/activate          # 모든 일차가 루트 .venv 하나를 같이 씀
cd dayNN_xxx                       # 해당 일차 폴더로 이동한 뒤 scripts/ 실행
```

정상 확인: 프롬프트 앞에 `(subject11-synthetic-data)` 또는 `(.venv)` 표시, `which python` → `.../subject11_synthetic_data/.venv/bin/python`

### 일차별 추가

| 일차 | 추가로 입력할 명령어 | 안 하면 |
|---|---|---|
| 1 | 없음 | - |
| 2 | `export DIFFUSION_MODEL_ID="stabilityai/sd-turbo"` | `00_check_day02.py`, `04_diffusion_generate.py`에서 "DIFFUSION_MODEL_ID가 설정되지 않았습니다" 오류 (DCGAN·WGAN-GP는 영향 없음) |
| 3 | 없음 | - |
| 4 | 없음 (`OPENCV_IO_ENABLE_OPENEXR=1`은 activate할 때 자동 설정됨) | - |
| 5 | 없음 | - |

확인 방법: `echo $DIFFUSION_MODEL_ID`, `echo $OPENCV_IO_ENABLE_OPENEXR` → 값이 출력되면 설정된 상태.

> 새로 매번 입력해야 하는 명령어가 생기면 **이 표에 먼저 추가**합니다.

### 일차별 실행 위치

| 일차 | 폴더 | 실행 방식 |
|---|---|---|
| 1 | `day01_image_aug_vae/` | `python scripts/0N_*.py --dataset apple` (Mini Challenge는 `banana`) |
| 2 | `day02_generative_models/` | `python scripts/0N_*.py --dataset apple` / `banana` |
| 3 | `day03_detection_cutpaste/` | `python scripts/0N_*.py --asset-set main` / `challenge` |
| 4 | `day04_3d_segmentation/` | 일반: `python scripts/...`, 렌더링: `blenderproc run scripts/...` (`--asset-set main` / `challenge`) |
| 5 | `day05_keypoint_sequence/` | `python scripts/0N_*.py` (main / challenge 옵션은 노트 참고) |

---

## 3. 노트와 다른 점 (중요)

### 3-1. Python 버전: 노트 3.14 → 실제 3.12

- WSL 시스템 `python3`은 3.14.4이고, 4일차 노트의 경로도 `python3.14`입니다.
- 이 프로젝트의 `.venv`는 **Python 3.12.15**입니다 (`.python-version`).
- 이유: 기존 교과 10·12 프로젝트와 맞추고, 라이브러리 호환성을 안정적으로 하려고 선택. 3.14가 안 돼서가 아님.
- 영향: 노트에 `python3.14`가 들어간 경로는 **`python3.12`로 바꿔서** 사용.
  - 예: `$VIRTUAL_ENV/lib/python3.14/site-packages/...` → `$VIRTUAL_ENV/lib/python3.12/site-packages/...`

### 3-2. 패키지 관리: `requirements*.txt` → `pyproject.toml` + `uv.lock`

노트에서는 일차마다 `requirements.txt`, `requirements_day02.txt`, `requirements_day04.txt`, `requirements_day05.txt`를 만들지만,
이 프로젝트는 **루트 `pyproject.toml` 하나에 일차별 주석으로 모두 적었습니다** (교과 10부터 쓰는 uv 방식).

| 노트 파일 | 실제 위치 |
|---|---|
| `requirements.txt` (1일차) | `pyproject.toml`의 `# Day 1` 아래 |
| `requirements_day02.txt` | `pyproject.toml`의 `# Day 2` 아래 (diffusers, transformers, accelerate, safetensors) |
| `requirements_day04.txt` | `pyproject.toml`의 `# Day 4` 아래 (blenderproc==2.7.0, h5py) |
| `requirements_day05.txt` | `pyproject.toml`의 `# Day 5` 아래 (ultralytics, scikit-learn, joblib) |

- 노트의 `requirements_dayXX.txt`는 **만들지 않았습니다.** 수업 중 이 단계가 나오면 이미 설치되어 있으므로 건너뜁니다.
- **결정 (2026-12-01, 사용자)**: 노트와 맞추기 위한 기록용 `requirements*.txt`도 만들지 않고 `pyproject.toml` 하나로 유지합니다. 같은 목록이 두 곳에 생겨 어긋나는 것을 막기 위함. 다른 AI도 이 파일들을 새로 만들지 않습니다.
- 참고: 가상환경 하나를 5일 동안 같이 쓰는 것은 노트(강사님) 방식, 목록을 `pyproject.toml`로 관리하는 것은 교과 10·12에 맞춘 이 프로젝트의 선택입니다.
- `uv.lock`: 실제 설치된 정확한 버전 기록. 직접 수정하지 않습니다.
- `uv sync`: `pyproject.toml`/`uv.lock` 대로 `.venv`를 맞추는 명령. **목록에 없는 패키지는 지웁니다.**
- 새 패키지 추가는 `uv add 패키지명` (pyproject.toml과 uv.lock이 같이 갱신됨).
- `pip install`로 넣은 패키지는 다음 `uv sync` 때 지워질 수 있음 → 계속 쓸 패키지는 `uv add`로 추가.

### 3-3. `.venv` 안의 pip

- uv로 만든 venv에는 원래 pip이 없어서, 노트의 `pip install` / `pip freeze`가 **시스템 pip(Python 3.14)** 으로 실행되는 문제가 있었습니다.
- 해결: `pyproject.toml`의 `[dependency-groups] dev`에 `pip`을 넣어 `.venv/bin/pip`이 생기게 함.
- 확인: `which pip` → `.../subject11_synthetic_data/.venv/bin/pip` 이어야 정상.
- `pip freeze > reports/environment_freeze_dayXX.txt` 같은 노트 명령은 그대로 사용 가능.

### 3-4. 가상환경 활성화 경로

- 1·2·4일차 노트: `source ../.venv/bin/activate` → **맞음**.
- 3·5일차 노트: `source ../day01_image_aug_vae/.venv/bin/activate` → **틀림** (그 위치에 venv 없음). `source ../.venv/bin/activate` 사용.
- 노트에 `~/project11/...`, `~/ai_visionproject11/...` 경로가 섞여 있음 → 모두 `~/ai_vision/subject11_synthetic_data/...`로 읽습니다.

### 3-5. BlenderProc 2.7.0 호환성 수정 (4일차 노트 18장 내용, 미리 적용함)

| | 내용 | 적용 상태 |
|---|---|---|
| ① imageio | `.venv/lib/python3.12/site-packages/blenderproc/python/utility/DefaultConfig.py`의 `"imageio==2.9.0"` → `"imageio==2.37.4"` + `blenderproc pip install 'imageio==2.37.4'` | 완료 |
| ② EXR | `export OPENCV_IO_ENABLE_OPENEXR=1` | **`.venv/bin/activate` 끝에 추가** → 활성화하면 자동 설정 (노트는 매번 입력) |
| ③ NumPy | 같은 폴더 `Utility.py`의 `map_back_from_equally_spaced_equidistant_values()`에서 `values -= block_length // 2` 앞에 `values = values.astype(np.float64, copy=True)` 추가 | 완료 |

- `blenderproc quickstart` 성공 (GPU 렌더링 확인). Blender 3.5.1은 `~/blender/blender-3.5.1-linux-x64` (1.8GB).
- 실제 YCB-V 렌더링(`02_render_single_scene.py`)은 아직 안 해봄 → 수정 효과는 4일차 첫 렌더링 때 최종 확인.
- **`.venv`를 지우고 다시 만들면 ①③과 ②(activate 수정)가 사라짐** → 이 표대로 다시 적용. (`uv sync`만으로는 유지됨, 확인함)
- BOP Toolkit: 첫 BOP 렌더링 때 BlenderProc가 `git+https://github.com/thodan/bop_toolkit`을 Blender 내부 Python에 자동 설치함 → **미리 설치해 둠** (`blenderproc pip install "git+https://github.com/thodan/bop_toolkit"`). 설치 후에도 imageio는 2.37.4 유지 확인.
  - BlenderProc는 패키지 이름 `bop-toolkit`으로 설치 여부를 확인하는데 실제 이름은 `bop_toolkit_lib`이라, 렌더링할 때마다 GitHub에서 다시 설치를 시도할 수 있음 → 인터넷 연결 필요. 렌더링 시작 전 "Installing pip package bop-toolkit" 메시지가 나와도 정상.
- `libsm6`은 이미 설치되어 있음 (노트의 `sudo apt install -y libsm6` 불필요).
- 참고: `blenderproc`를 import하는 코드는 `python`이 아니라 `blenderproc run`으로 실행해야 함.

### 3-6. 2일차 Diffusion 모델 지정

- 2일차 Diffusion 코드(`00_check_day02.py`, `04_diffusion_generate.py`)는 환경변수 `DIFFUSION_MODEL_ID`를 읽습니다. 없으면 오류.
- 터미널마다 실행: `export DIFFUSION_MODEL_ID="stabilityai/sd-turbo"` (노트와 동일, activate에는 넣지 않음. 2장 "매번 입력하는 명령어" 표에도 있음)
- SD-Turbo는 `~/.cache/huggingface/hub/models--stabilityai--sd-turbo`에 미리 받아둠 (4.9GB) → 수업 때 다운로드 없음.

### 3-6b. 2일차 실행 중 확인한 것

- **수업 범위 (2026-12-01, 강사님 공지)**: Hugging Face 관련 내용(SD-Turbo Diffusion, `04_diffusion_generate.py`의 Prompt·Seed 생성)은 **수업에서 건너뜀**. 이 프로젝트에서는 수업 전에 이미 실행해 둔 상태 (`results/*/diffusion/`, `reports/*/diffusion_metadata.csv`, 노트의 Diffusion 항목) → 참고용 추가 실습으로 취급. 지우지 않음. 수업에서 다룬 범위는 DCGAN·WGAN-GP 중심.

- `day02_notes.md` 양식에는 강사님 실행 결과가 미리 적혀 있음 → 실제 실행 값으로 고쳐 씀 (예: QA Total은 노트 39, 실제 40. `base_seed42` Smoke Test 이미지까지 QA에 포함되기 때문).
- 같은 Prompt·Seed 생성은 픽셀까지 동일함을 확인 (fp16, RTX 3060). Apple 결과가 노트 사진과 거의 같게 재현됨.
- `05_domain_gap_review.py`는 사람이 채우는 빈 검수표를 만듦. 노트 지시대로 대표 이미지만 채움 (Apple 19행, Banana 18행).
- `04_diffusion_generate.py`는 같은 tag로 다시 실행하면 이미지를 덮어쓰고 `diffusion_metadata.csv`에는 행이 추가됨 → 재실행 시 중복 행 주의.
- diffusers 경고(`safety_checker=None`, `torch_dtype` deprecated)는 노트 코드 그대로라 무시해도 됨.
- `reports/*/` CSV(Loss, Metadata, 검수표, QA)는 작아서 Git에 포함 (노트의 2일차 `.gitignore`도 reports를 제외하지 않음).

### 3-7. `.gitignore`

- 노트는 일차 폴더마다 `.gitignore`를 만들지만, 실제로는 **루트 `.gitignore` 하나**에 1~5일차 규칙을 합쳤습니다.
- 루트에 있으므로 `reports/...` 규칙은 `**/reports/...`로 써야 하위 일차 폴더에 적용됩니다 (1일차 때 실제로 겪은 문제).
- 일차 폴더 안에 `.gitignore`를 새로 만들 필요 없음.

### 3-8. 데이터 배치 관련

- 1일차 Banana 원본 폴더명은 `mini_Challenge/Trainning/Banana 1` (오타 그대로). `data/banana/source_train/`에 넣음.
- 3일차 `day03_student_data/` 안의 `원본/` 폴더도 함께 복사됨 (수업에서는 `main/`, `challenge/`만 사용).
- 4일차 `*:Zone.Identifier` 파일은 원래 0개였음.
- 5일차 `classes.txt`는 제공 데이터에 이미 있음 (노트의 `cat > classes.txt` 단계 내용과 동일, 다시 만들 필요 없음).
- 5일차 `models/yolo11n-pose.pt`는 교과 10 프로젝트에서 복사함.

### 3-9. 코드 작성 방식

- 스크립트는 노트의 `**파일: \`경로\`**` 아래 코드 블록을 **그대로** 옮겼습니다 (수정 없음).
- 비대화형으로 실행할 때는 `export MPLBACKEND=Agg` 사용 (VS Code 터미널에서는 필요 없을 수 있음).

---

## 4. 버전

| 항목 | 버전 |
|---|---|
| Python | 3.12.15 (`.venv`) / WSL 시스템 3.14.4 |
| PyTorch / TorchVision | 2.15.0+cu132 / 0.29.2+cu132 |
| OpenCV / NumPy / Pandas / Pillow | 5.1.0 / 2.5.5 / 3.1.2 / 13.0.0 |
| Diffusers / Transformers / Accelerate / Safetensors | 0.43.0 / 5.24.1 / 1.16.0 / 0.8.0 |
| BlenderProc / Blender | 2.7.0 / 3.5.1 |
| Ultralytics | 8.4.224 |
| uv | `~/.local/bin/uv` |

정확한 전체 목록은 `uv.lock` 또는 `pip freeze`.

---

## 5. 현재 진도

| 일차 | 폴더 | 상태 |
|---|---|---|
| 1 | `day01_image_aug_vae/` | **완료**. 00~07 전체 실행, Apple 본 실습 + Banana Mini Challenge, `day01_notes.md`·`challenge_notes.md` 작성 |
| 2 | `day02_generative_models/` | **완료**. 00~06 전체 실행 (Apple 15 Epoch, Banana 5 Epoch), Domain Gap 검수표 대표 이미지 기록, `day02_notes.md`·`challenge_notes.md` 작성 |
| 3 | `day03_detection_cutpaste/` | **준비만**. 데이터 배치, `src/day03_common.py`, `scripts/00_check_day03.py` (main·challenge READY) |
| 4 | `day04_3d_segmentation/` | **준비만**. 데이터 배치, BlenderProc 설치·수정·quickstart, `src/day04_common.py`, `scripts/00_check_day04.py` (main·challenge READY) |
| 5 | `day05_keypoint_sequence/` | **준비만**. 데이터 배치, YOLO Pose 모델 복사, `src/day05_common.py`, `scripts/00_check_day05.py` (main·challenge READY) |

### 남은 작업 (수업 당일에 사용자와 함께 진행)

- Day 03: `01_preview_assets.py` ~ `06_make_qa_report.py`, Human QA CSV, `day03_notes.md`
- Day 04: `01_preview_real_reference.py` ~ `09_compare_experiments.py`, `day04_notes.md`
- Day 05: `01_extract_keypoints.py` ~ `06_compare_baseline_augmented.py`, `day05_notes.md`, `final_reflection.md`, `failure_cases.md`

사용자 요청: **실습 코드와 노트 빈칸은 미리 만들지 않고 그날 수업 때 진행**합니다 (학습 목적).

### 1일차 결과 요약

| | Apple Red 1 | Banana 1 |
|---|---|---|
| Train / Val / Test | 419 / 73 / 164 | 417 / 73 / 166 |
| Augmented | 838 (Rotation ±10°) | 834 (Rotation ±10°, 15°와 비교 후 선택) |
| VAE Val Loss (10 epoch, latent 32) | 0.0085 (100 epoch: 0.0027) | 0.0121 (latent 16: 0.0301) |
| Automatic QA / Leakage | 838/838 PASS / PASS | 834/834 PASS / PASS |

- 주의: 1·2일차 Human QA 판단, Domain Gap 검수표, Seed 선택 근거는 **Claude가 결과 이미지를 보고 작성**한 것. 사용자가 직접 확인·수정 권장.

---

## 6. 작업할 때 지킬 것

- 수업 노트 흐름을 따르되, 경로·환경·Git은 기존 프로젝트(교과 9·10·12) 방식을 따릅니다. 노트와 100% 똑같을 필요 없음.
- 데이터, 생성 이미지, 모델 가중치는 Git에 올리지 않습니다.
- 노트와 다르게 처리한 것은 이 문서 3장에 추가합니다.

## 7. Git / GitHub

- 로컬 저장소: 이 폴더(루트)에서 `main` 브랜치. 커밋 메시지 형식 `Day NN: 내용` (교과 10 방식).
- 원격: 이 저장소에는 remote 없음. 수업 저장소 모음 `~/vision-ai-lab` (GitHub `wlgptjd333/vision-ai-lab`, public)에 subtree로 반영:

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

- `vision-ai-lab/README.md`의 교과 표와 subtree 표에 `subject11_synthetic_data` 행이 있음. 큰 진도 변화가 있으면 그 행 설명도 갱신.

---

## 8. 작업 기록

| 날짜 | 내용 |
|---|---|
| 2026-12-01 | 카카오톡 자료를 Obsidian 볼트에 정리 (노트 동일, 이미지 9장·PDF·1일차 데이터 추가) |
| 2026-12-01 | 프로젝트 생성 (uv, Python 3.12), Day 01 전체 실행·노트 작성, Git 커밋, vision-ai-lab subtree 병합·푸시 |
| 2026-12-01 | Day 02~05 폴더·데이터 배치, 라이브러리 설치, BlenderProc 수정·quickstart, SD-Turbo 다운로드, 00_check 전부 READY |
| 2026-12-01 | `.venv`에 pip 추가 (dev group), 이 인수인계 문서 작성 |
| 2026-12-01 | Day 02 전체 실행 (Apple·Banana), 검수표·노트 작성, README Day 02 섹션 추가 |
| 2026-12-01 | 강사님 공지: 2일차 Hugging Face(Diffusion) 부분은 수업에서 건너뜀 → 이미 만든 결과는 참고용으로 유지 |
| 2026-12-01 | HANDOFF에 매번 입력하는 명령어 표 추가, pyproject 단일 관리 결정 기록, 4일차 bop_toolkit 미리 설치 |
