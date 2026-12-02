from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import (
    Image,
    ImageDraw,
)


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.day03_common import (
    asset_paths,
    list_images,
    read_classes,
)


TILE_SIZE = 220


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

    return parser.parse_args()


def checkerboard(
    size: int,
    cell: int = 20,
) -> Image.Image:
    image = Image.new(
        "RGB",
        (size, size),
        (245, 245, 245),
    )

    draw = ImageDraw.Draw(
        image
    )

    for y in range(
        0,
        size,
        cell,
    ):
        for x in range(
            0,
            size,
            cell,
        ):
            if (
                (x // cell)
                + (y // cell)
            ) % 2:
                draw.rectangle(
                    [
                        x,
                        y,
                        x + cell - 1,
                        y + cell - 1,
                    ],
                    fill=(
                        218,
                        218,
                        218,
                    ),
                )

    return image


def make_tile(
    path: Path,
    transparent: bool,
) -> Image.Image:
    tile = checkerboard(
        TILE_SIZE
    )

    with Image.open(path) as image:
        if transparent:
            obj = image.convert(
                "RGBA"
            )

            obj.thumbnail(
                (
                    TILE_SIZE - 20,
                    TILE_SIZE - 20,
                ),
                Image.Resampling.LANCZOS,
            )

            tile_rgba = tile.convert(
                "RGBA"
            )

            x = (
                TILE_SIZE
                - obj.width
            ) // 2

            y = (
                TILE_SIZE
                - obj.height
            ) // 2

            tile_rgba.alpha_composite(
                obj,
                dest=(x, y),
            )

            return tile_rgba.convert(
                "RGB"
            )

        image = image.convert("RGB")

        image.thumbnail(
            (
                TILE_SIZE - 20,
                TILE_SIZE - 20,
            ),
            Image.Resampling.LANCZOS,
        )

        x = (
            TILE_SIZE
            - image.width
        ) // 2

        y = (
            TILE_SIZE
            - image.height
        ) // 2

        tile.paste(
            image,
            (x, y),
        )

        return tile


def main() -> None:
    args = parse_args()

    paths = asset_paths(
        args.asset_set
    )

    classes = read_classes()

    backgrounds = list_images(
        paths["backgrounds"]
    )[:3]

    items = [
        (
            path,
            False,
            path.name,
        )
        for path in backgrounds
    ]

    for class_name in classes:
        files = list_images(
            paths["objects"]
            / class_name
        )

        if files:
            items.append(
                (
                    files[0],
                    True,
                    class_name,
                )
            )

    columns = 3
    rows = (
        len(items)
        + columns - 1
    ) // columns

    header = 35

    canvas = Image.new(
        "RGB",
        (
            columns * TILE_SIZE,
            rows
            * (
                TILE_SIZE
                + header
            ),
        ),
        "white",
    )

    draw = ImageDraw.Draw(
        canvas
    )

    for index, (
        path,
        transparent,
        label,
    ) in enumerate(items):
        row = index // columns
        column = index % columns

        x = column * TILE_SIZE

        y = row * (
            TILE_SIZE
            + header
        )

        tile = make_tile(
            path,
            transparent,
        )

        canvas.paste(
            tile,
            (x, y),
        )

        draw.text(
            (
                x + 5,
                y + TILE_SIZE + 8,
            ),
            label,
            fill="black",
        )

    output_dir = (
        ROOT
        / "results"
        / args.asset_set
    )

    output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path = (
        output_dir
        / "asset_preview.jpg"
    )

    canvas.save(
        output_path,
        quality=92,
    )

    print(
        "Saved:",
        output_path,
    )


if __name__ == "__main__":
    main()
