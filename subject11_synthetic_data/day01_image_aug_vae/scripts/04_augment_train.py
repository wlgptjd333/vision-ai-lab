from __future__ import annotations

import argparse
import hashlib
import random
import shutil
import sys
from pathlib import Path

import cv2
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.day01_common import (
    dataset_paths,
    list_images,
)


SEED = 42


def parse_args():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--dataset",
        default="apple",
        choices=["apple", "banana"],
    )

    parser.add_argument(
        "--aug-per-image",
        type=int,
        default=2,
    )

    parser.add_argument(
        "--rotation-max",
        type=float,
        default=10.0,
    )

    return parser.parse_args()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(
            lambda: file.read(1024 * 1024),
            b"",
        ):
            digest.update(chunk)

    return digest.hexdigest()


def rotate_image(image, angle):
    height, width = image.shape[:2]

    center = (
        width // 2,
        height // 2,
    )

    matrix = cv2.getRotationMatrix2D(
        center,
        angle,
        1.0,
    )

    return cv2.warpAffine(
        image,
        matrix,
        (width, height),
        borderMode=cv2.BORDER_REFLECT_101,
    )


def apply_augmentation(
    image,
    method,
    py_rng,
    np_rng,
    rotation_max,
):
    if method == "brightness":
        alpha = py_rng.uniform(
            0.8,
            1.2,
        )

        result = cv2.convertScaleAbs(
            image,
            alpha=alpha,
            beta=0,
        )

        parameter = (
            f"alpha={alpha:.3f}"
        )

    elif method == "rotation":
        angle = py_rng.uniform(
            -rotation_max,
            rotation_max,
        )

        result = rotate_image(
            image,
            angle,
        )

        parameter = (
            f"angle={angle:.2f}"
        )

    elif method == "blur":
        kernel = py_rng.choice(
            [3, 5]
        )

        result = cv2.GaussianBlur(
            image,
            (kernel, kernel),
            0,
        )

        parameter = (
            f"kernel={kernel}"
        )

    elif method == "noise":
        sigma = py_rng.choice(
            [5, 10, 15]
        )

        noise = np_rng.normal(
            0,
            sigma,
            image.shape,
        )

        result = (
            image.astype(np.float32)
            + noise
        )

        result = np.clip(
            result,
            0,
            255,
        ).astype(np.uint8)

        parameter = (
            f"sigma={sigma}"
        )

    else:
        raise ValueError(
            f"Unknown method: {method}"
        )

    return result, parameter


def main() -> None:
    args = parse_args()
    paths = dataset_paths(args.dataset)

    train_files = list_images(
        paths["split_train"]
    )

    if not train_files:
        raise RuntimeError(
            "Train 이미지가 없습니다."
        )

    output_dir = (
        paths["augmented_train"]
    )

    if output_dir.exists():
        shutil.rmtree(output_dir)

    output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    methods = [
        "brightness",
        "rotation",
        "blur",
        "noise",
    ]

    rows = []

    for source_index, source_path in enumerate(
        train_files
    ):
        image = cv2.imread(
            str(source_path)
        )

        if image is None:
            print(
                "[SKIP]",
                source_path.name,
            )
            continue

        source_hash = sha256_file(
            source_path
        )

        for index in range(
            1,
            args.aug_per_image + 1,
        ):
            sample_seed = (
                SEED
                + source_index
                * args.aug_per_image
                + (index - 1)
            )

            py_rng = random.Random(
                sample_seed
            )

            np_rng = np.random.default_rng(
                sample_seed
            )

            method = py_rng.choice(
                methods
            )

            result, parameter = (
                apply_augmentation(
                    image,
                    method,
                    py_rng,
                    np_rng,
                    args.rotation_max,
                )
            )

            output_name = (
                f"{source_path.stem}"
                f"__{method}"
                f"__{index:02d}.jpg"
            )

            output_path = (
                output_dir
                / output_name
            )

            saved = cv2.imwrite(
                str(output_path),
                result,
            )

            if not saved:
                raise RuntimeError(
                    f"저장 실패: {output_path}"
                )

            rows.append(
                {
                    "file": output_name,
                    "method": method,
                    "source": source_path.name,
                    "source_hash": source_hash,
                    "parameter": parameter,
                    "seed": sample_seed,
                    "approved": "pending",
                }
            )

    metadata_path = (
        paths["report"]
        / "synthetic_metadata.csv"
    )

    pd.DataFrame(
        rows
    ).to_csv(
        metadata_path,
        index=False,
        encoding="utf-8-sig",
    )

    print("=" * 60)
    print("Augmentation Completed")
    print("=" * 60)

    print(
        "Original Train:",
        len(train_files),
    )

    print(
        "Generated     :",
        len(rows),
    )

    print(
        "Rotation Max :",
        args.rotation_max,
    )

    print(
        "Metadata     :",
        metadata_path,
    )


if __name__ == "__main__":
    main()
