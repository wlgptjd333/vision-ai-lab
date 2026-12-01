from __future__ import annotations

import argparse
import sys
from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.day01_common import (
    dataset_paths,
    list_images,
)


def parse_args():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--dataset",
        default="apple",
        choices=["apple", "banana"],
    )

    parser.add_argument(
        "--rotation-angle",
        type=float,
        default=10.0,
    )

    return parser.parse_args()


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


def add_noise(
    image,
    sigma=10,
    seed=42,
):
    rng = np.random.default_rng(
        seed
    )

    noise = rng.normal(
        0,
        sigma,
        image.shape,
    )

    result = (
        image.astype(np.float32)
        + noise
    )

    return np.clip(
        result,
        0,
        255,
    ).astype(np.uint8)


def main() -> None:
    args = parse_args()
    paths = dataset_paths(args.dataset)

    train_files = list_images(
        paths["split_train"]
    )

    if not train_files:
        raise RuntimeError(
            "Train 이미지가 없습니다. "
            "02_prepare_split.py를 먼저 실행하세요."
        )

    source_path = train_files[0]

    image = cv2.imread(
        str(source_path)
    )

    if image is None:
        raise RuntimeError(
            f"이미지를 읽지 못했습니다: {source_path}"
        )

    results = {
        "Original": image.copy(),
        "Brightness": cv2.convertScaleAbs(
            image,
            alpha=0.80,
            beta=0,
        ),
        "Rotation": rotate_image(
            image,
            args.rotation_angle,
        ),
        "Blur": cv2.GaussianBlur(
            image,
            (5, 5),
            0,
        ),
        "Noise": add_noise(
            image,
            sigma=10,
            seed=42,
        ),
    }

    output_dir = paths["result_aug"]

    for name, result in results.items():
        output_path = (
            output_dir
            / f"preview_{name.lower()}.jpg"
        )

        saved = cv2.imwrite(
            str(output_path),
            result,
        )

        if not saved:
            raise RuntimeError(
                f"저장 실패: {output_path}"
            )

    figure = plt.figure(
        figsize=(15, 4)
    )

    for index, (name, result) in enumerate(
        results.items(),
        start=1,
    ):
        axis = figure.add_subplot(
            1,
            len(results),
            index,
        )

        rgb = cv2.cvtColor(
            result,
            cv2.COLOR_BGR2RGB,
        )

        axis.imshow(rgb)
        axis.set_title(name)
        axis.axis("off")

    plt.tight_layout()

    angle_name = str(
        args.rotation_angle
    ).replace(".", "_")

    grid_path = (
        output_dir
        / f"augmentation_grid_rot{angle_name}.jpg"
    )

    plt.savefig(
        grid_path,
        dpi=150,
    )

    plt.close()

    print("Source:", source_path)
    print("Saved :", grid_path)


if __name__ == "__main__":
    main()
