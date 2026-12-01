from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.day02_common import (
    day02_paths,
    list_images,
)


TILE_SIZE = 128
GRID_COLUMNS = 4


def parse_args():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--dataset",
        default="apple",
        choices=["apple", "banana"],
    )

    return parser.parse_args()


def make_grid(
    image_paths,
    title,
):
    selected = image_paths[:16]

    if not selected:
        raise RuntimeError(
            f"{title} 이미지가 없습니다."
        )

    rows = (
        len(selected)
        + GRID_COLUMNS - 1
    ) // GRID_COLUMNS

    header = 40

    canvas = Image.new(
        "RGB",
        (
            TILE_SIZE * GRID_COLUMNS,
            header + TILE_SIZE * rows,
        ),
        "white",
    )

    draw = ImageDraw.Draw(canvas)

    draw.text(
        (10, 12),
        title,
        fill="black",
    )

    for index, path in enumerate(
        selected
    ):
        image = Image.open(
            path
        ).convert("RGB")

        image = image.resize(
            (TILE_SIZE, TILE_SIZE)
        )

        column = index % GRID_COLUMNS
        row = index // GRID_COLUMNS

        x = column * TILE_SIZE
        y = header + row * TILE_SIZE

        canvas.paste(
            image,
            (x, y),
        )

    return canvas


def main() -> None:
    args = parse_args()
    paths = day02_paths(args.dataset)

    dcgan_files = list_images(
        paths["dcgan_final"]
    )

    wgan_files = list_images(
        paths["wgan_final"]
    )

    dcgan_grid = make_grid(
        dcgan_files,
        "DCGAN Final Samples",
    )

    wgan_grid = make_grid(
        wgan_files,
        "WGAN-GP Final Samples",
    )

    width = (
        dcgan_grid.width
        + wgan_grid.width
    )

    height = max(
        dcgan_grid.height,
        wgan_grid.height,
    )

    canvas = Image.new(
        "RGB",
        (width, height),
        "white",
    )

    canvas.paste(
        dcgan_grid,
        (0, 0),
    )

    canvas.paste(
        wgan_grid,
        (dcgan_grid.width, 0),
    )

    output_path = (
        paths["compare"]
        / "dcgan_vs_wgan_gp.jpg"
    )

    canvas.save(output_path)

    print(
        "Saved:",
        output_path,
    )


if __name__ == "__main__":
    main()
