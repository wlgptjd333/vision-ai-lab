# subject11 · 3단계 실험 결과

## 본 단계 (`main`)

- 원본: 배경 JPG **20장**, 투명 객체 PNG **15장** (`drill`·`fire_extinguisher`·`wet_floor_sign`, 각 5장). 입력 검사 `READY`
- 한 장 합성: `bg_001.jpg` + `drill_001.png` (Scale 0.18, Rotation 10°, 중앙) → Pixel BBox `[692, 284, 927, 796]`, YOLO `0 0.499691 0.500000 0.145062 0.474074` (노트와 같은 값)
- Smoke Test: 6장 (`smoke`) 생성 후 진행
- Batch: **120장** (`baseline`), Class별 **40장**, Seed `42`, Scale `0.08~0.22`, Rotation `±15°`
- Automatic QA: **PASS 120 / FAIL 0** (파일·Label 형식·좌표 검사 결과)
- Human QA: 시각화한 앞 20장만 검수 → **승인 1 / 추가 검토 3 / 거절 16** (나머지 100장은 빈칸)
  - BBox는 20장 모두 객체에 정확히 맞고, 합성 경계(투명 영역)도 깨끗함
  - 거절 이유는 거의 같음: 하늘·수면·나무·산 같은 배경에 객체가 **떠 있거나**, 항공사진·탁상 사진처럼 **장면 축척과 맞지 않음**
  - 승인: `synthetic_00004.jpg` (도로 앞쪽 바닥에 놓인 드릴)
  - 추가 검토: `00003` (질감 배경, 표지판 측면 14° 기울어짐), `00018` (블록 위 소화기, 13° 기울어짐), `00019` (테이블 위 드릴, 반지에 비해 작음)

## Metadata로 생성 조건 추적

`synthetic_00023.jpg` → 배경 `bg_015.jpg`, 객체 `wet_floor_sign_003.png` (Class `2`), 요청 Scale `0.12645`, 적용 Scale `0.12593`, Rotation `-7.347°`, Pixel BBox `(579, 1360, 716, 1575)`, Sample Seed `4200022` (노트와 같은 값).

## Mini Challenge

Rotation `±15° / ±30°`의 수행·QA·비교·선택 근거는 [`reports/challenge/challenge_notes.md`](reports/challenge/challenge_notes.md)에 있습니다.

## 결론

**Cut-Paste는 합성 이미지와 YOLO Label을 함께 생성할 수 있지만, Automatic QA 통과만으로 학습 사용이 승인되는 것은 아닙니다.** 120장 모두 자동 검사를 통과했지만, 직접 본 20장 중 그대로 쓸 만한 이미지는 1장이었습니다. 배경을 무작위로 고르고 위치도 화면 전체에서 고르기 때문에, 객체가 바닥이 없는 곳에 떠 있는 경우가 대부분입니다. 바닥 영역에만 배치하거나 배경 종류를 객체에 맞게 고르는 조건이 필요합니다.

> Human QA 판정은 Claude가 시각화 이미지를 보고 기록했습니다. 직접 확인하고 수정하는 것을 권장합니다.
