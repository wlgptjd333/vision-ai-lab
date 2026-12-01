from __future__ import annotations

import argparse
import hashlib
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
            lambda: file.read(1024 * 1024),
            b"",
        ):
            digest.update(chunk)

    return digest.hexdigest()


def make_grid(
    image_paths,
    output_path,
    tile_size=128,
    columns=4,
):
    if not image_paths:
        return

    rows = []

    for start in range(
        0,
        len(image_paths),
        columns,
    ):
        batch = image_paths[
            start:start + columns
        ]

        tiles = []

        for path in batch:
            image = cv2.imread(
                str(path)
            )

            if image is None:
                continue

            tile = cv2.resize(
                image,
                (tile_size, tile_size),
            )

            cv2.putText(
                tile,
                path.stem.split("__")[-2],
                (5, 15),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.35,
                (0, 0, 0),
                1,
                cv2.LINE_AA,
            )

            tiles.append(tile)

        while len(tiles) < columns:
            tiles.append(
                np.zeros(
                    (
                        tile_size,
                        tile_size,
                        3,
                    ),
                    dtype=np.uint8,
                )
            )

        rows.append(
            np.hstack(tiles)
        )

    if rows:
        grid = np.vstack(rows)

        saved = cv2.imwrite(
            str(output_path),
            grid,
        )

        if not saved:
            raise RuntimeError(
                f"QA Grid 저장 실패: {output_path}"
            )


def choose_human_qa_samples(
    metadata: pd.DataFrame,
    augmented_dir: Path,
) -> list[Path]:
    selected = []

    for method in [
        "brightness",
        "rotation",
        "blur",
        "noise",
    ]:
        group = metadata[
            metadata["method"] == method
        ]

        if group.empty:
            continue

        group = group.sample(
            n=min(
                4,
                len(group),
            ),
            random_state=42,
        )

        for filename in group["file"]:
            path = (
                augmented_dir
                / filename
            )

            if path.exists():
                selected.append(path)

    return selected


def main() -> None:
    args = parse_args()
    paths = dataset_paths(args.dataset)

    metadata_path = (
        paths["report"]
        / "synthetic_metadata.csv"
    )

    if not metadata_path.exists():
        raise FileNotFoundError(
            metadata_path
        )

    metadata = pd.read_csv(
        metadata_path
    )

    required_columns = {
        "file",
        "method",
        "source_hash",
    }

    missing_columns = (
        required_columns
        - set(metadata.columns)
    )

    if missing_columns:
        raise RuntimeError(
            "Metadata 열이 부족합니다: "
            + ", ".join(
                sorted(missing_columns)
            )
        )

    train_files = list_images(
        paths["split_train"]
    )

    train_hashes = {
        sha256_file(path)
        for path in train_files
    }

    rows = []

    for record in metadata.to_dict(
        orient="records"
    ):
        image_path = (
            paths["augmented_train"]
            / record["file"]
        )

        exists = image_path.exists()
        readable = False
        width = 0
        height = 0

        if exists:
            image = cv2.imread(
                str(image_path)
            )

            if image is not None:
                readable = True
                height, width = (
                    image.shape[:2]
                )

        source_hash_ok = (
            record["source_hash"]
            in train_hashes
        )

        auto_pass = (
            exists
            and readable
            and width > 0
            and height > 0
            and source_hash_ok
        )

        rows.append(
            {
                "file": record["file"],
                "method": record["method"],
                "exists": exists,
                "readable": readable,
                "width": width,
                "height": height,
                "source_hash_ok": source_hash_ok,
                "auto_pass": auto_pass,
            }
        )

    qa_path = (
        paths["report"]
        / "qa_results.csv"
    )

    pd.DataFrame(
        rows
    ).to_csv(
        qa_path,
        index=False,
        encoding="utf-8-sig",
    )

    grid_path = (
        paths["result_aug"]
        / "human_qa_grid.jpg"
    )

    human_qa_samples = (
        choose_human_qa_samples(
            metadata,
            paths["augmented_train"],
        )
    )

    make_grid(
        human_qa_samples,
        grid_path,
    )

    passed = sum(
        row["auto_pass"]
        for row in rows
    )

    print("QA total :", len(rows))
    print("QA pass  :", passed)
    print("QA fail  :", len(rows) - passed)
    print(
        "Human QA samples:",
        len(human_qa_samples),
    )
    print("QA CSV   :", qa_path)
    print("QA Grid  :", grid_path)


if __name__ == "__main__":
    main()
