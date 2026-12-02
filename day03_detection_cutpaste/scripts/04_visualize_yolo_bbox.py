from __future__ import annotations

import argparse
import sys
from pathlib import Path

import cv2


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.day03_common import (
    experiment_paths,
    read_classes,
    reset_directory,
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
        "--tag",
        default="baseline",
    )

    parser.add_argument(
        "--count",
        type=int,
        default=20,
    )

    return parser.parse_args()


def yolo_to_pixel(
    x_center,
    y_center,
    bbox_width,
    bbox_height,
    image_width,
    image_height,
):
    x_center *= image_width
    y_center *= image_height
    bbox_width *= image_width
    bbox_height *= image_height

    x1 = int(
        round(
            x_center
            - bbox_width / 2
        )
    )

    y1 = int(
        round(
            y_center
            - bbox_height / 2
        )
    )

    x2 = int(
        round(
            x_center
            + bbox_width / 2
        )
    )

    y2 = int(
        round(
            y_center
            + bbox_height / 2
        )
    )

    return (
        x1,
        y1,
        x2,
        y2,
    )


def main() -> None:
    args = parse_args()

    paths = experiment_paths(
        args.asset_set,
        args.tag,
    )

    classes = read_classes()

    reset_directory(
        paths["visualized"]
    )

    image_files = sorted(
        paths["images"].glob(
            "*.jpg"
        )
    )[: args.count]

    if not image_files:
        raise RuntimeError(
            "시각화할 이미지가 없습니다."
        )

    saved_count = 0

    for image_path in image_files:
        label_path = (
            paths["labels"]
            / (
                image_path.stem
                + ".txt"
            )
        )

        if not label_path.exists():
            continue

        image = cv2.imread(
            str(image_path)
        )

        if image is None:
            continue

        height, width = (
            image.shape[:2]
        )

        lines = (
            label_path
            .read_text(
                encoding="utf-8"
            )
            .splitlines()
        )

        for line in lines:
            values = line.split()

            if len(values) != 5:
                continue

            class_id = int(
                values[0]
            )

            x_center = float(
                values[1]
            )

            y_center = float(
                values[2]
            )

            bbox_width = float(
                values[3]
            )

            bbox_height = float(
                values[4]
            )

            (
                x1,
                y1,
                x2,
                y2,
            ) = yolo_to_pixel(
                x_center,
                y_center,
                bbox_width,
                bbox_height,
                width,
                height,
            )

            cv2.rectangle(
                image,
                (x1, y1),
                (x2, y2),
                (0, 0, 255),
                2,
            )

            class_name = (
                classes[class_id]
                if (
                    0
                    <= class_id
                    < len(classes)
                )
                else (
                    f"class_"
                    f"{class_id}"
                )
            )

            cv2.putText(
                image,
                class_name,
                (
                    x1,
                    max(
                        20,
                        y1 - 5,
                    ),
                ),
                (
                    cv2
                    .FONT_HERSHEY_SIMPLEX
                ),
                0.65,
                (0, 0, 255),
                2,
                cv2.LINE_AA,
            )

        output_path = (
            paths["visualized"]
            / image_path.name
        )

        cv2.imwrite(
            str(output_path),
            image,
        )

        saved_count += 1

    print(
        "Visualized:",
        saved_count,
    )

    print(
        "Output:",
        paths["visualized"],
    )


if __name__ == "__main__":
    main()
