from __future__ import annotations

import argparse
import csv
import math
import random
import sys
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.day03_common import (
    asset_paths,
    experiment_paths,
    list_images,
    read_classes,
    reset_directory,
)


# --------------------------------------------------
# 1. 실행 옵션
# --------------------------------------------------

def parse_args():
    parser = argparse.ArgumentParser(
        description="Generate balanced Cut-Paste images, YOLO labels, and metadata."
    )

    parser.add_argument(
        "--asset-set",
        default="main",
        choices=["main", "challenge"],
    )

    parser.add_argument(
        "--tag",
        default="baseline",
    )

    parser.add_argument(
        "--count",
        type=int,
        default=120,
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=42,
    )

    parser.add_argument(
        "--scale-min",
        type=float,
        default=0.08,
    )

    parser.add_argument(
        "--scale-max",
        type=float,
        default=0.22,
    )

    parser.add_argument(
        "--rotation",
        type=float,
        default=15.0,
    )

    return parser.parse_args()


# --------------------------------------------------
# 2. 객체 PNG의 투명 여백 제거
# --------------------------------------------------

def crop_to_alpha(image: Image.Image):
    image = image.convert("RGBA")

    alpha = image.getchannel("A")
    bbox = alpha.getbbox()

    if bbox is None:
        return None

    return image.crop(bbox)


# --------------------------------------------------
# 3. Pixel BBox → YOLO BBox 변환
# --------------------------------------------------

def to_yolo(
    x1,
    y1,
    x2,
    y2,
    image_width,
    image_height,
):
    x_center = (
        ((x1 + x2) / 2) / image_width
    )

    y_center = (
        ((y1 + y2) / 2) / image_height
    )

    width = (
        (x2 - x1) / image_width
    )

    height = (
        (y2 - y1) / image_height
    )

    return (
        x_center,
        y_center,
        width,
        height,
    )


# --------------------------------------------------
# 4. Batch 생성
# --------------------------------------------------

