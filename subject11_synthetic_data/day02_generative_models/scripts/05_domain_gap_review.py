from __future__ import annotations

import argparse
import random
import sys
from pathlib import Path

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

    parser.add_argument(
        "--overwrite",
        action="store_true",
        help=(
            "기존 domain_gap_review.csv를 "
            "의도적으로 다시 만들 때 사용합니다."
        ),
    )

    return parser.parse_args()


def add_rows(
    rows,
    files,
    method,
):
    for path in files:
        rows.append(
            {
                "file": str(path),
                "method": method,
                "realistic_shape": "",
                "realistic_color": "",
                "realistic_background": "",
                "realistic_light": "",
                "artifact": "",
                "diversity": "",
                "domain_gap_level": "",
                "decision": "",
                "note": "",
            }
        )


def main() -> None:
    args = parse_args()
    paths = day02_paths(
        args.dataset
    )

    rows = []

    train_files = list_images(
        paths["train"]
    )

    if not train_files:
        raise RuntimeError(
            "Real Train 이미지가 없습니다."
        )

    rng = random.Random(SEED)

    real_count = min(
        10,
        len(train_files),
    )

    real_files = rng.sample(
        train_files,
        real_count,
    )

    dcgan_files = list_images(
        paths["dcgan_final"]
    )

    wgan_files = list_images(
        paths["wgan_final"]
    )

    diffusion_files = list_images(
        paths["diffusion"]
    )

    if not dcgan_files:
        raise RuntimeError(
            "DCGAN Final 이미지가 없습니다."
        )

    if not wgan_files:
        raise RuntimeError(
            "WGAN-GP Final 이미지가 없습니다."
        )

    if not diffusion_files:
        raise RuntimeError(
            "Diffusion 이미지가 없습니다."
        )

    add_rows(
        rows,
        real_files,
        "real_reference",
    )

    add_rows(
        rows,
        dcgan_files,
        "dcgan",
    )

    add_rows(
        rows,
        wgan_files,
        "wgan_gp",
    )

    add_rows(
        rows,
        diffusion_files,
        "diffusion",
    )

    output_path = (
        paths["report"]
        / "domain_gap_review.csv"
    )

    if (
        output_path.exists()
        and not args.overwrite
    ):
        raise RuntimeError(
            "domain_gap_review.csv가 이미 있습니다. "
            "작성한 검수 내용을 보호하기 위해 덮어쓰지 않습니다. "
            "정말 새로 만들려면 --overwrite를 사용하세요."
        )

    pd.DataFrame(
        rows
    ).to_csv(
        output_path,
        index=False,
        encoding="utf-8-sig",
    )

    print(
        "Saved:",
        output_path,
    )

    print(
        "Real Reference:",
        len(real_files),
    )

    print(
        "DCGAN:",
        len(dcgan_files),
    )

    print(
        "WGAN-GP:",
        len(wgan_files),
    )

    print(
        "Diffusion:",
        len(diffusion_files),
    )


if __name__ == "__main__":
    main()
