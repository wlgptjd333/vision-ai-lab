from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import cv2
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.day03_common import (
    experiment_paths,
    read_classes,
)


EPSILON = 1e-6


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

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    paths = experiment_paths(
        args.asset_set,
        args.tag,
    )

    classes = read_classes()

    image_files = sorted(
        paths["images"].glob(
            "*.jpg"
        )
    )

    label_files = sorted(
        paths["labels"].glob(
            "*.txt"
        )
    )

    image_stems = {
        path.stem
        for path in image_files
    }

    label_stems = {
        path.stem
        for path in label_files
    }

    all_stems = sorted(
        image_stems
        | label_stems
    )

    rows = []

    for stem in all_stems:
        image_path = (
            paths["images"]
            / f"{stem}.jpg"
        )

        label_path = (
            paths["labels"]
            / f"{stem}.txt"
        )

        reasons = []

        if not image_path.exists():
            reasons.append(
                "missing_image"
            )

        if not label_path.exists():
            reasons.append(
                "missing_label"
            )

        if image_path.exists():
            image = cv2.imread(
                str(image_path)
            )

            if image is None:
                reasons.append(
                    "unreadable_image"
                )

        if label_path.exists():
            lines = (
                label_path
                .read_text(
                    encoding="utf-8"
                )
                .splitlines()
            )

            if not lines:
                reasons.append(
                    "empty_label"
                )

            for line_index, line in enumerate(
                lines,
                start=1,
            ):
                values = line.split()

                if len(values) != 5:
                    reasons.append(
                        f"line_{line_index}:"
                        "field_count"
                    )

                    continue

                try:
                    class_id = int(
                        values[0]
                    )

                    x_center = float(
                        values[1]
                    )

                    y_center = float(
                        values[2]
                    )

                    width = float(
                        values[3]
                    )

                    height = float(
                        values[4]
                    )

                except ValueError:
                    reasons.append(
                        f"line_{line_index}:"
                        "parse_error"
                    )

                    continue

                numeric_values = [
                    x_center,
                    y_center,
                    width,
                    height,
                ]

                if not all(
                    math.isfinite(value)
                    for value in numeric_values
                ):
                    reasons.append(
                        f"line_{line_index}:"
                        "non_finite"
                    )
                    continue

                if not (
                    0
                    <= class_id
                    < len(classes)
                ):
                    reasons.append(
                        f"line_{line_index}:"
                        "class_id"
                    )

                for name, value in [
                    (
                        "x_center",
                        x_center,
                    ),
                    (
                        "y_center",
                        y_center,
                    ),
                    (
                        "width",
                        width,
                    ),
                    (
                        "height",
                        height,
                    ),
                ]:
                    if not (
                        -EPSILON
                        <= value
                        <= 1.0 + EPSILON
                    ):
                        reasons.append(
                            f"line_"
                            f"{line_index}:"
                            f"{name}_range"
                        )

                if width <= 0:
                    reasons.append(
                        f"line_{line_index}:"
                        "width_zero"
                    )

                if height <= 0:
                    reasons.append(
                        f"line_{line_index}:"
                        "height_zero"
                    )

                x1 = (
                    x_center
                    - width / 2
                )

                y1 = (
                    y_center
                    - height / 2
                )

                x2 = (
                    x_center
                    + width / 2
                )

                y2 = (
                    y_center
                    + height / 2
                )

                if (
                    x1 < -EPSILON
                    or y1 < -EPSILON
                    or x2 > 1.0 + EPSILON
                    or y2 > 1.0 + EPSILON
                ):
                    reasons.append(
                        f"line_{line_index}:"
                        "bbox_outside"
                    )

        rows.append(
            {
                "file": (
                    stem + ".jpg"
                ),
                "auto_pass": (
                    len(reasons) == 0
                ),
                "reason": "|".join(
                    reasons
                ),
            }
        )

    if not rows:
        raise RuntimeError(
            "검사할 Image/Label이 없습니다."
        )

    dataframe = pd.DataFrame(
        rows
    )

    report_path = (
        paths["report"]
        / (
            f"{args.tag}"
            f"_validation.csv"
        )
    )

    dataframe.to_csv(
        report_path,
        index=False,
        encoding="utf-8-sig",
    )

    passed = int(
        dataframe[
            "auto_pass"
        ].sum()
    )

    failed = (
        len(dataframe)
        - passed
    )

    print("=" * 60)
    print(
        "YOLO Validation Completed"
    )
    print("=" * 60)

    print(
        "Total:",
        len(dataframe),
    )

    print(
        "PASS :",
        passed,
    )

    print(
        "FAIL :",
        failed,
    )

    print(
        "Report:",
        report_path,
    )


if __name__ == "__main__":
    main()