def main() -> None:
    args = parse_args()

    # 실행 조건 검사
    if args.count < 1:
        raise ValueError(
            "--count는 1 이상이어야 합니다."
        )

    if not (
        0 < args.scale_min
        <= args.scale_max
        < 1
    ):
        raise ValueError(
            "Scale 범위는 0 < min <= max < 1이어야 합니다."
        )

    if not (
        math.isfinite(args.scale_min)
        and math.isfinite(args.scale_max)
    ):
        raise ValueError(
            "Scale 값은 유한한 숫자여야 합니다."
        )

    if (
        not math.isfinite(args.rotation)
        or args.rotation < 0
    ):
        raise ValueError(
            "--rotation은 0 이상의 유한한 숫자여야 합니다."
        )

    # Source 및 출력 경로
    source = asset_paths(
        args.asset_set
    )

    output = experiment_paths(
        args.asset_set,
        args.tag,
    )

    # Class 목록
    classes = read_classes()

    if not classes:
        raise RuntimeError(
            "classes.txt에 Class가 없습니다."
        )

    # Background 목록
    backgrounds = sorted(
        list_images(source["backgrounds"]),
        key=lambda p: p.name,
    )

    if not backgrounds:
        raise RuntimeError(
            "Background가 없습니다."
        )

    # Class별 Object PNG 목록
    object_map = {}

    for class_name in classes:
        files = sorted(
            list_images(
                source["objects"] / class_name
            ),
            key=lambda p: p.name,
        )

        if not files:
            raise RuntimeError(
                f"{class_name} Object가 없습니다."
            )

        object_map[class_name] = files

    # 출력 폴더 초기화
    # 같은 tag로 재실행하면 기존 이미지와 Label이 삭제됩니다.
    reset_directory(
        output["images"]
    )

    reset_directory(
        output["labels"]
    )

    output["report"].mkdir(
        parents=True,
        exist_ok=True,
    )

    # Class 생성 개수를 균형 있게 구성
    schedule_rng = random.Random(
        args.seed
    )

    class_schedule = [
        classes[index % len(classes)]
        for index in range(args.count)
    ]

    schedule_rng.shuffle(
        class_schedule
    )

    rows = []

    # --------------------------------------------------
    # 5. 이미지 생성 반복
    # --------------------------------------------------

    for sample_index, class_name in enumerate(
        class_schedule
    ):
        class_id = classes.index(
            class_name
        )

        # 이미지마다 고정된 Seed
        sample_seed = (
            args.seed * 100_000
            + sample_index
        )

        sample_rng = random.Random(
            sample_seed
        )

        # Background와 Object 선택
        background_path = sample_rng.choice(
            backgrounds
        )

        object_path = sample_rng.choice(
            object_map[class_name]
        )

        # 무작위 합성 조건
        scale = sample_rng.uniform(
            args.scale_min,
            args.scale_max,
        )

        rotation_unit = sample_rng.uniform(
            -1.0,
            1.0,
        )

        x_ratio = sample_rng.random()
        y_ratio = sample_rng.random()

        rotation = (
            rotation_unit * args.rotation
        )

        # 이미지 불러오기
        with Image.open(
            background_path
        ) as image:
            background = image.convert(
                "RGBA"
            )

        with Image.open(
            object_path
        ) as image:
            obj = image.convert(
                "RGBA"
            )

        # 객체 투명 여백 제거
        obj = crop_to_alpha(
            obj
        )

        if obj is None:
            raise RuntimeError(
                "보이는 Object Pixel이 없습니다: "
                f"{object_path}"
            )

        bg_width, bg_height = (
            background.size
        )

        obj_width, obj_height = (
            obj.size
        )

        # --------------------------------------------------
        # 6. 객체 Scale 계산 — 오류 수정 부분
        # --------------------------------------------------

        # 원래 요청한 Scale
        requested_width = max(
            8,
            int(bg_width * scale),
        )

        requested_ratio = (
            requested_width / obj_width
        )

        # 가로와 세로를 모두 고려한 안전한 Scale
        # 회전해도 배경 안에 들어가도록 대각선 길이 기준 사용
        diagonal = math.hypot(
            obj_width,
            obj_height,
        )

        safe_ratio = (
            0.90 * min(bg_width, bg_height)
        ) / diagonal

        # 요청 Scale과 안전 Scale 중 작은 값 적용
        ratio = min(
            requested_ratio,
            safe_ratio,
        )

        target_width = max(
            1,
            round(obj_width * ratio),
        )

        target_height = max(
            1,
            round(obj_height * ratio),
        )

        # 실제 적용된 Scale
        effective_scale = (
            target_width / bg_width
        )

        # 객체 크기 변경
        obj = obj.resize(
            (
                target_width,
                target_height,
            ),
            Image.Resampling.LANCZOS,
        )

        # --------------------------------------------------
        # 7. Rotation 적용
        # --------------------------------------------------

        obj = obj.rotate(
            rotation,
            expand=True,
            resample=Image.Resampling.BICUBIC,
        )

        # 회전 후 투명 여백 다시 제거
        obj = crop_to_alpha(
            obj
        )

        if obj is None:
            raise RuntimeError(
                "회전 후 보이는 Object Pixel이 없습니다: "
                f"{object_path}"
            )

        obj_width, obj_height = (
            obj.size
        )

        # 회전 후 크기 검사
        if (
            obj_width > bg_width
            or obj_height > bg_height
        ):
            raise RuntimeError(
                "Object가 Background 안에 들어가지 않습니다: "
                f"sample={sample_index + 1}, "
                f"object={object_path.name}"
            )

        # --------------------------------------------------
        # 8. 객체 위치와 Pixel BBox 계산
        # --------------------------------------------------

        max_x = (
            bg_width - obj_width
        )

        max_y = (
            bg_height - obj_height
        )

        x1 = round(
            max_x * x_ratio
        )

        y1 = round(
            max_y * y_ratio
        )

        x2 = x1 + obj_width
        y2 = y1 + obj_height

        # --------------------------------------------------
        # 9. Cut-Paste 합성
        # --------------------------------------------------

        composite = background.copy()

        composite.alpha_composite(
            obj,
            dest=(x1, y1),
        )

        # 생성 파일 이름
        stem = (
            f"synthetic_{sample_index + 1:05d}"
        )

        image_path = (
            output["images"]
            / f"{stem}.jpg"
        )

        label_path = (
            output["labels"]
            / f"{stem}.txt"
        )

        # 합성 JPG 저장
        composite.convert(
            "RGB"
        ).save(
            image_path,
            quality=95,
        )

        # --------------------------------------------------
        # 10. YOLO Label 자동 생성
        # --------------------------------------------------

        (
            x_center,
            y_center,
            bbox_width,
            bbox_height,
        ) = to_yolo(
            x1,
            y1,
            x2,
            y2,
            bg_width,
            bg_height,
        )

        label_text = (
            f"{class_id} "
            f"{x_center:.6f} "
            f"{y_center:.6f} "
            f"{bbox_width:.6f} "
            f"{bbox_height:.6f}"
        )

        label_path.write_text(
            label_text + "\n",
            encoding="utf-8",
        )

        # --------------------------------------------------
        # 11. Metadata 기록 — 오류 수정 부분
        # --------------------------------------------------

        rows.append(
            {
                "file": image_path.name,

                "asset_set": args.asset_set,

                "tag": args.tag,

                "background": background_path.name,

                "object": object_path.name,

                "class_id": class_id,

                "class_name": class_name,

                # 요청한 Scale
                "scale": round(
                    scale,
                    5,
                ),

                # 실제 적용된 Scale
                "effective_scale": round(
                    effective_scale,
                    5,
                ),

                "rotation_limit": args.rotation,

                "rotation_unit": round(
                    rotation_unit,
                    6,
                ),

                "rotation": round(
                    rotation,
                    3,
                ),

                "x_ratio": round(
                    x_ratio,
                    6,
                ),

                "y_ratio": round(
                    y_ratio,
                    6,
                ),

                "x1": x1,

                "y1": y1,

                "x2": x2,

                "y2": y2,

                "yolo_x_center": round(
                    x_center,
                    6,
                ),

                "yolo_y_center": round(
                    y_center,
                    6,
                ),

                "yolo_width": round(
                    bbox_width,
                    6,
                ),

                "yolo_height": round(
                    bbox_height,
                    6,
                ),

                "global_seed": args.seed,

                "sample_seed": sample_seed,

                "approved": "pending",
            }
        )

    # --------------------------------------------------
    # 12. Metadata CSV 저장
    # --------------------------------------------------

    metadata_path = (
        output["report"]
        / f"{args.tag}_metadata.csv"
    )

    with metadata_path.open(
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(
                rows[0].keys()
            ),
        )

        writer.writeheader()
        writer.writerows(rows)

    # --------------------------------------------------
    # 13. 생성 결과 출력
    # --------------------------------------------------

    print("=" * 60)
    print("Cut-Paste Dataset Generated")
    print("=" * 60)

    print(
        "Asset Set :", args.asset_set
    )

    print(
        "Tag       :", args.tag
    )

    print(
        "Generated :", len(rows)
    )

    print(
        "Images    :", output["images"]
    )

    print(
        "Labels    :", output["labels"]
    )

    print(
        "Metadata  :", metadata_path
    )


if __name__ == "__main__":
    main()
