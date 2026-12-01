from __future__ import annotations

import argparse
import csv
import os
import sys
from pathlib import Path

import torch

from diffusers import (
    AutoPipelineForText2Image,
)


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.day02_common import day02_paths


IMAGE_WIDTH = 512
IMAGE_HEIGHT = 512


def parse_args():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--dataset",
        default="apple",
        choices=["apple", "banana"],
    )

    parser.add_argument(
        "--prompt",
        required=True,
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=42,
    )

    parser.add_argument(
        "--steps",
        type=int,
        default=4,
    )

    parser.add_argument(
        "--guidance",
        type=float,
        default=0.0,
    )

    parser.add_argument(
        "--count",
        type=int,
        default=1,
    )

    parser.add_argument(
        "--tag",
        default="sample",
    )

    return parser.parse_args()


def load_pipeline(
    model_id,
    device,
):
    dtype = (
        torch.float16
        if device == "cuda"
        else torch.float32
    )

    pipeline = (
        AutoPipelineForText2Image
        .from_pretrained(
            model_id,
            torch_dtype=dtype,
        )
    )

    return pipeline.to(device)


def main() -> None:
    args = parse_args()

    if args.steps < 1:
        raise ValueError(
            "--steps는 1 이상이어야 합니다."
        )

    if args.count < 1:
        raise ValueError(
            "--count는 1 이상이어야 합니다."
        )

    model_id = os.environ.get(
        "DIFFUSION_MODEL_ID"
    )

    if not model_id:
        raise RuntimeError(
            "DIFFUSION_MODEL_ID "
            "환경변수를 먼저 설정하세요."
        )

    paths = day02_paths(args.dataset)

    device = (
        "cuda"
        if torch.cuda.is_available()
        else "cpu"
    )

    print("Device :", device)
    print("Model  :", model_id)

    if device == "cpu":
        print(
            "[WARNING] CPU에서는 "
            "Diffusion 생성이 오래 걸릴 수 있습니다."
        )

    pipeline = load_pipeline(
        model_id,
        device,
    )

    metadata_path = (
        paths["report"]
        / "diffusion_metadata.csv"
    )

    rows = []

    for index in range(args.count):
        current_seed = (
            args.seed + index
        )

        generator = (
            torch.Generator(
                device=device
            )
            .manual_seed(
                current_seed
            )
        )

        result = pipeline(
            prompt=args.prompt,
            num_inference_steps=(
                args.steps
            ),
            guidance_scale=(
                args.guidance
            ),
            width=IMAGE_WIDTH,
            height=IMAGE_HEIGHT,
            generator=generator,
        )

        image = result.images[0]

        file_name = (
            f"{args.tag}"
            f"_seed{current_seed}"
            f"_step{args.steps}.png"
        )

        output_path = (
            paths["diffusion"]
            / file_name
        )

        image.save(output_path)

        rows.append(
            {
                "file": file_name,
                "method": "diffusion",
                "dataset": args.dataset,
                "model": model_id,
                "prompt": args.prompt,
                "seed": current_seed,
                "steps": args.steps,
                "guidance": args.guidance,
                "width": IMAGE_WIDTH,
                "height": IMAGE_HEIGHT,
                "approved": "pending",
            }
        )

        print(
            "Saved:",
            output_path,
        )

    fieldnames = [
        "file",
        "method",
        "dataset",
        "model",
        "prompt",
        "seed",
        "steps",
        "guidance",
        "width",
        "height",
        "approved",
    ]

    existing_rows = []

    if (
        metadata_path.exists()
        and metadata_path.stat().st_size > 0
    ):
        with metadata_path.open(
            "r",
            newline="",
            encoding="utf-8-sig",
        ) as file:
            existing_rows = list(
                csv.DictReader(file)
            )

    new_files = {
        row["file"]
        for row in rows
    }

    existing_rows = [
        row
        for row in existing_rows
        if row.get("file") not in new_files
    ]

    with metadata_path.open(
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
        )

        writer.writeheader()

        writer.writerows(
            existing_rows + rows
        )

    print(
        "Metadata:",
        metadata_path,
    )


if __name__ == "__main__":
    main()
