from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.day03_common import (
    experiment_paths,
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
        "--overwrite",
        action="store_true",
    )

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    paths = experiment_paths(
        args.asset_set,
        args.tag,
    )

    metadata_path = (
        paths["report"]
        / (
            f"{args.tag}"
            f"_metadata.csv"
        )
    )

    validation_path = (
        paths["report"]
        / (
            f"{args.tag}"
            f"_validation.csv"
        )
    )

    if not metadata_path.exists():
        raise FileNotFoundError(
            metadata_path
        )

    if not validation_path.exists():
        raise FileNotFoundError(
            validation_path
        )

    output_path = (
        paths["report"]
        / (
            f"{args.tag}"
            f"_human_qa.csv"
        )
    )

    if (
        output_path.exists()
        and not args.overwrite
    ):
        raise RuntimeError(
            "기존 Human QA 파일이 있습니다.\n"
            f"{output_path}\n"
            "이미 작성한 검수 결과를 보호하기 위해 "
            "덮어쓰지 않습니다.\n"
            "정말 새로 만들 때만 --overwrite를 사용하세요."
        )

    metadata = pd.read_csv(
        metadata_path
    )

    validation = pd.read_csv(
        validation_path
    )

    merged = metadata.merge(
        validation,
        on="file",
        how="left",
        validate="one_to_one",
    )

    if merged[
        "auto_pass"
    ].isna().any():
        raise RuntimeError(
            "Metadata와 Validation의 file 대응이 "
            "완전하지 않습니다."
        )

    merged[
        "object_size_realistic"
    ] = ""

    merged[
        "position_realistic"
    ] = ""

    merged[
        "rotation_realistic"
    ] = ""

    merged[
        "edge_natural"
    ] = ""

    merged[
        "bbox_visual_ok"
    ] = ""

    merged[
        "human_decision"
    ] = ""

    merged[
        "human_note"
    ] = ""

    merged.to_csv(
        output_path,
        index=False,
        encoding="utf-8-sig",
    )

    print(
        "Saved:",
        output_path,
    )

    print(
        "Rows:",
        len(merged),
    )


if __name__ == "__main__":
    main()
