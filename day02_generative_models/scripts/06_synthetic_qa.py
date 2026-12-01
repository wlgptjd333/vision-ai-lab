from __future__ import annotations

import argparse
import hashlib
import random
import sys
from pathlib import Path

import cv2
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.day02_common import (
    day02_paths,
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

    return parser.parse_args()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(
            lambda: file.read(
                1024 * 1024
            ),
            b"",
        ):
            digest.update(chunk)

    return digest.hexdigest()


def collect_method_files(paths):
    return {
        "dcgan": list_images(
            paths["dcgan_final"]
        ),
        "wgan_gp": list_images(
            paths["wgan_final"]
        ),
        "diffusion": list_images(
            paths["diffusion"]
        ),
    }


def make_human_grid(
    method_files,
    output_path,
):
    selected = []
    rng = random.Random(SEED)

    for method in [
        "dcgan",
        "wgan_gp",
        "diffusion",
    ]:
        files = method_files[
            method
        ]

        sample_count = min(
            4,
            len(files),
        )

        sampled = (
            rng.sample(
                files,
                sample_count,
            )
            if sample_count > 0
            else []
        )

        for path in sampled:
            selected.append(
                (method, path)
            )

    if not selected:
        return

    tile_size = 160
    columns = 4
    header = 24

    tiles = []

    for method, path in selected:
        image = cv2.imread(
            str(path)
        )

        if image is None:
            continue

        image = cv2.resize(
            image,
            (
                tile_size,
                tile_size,
            ),
        )

        canvas = np.full(
            (
                tile_size + header,
                tile_size,
                3,
            ),
            255,
            dtype=np.uint8,
        )

        canvas[
            header:,
            :,
        ] = image

        cv2.putText(
            canvas,
            method,
            (5, 17),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (0, 0, 0),
            1,
            cv2.LINE_AA,
        )

        tiles.append(canvas)

    if not tiles:
        return

    while len(tiles) % columns != 0:
        tiles.append(
            np.zeros_like(
                tiles[0]
            )
        )

    rows = []

    for start in range(
        0,
        len(tiles),
        columns,
    ):
        rows.append(
            np.hstack(
                tiles[
                    start:
                    start + columns
                ]
            )
        )

    grid = np.vstack(rows)

    saved = cv2.imwrite(
        str(output_path),
        grid,
    )

    if not saved:
        raise RuntimeError(
            f"QA Grid 저장 실패: {output_path}"
        )


def main() -> None:
    args = parse_args()
    paths = day02_paths(
        args.dataset
    )

    method_files = (
        collect_method_files(
            paths
        )
    )

    all_items = []

    for method, files in (
        method_files.items()
    ):
        for path in files:
            all_items.append(
                (method, path)
            )

    if not all_items:
        raise RuntimeError(
            "QA할 생성 이미지가 없습니다."
        )

    hash_groups = {}

    for method, path in all_items:
        file_hash = sha256_file(
            path
        )

        hash_groups.setdefault(
            file_hash,
            [],
        ).append(
            str(path)
        )

    duplicate_hashes = {
        file_hash
        for file_hash, names
        in hash_groups.items()
        if len(names) > 1
    }

    rows = []

    for method, path in all_items:
        image = cv2.imread(
            str(path)
        )

        readable = (
            image is not None
        )

        width = 0
        height = 0
        mean_brightness = 0.0
        std_brightness = 0.0

        if readable:
            height, width = (
                image.shape[:2]
            )

            gray = cv2.cvtColor(
                image,
                cv2.COLOR_BGR2GRAY,
            )

            mean_brightness = float(
                gray.mean()
            )

            std_brightness = float(
                gray.std()
            )

        file_hash = sha256_file(
            path
        )

        exact_duplicate = (
            file_hash
            in duplicate_hashes
        )

        near_uniform = (
            std_brightness < 2.0
            if readable
            else True
        )

        auto_pass = (
            readable
            and width > 0
            and height > 0
            and not exact_duplicate
            and not near_uniform
        )

        rows.append(
            {
                "file": str(path),
                "method": method,
                "readable": readable,
                "width": width,
                "height": height,
                "mean_brightness": round(
                    mean_brightness,
                    2,
                ),
                "std_brightness": round(
                    std_brightness,
                    2,
                ),
                "near_uniform": near_uniform,
                "exact_duplicate": (
                    exact_duplicate
                ),
                "auto_pass": auto_pass,
            }
        )

    qa_path = (
        paths["report"]
        / "synthetic_qa.csv"
    )

    pd.DataFrame(
        rows
    ).to_csv(
        qa_path,
        index=False,
        encoding="utf-8-sig",
    )

    grid_path = (
        paths["compare"]
        / "human_qa_grid.jpg"
    )

    make_human_grid(
        method_files,
        grid_path,
    )

    passed = sum(
        row["auto_pass"]
        for row in rows
    )

    print(
        "QA total:",
        len(rows),
    )

    print(
        "QA pass :",
        passed,
    )

    print(
        "QA fail :",
        len(rows) - passed,
    )

    print(
        "QA CSV  :",
        qa_path,
    )

    print(
        "QA Grid :",
        grid_path,
    )


if __name__ == "__main__":
    main()
