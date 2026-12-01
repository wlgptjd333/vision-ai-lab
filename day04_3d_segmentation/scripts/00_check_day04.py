from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.day04_common import (
    asset_root,
    bop_dataset_path,
    data_config,
    lesson_objects,
    real_reference_root,
)


EXPECTED = {
    "main": {
        "object_count": 2,
        "real_per_class": 10,
    },
    "challenge": {
        "object_count": 1,
        "real_per_class": 10,
    },
}


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--asset-set",
        default="main",
        choices=["main", "challenge"],
    )
    return parser.parse_args()


def image_files(directory: Path) -> list[Path]:
    valid = {".png", ".jpg", ".jpeg"}

    if not directory.exists():
        return []

    return sorted(
        path
        for path in directory.iterdir()
        if path.is_file()
        and path.suffix.lower() in valid
    )


def main() -> None:
    args = parse_args()

    expected = EXPECTED[args.asset_set]
    source_root = asset_root(args.asset_set)
    bop_root = bop_dataset_path(args.asset_set)
    config = data_config(args.asset_set)
    objects = lesson_objects(args.asset_set)

    print("=" * 64)
    print("Subject 11 - Day 04 Data Check")
    print("=" * 64)
    print("Asset Set:", args.asset_set)
    print("Source   :", source_root)

    if len(objects) != expected["object_count"]:
        raise RuntimeError(
            "Object Mapping 수가 수업 기준과 다릅니다."
        )

    if not (
        bop_root
        / "models"
        / "models_info.json"
    ).exists():
        raise FileNotFoundError(
            "models_info.json이 없습니다."
        )

    config_ids = [
        int(value)
        for value in config["bop_obj_ids"]
    ]

    reference_root = real_reference_root(
        args.asset_set
    )

    for item in objects:
        bop_id = int(item["bop_obj_id"])
        class_name = item["class_name"]
        lesson_id = int(
            item["lesson_class_id"]
        )

        if bop_id not in config_ids:
            raise RuntimeError(
                f"{class_name}의 BOP ID가 "
                "data_config.json에 없습니다."
            )

        model_path = (
            bop_root
            / "models"
            / f"obj_{bop_id:06d}.ply"
        )

        if not model_path.exists():
            raise FileNotFoundError(model_path)

        real_dir = (
            reference_root
            / class_name
        )

        real_files = image_files(real_dir)

        if len(real_files) != (
            expected["real_per_class"]
        ):
            raise RuntimeError(
                f"{class_name} Real Reference 수가 "
                "수업 기준과 다릅니다.\n"
                f"기대: {expected['real_per_class']}\n"
                f"현재: {len(real_files)}"
            )

        unreadable = []

        for path in real_files:
            try:
                with Image.open(path) as image:
                    image.verify()
            except Exception:
                unreadable.append(path.name)

        if unreadable:
            raise RuntimeError(
                f"{class_name}에서 읽을 수 없는 "
                "이미지가 있습니다: "
                + ", ".join(unreadable)
            )

        print("-" * 64)
        print("Class Name      :", class_name)
        print("Lesson Class ID :", lesson_id)
        print("BOP Object ID   :", bop_id)
        print("3D Model        :", model_path.name)
        print("Real Reference  :", len(real_files))

    print("=" * 64)
    print("Day 04 data check: READY")


if __name__ == "__main__":
    main()
