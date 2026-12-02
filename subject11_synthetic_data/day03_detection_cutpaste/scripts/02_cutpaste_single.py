from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import (
    Image,
    ImageDraw,
)


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.day03_common import (
    asset_paths,
    read_classes,
)


def parse_args():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--asset-set",
        default="main",
        choices=[
            "main",
            "challenge",
        ],
    )

    parser.add_argument(
        "--background",
        default="bg_001.jpg",
    )

    parser.add_argument(
        "--class-name",
        default="drill",
    )

    parser.add_argument(
        "--object",
        default="drill_001.png",
    )

    parser.add_argument(
        "--scale",
        type=float,
        default=0.18,
    )

    parser.add_argument(
        "--rotation",
        type=float,
        default=10.0,
    )

    parser.add_argument(
        "--x-ratio",
        type=float,
        default=0.50,
    )

    parser.add_argument(
        "--y-ratio",
        type=float,
        default=0.50,
    )

    return parser.parse_args()


def crop_to_alpha(
    image: Image.Image,
) -> Image.Image:
    image = image.convert(
        "RGBA"
    )

    alpha = image.getchannel(
        "A"
    )

    bbox = alpha.getbbox()

    if bbox is None:
        raise RuntimeError(
            "보이는 Object Pixel이 없습니다."
        )

    return image.crop(
        bbox
    )


def to_yolo(
    x1,
    y1,
    x2,
    y2,
    image_width,
    image_height,
):
    x_center = (
        (x1 + x2) / 2
    ) / image_width

    y_center = (
        (y1 + y2) / 2
    ) / image_height

    width = (
        x2 - x1
    ) / image_width

    height = (
        y2 - y1
    ) / image_height

    return (
        x_center,
        y_center,
        width,
        height,
    )


def main() -> None:
    args = parse_args()

    if not 0 < args.scale < 1:
        raise ValueError(
            "--scale은 0과 1 사이여야 합니다."
        )

    if not 0 <= args.x_ratio <= 1:
        raise ValueError(
            "--x-ratio는 0~1이어야 합니다."
        )

    if not 0 <= args.y_ratio <= 1:
        raise ValueError(
            "--y-ratio는 0~1이어야 합니다."
        )

    paths = asset_paths(
        args.asset_set
    )

    classes = read_classes()

    if args.class_name not in classes:
        raise ValueError(
            f"알 수 없는 Class: "
            f"{args.class_name}"
        )

    class_id = classes.index(
        args.class_name
    )

    background_path = (
        paths["backgrounds"]
        / args.background
    )

    object_path = (
        paths["objects"]
        / args.class_name
        / args.object
    )

    if not background_path.exists():
        raise FileNotFoundError(
            background_path
        )

    if not object_path.exists():
        raise FileNotFoundError(
            object_path
        )

    background = Image.open(
        background_path
    ).convert("RGBA")

    obj = Image.open(
        object_path
    ).convert("RGBA")

    obj = crop_to_alpha(obj)

    bg_width, bg_height = (
        background.size
    )

    obj_width, obj_height = (
        obj.size
    )

    target_width = max(
        8,
        int(
            bg_width
            * args.scale
        ),
    )

    ratio = (
        target_width
        / obj_width
    )

    target_height = max(
        8,
        int(
            obj_height
            * ratio
        ),
    )

    obj = obj.resize(
        (
            target_width,
            target_height,
        ),
        Image.Resampling.LANCZOS,
    )

    obj = obj.rotate(
        args.rotation,
        expand=True,
        resample=(
            Image.Resampling.BICUBIC
        ),
    )

    obj = crop_to_alpha(obj)

    obj_width, obj_height = (
        obj.size
    )

    if (
        obj_width >= bg_width
        or obj_height >= bg_height
    ):
        raise RuntimeError(
            "Object가 Background보다 큽니다."
        )

    max_x = (
        bg_width
        - obj_width
    )

    max_y = (
        bg_height
        - obj_height
    )

    x1 = int(
        max_x
        * args.x_ratio
    )

    y1 = int(
        max_y
        * args.y_ratio
    )

    x2 = x1 + obj_width
    y2 = y1 + obj_height

    composite = background.copy()

    composite.alpha_composite(
        obj,
        dest=(x1, y1),
    )

    output_dir = (
        ROOT
        / "results"
        / args.asset_set
        / "single"
    )

    output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    image_path = (
        output_dir
        / "single_cutpaste.jpg"
    )

    label_path = (
        output_dir
        / "single_cutpaste.txt"
    )

    bbox_path = (
        output_dir
        / "single_cutpaste_bbox.jpg"
    )

    composite.convert(
        "RGB"
    ).save(
        image_path,
        quality=95,
    )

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

    visualized = composite.copy()

    draw = ImageDraw.Draw(
        visualized
    )

    draw.rectangle(
        [
            x1,
            y1,
            x2,
            y2,
        ],
        outline="red",
        width=4,
    )

    draw.text(
        (
            x1,
            max(
                0,
                y1 - 18,
            ),
        ),
        args.class_name,
        fill="red",
    )

    visualized.convert(
        "RGB"
    ).save(
        bbox_path,
        quality=95,
    )

    print(
        "Background:",
        background_path.name,
    )

    print(
        "Object    :",
        object_path.name,
    )

    print(
        "Class ID  :",
        class_id,
    )

    print(
        "Pixel BBox:",
        [
            x1,
            y1,
            x2,
            y2,
        ],
    )

    print(
        "YOLO Label:",
        label_text,
    )

    print(
        "Saved:",
        output_dir,
    )


if __name__ == "__main__":
    main()
