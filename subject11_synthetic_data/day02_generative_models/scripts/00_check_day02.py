from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import accelerate
import cv2
import diffusers
import safetensors
import torch
import torchvision
import transformers


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.day02_common import (
    day02_paths,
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


def main() -> None:
    args = parse_args()
    paths = day02_paths(args.dataset)

    print("=" * 60)
    print("Subject 11 - Day 02 Check")
    print("=" * 60)

    print("PyTorch      :", torch.__version__)
    print("TorchVision  :", torchvision.__version__)
    print("Diffusers    :", diffusers.__version__)
    print("Transformers :", transformers.__version__)
    print("Accelerate   :", accelerate.__version__)
    print("Safetensors  :", safetensors.__version__)

    cuda_available = torch.cuda.is_available()

    print("CUDA Available :", cuda_available)

    if cuda_available:
        print(
            "GPU            :",
            torch.cuda.get_device_name(0),
        )
    else:
        print("GPU            : CPU mode")

    print("-" * 60)

    model_id = os.environ.get(
        "DIFFUSION_MODEL_ID",
        "",
    )

    if not model_id:
        raise RuntimeError(
            "DIFFUSION_MODEL_ID가 설정되지 않았습니다. "
            "제공된 Local Model 경로 또는 사용할 Model ID를 "
            "먼저 지정하세요."
        )

    print(
        "Diffusion Model:",
        model_id,
    )

    local_model = Path(
        model_id
    ).expanduser()

    looks_like_local_path = (
        model_id.startswith("/")
        or model_id.startswith(".")
        or model_id.startswith("~")
    )

    if local_model.exists():
        if not local_model.is_dir():
            raise RuntimeError(
                "DIFFUSION_MODEL_ID가 Local 경로이지만 "
                f"폴더가 아닙니다: {local_model}"
            )

        model_index = (
            local_model
            / "model_index.json"
        )

        if not model_index.exists():
            raise RuntimeError(
                "Local Diffusion Model에 "
                f"model_index.json이 없습니다: {model_index}"
            )

        print(
            "Diffusion Source:",
            "LOCAL MODEL",
        )

        print(
            "model_index.json:",
            model_index,
        )

    elif looks_like_local_path:
        raise RuntimeError(
            "지정한 Local Diffusion Model 경로가 없습니다: "
            f"{local_model}"
        )

    else:
        print(
            "Diffusion Source:",
            "MODEL ID / CACHE",
        )

        print(
            "[INFO] 인터넷 제한 환경에서는 "
            "이 Model이 Local Cache 또는 기관 내부 환경에 "
            "미리 준비되어 있어야 합니다."
        )

    print("-" * 60)

    train_dir = paths["train"]

    if not train_dir.exists():
        raise RuntimeError(
            f"1일차 Train 폴더가 없습니다: {train_dir}"
        )

    image_files = list_images(train_dir)

    if not image_files:
        raise RuntimeError(
            f"1일차 Train 이미지가 없습니다: {train_dir}"
        )

    unreadable = []

    for path in image_files:
        image = cv2.imread(str(path))

        if image is None:
            unreadable.append(path.name)

    if unreadable:
        raise RuntimeError(
            "읽을 수 없는 이미지가 있습니다: "
            + ", ".join(unreadable[:5])
        )

    first = cv2.imread(
        str(image_files[0])
    )

    height, width = first.shape[:2]

    print("Dataset      :", args.dataset)
    print("Train Dir    :", train_dir)
    print("Train Images :", len(image_files))
    print("First Size   :", f"{width} x {height}")

    if len(image_files) < 100:
        print(
            "[WARNING] 이미지 수가 적어 "
            "GAN 생성 품질이 불안정할 수 있습니다."
        )

    print("=" * 60)
    print("Day 02 preflight: READY")


if __name__ == "__main__":
    main()
