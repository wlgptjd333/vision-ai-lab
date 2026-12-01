from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

VALID_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".bmp",
}


def list_images(directory: Path) -> list[Path]:
    if not directory.exists():
        return []

    return sorted(
        path
        for path in directory.iterdir()
        if path.is_file()
        and path.suffix.lower() in VALID_EXTENSIONS
    )


def dataset_paths(dataset: str) -> dict[str, Path]:
    data_root = ROOT / "data" / dataset
    result_root = ROOT / "results" / dataset
    report_root = ROOT / "reports" / dataset
    model_root = ROOT / "models" / dataset

    paths = {
        "source_train": data_root / "source_train",
        "source_test": data_root / "source_test",
        "split_train": data_root / "split" / "train",
        "split_val": data_root / "split" / "val",
        "split_test": data_root / "split" / "test",
        "augmented_train": data_root / "augmented" / "train",
        "result_aug": result_root / "augmentation",
        "result_vae": result_root / "vae",
        "report": report_root,
        "model": model_root,
    }

    for path in paths.values():
        path.mkdir(
            parents=True,
            exist_ok=True,
        )

    return paths
