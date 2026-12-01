from __future__ import annotations

import argparse
import csv
import random
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn

from PIL import Image
from torch.utils.data import DataLoader, Dataset
from torchvision import transforms
from torchvision.utils import save_image


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.day02_common import day02_paths, list_images


IMAGE_SIZE = 64
CHANNELS = 3
NOISE_DIM = 100
BATCH_SIZE = 32
LAMBDA_GP = 10.0
N_CRITIC = 5
SEED = 42
VISUAL_SEED = 2026


def parse_args():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--dataset",
        default="apple",
        choices=["apple", "banana"],
    )

    parser.add_argument(
        "--epochs",
        type=int,
        default=15,
    )

    return parser.parse_args()


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)

    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


class FlatImageDataset(Dataset):
    def __init__(self, root_dir: Path):
        self.files = list_images(root_dir)

        if not self.files:
            raise RuntimeError(
                f"No images found: {root_dir}"
            )

        self.transform = transforms.Compose(
            [
                transforms.Resize(
                    (IMAGE_SIZE, IMAGE_SIZE)
                ),
                transforms.ToTensor(),
                transforms.Normalize(
                    (0.5, 0.5, 0.5),
                    (0.5, 0.5, 0.5),
                ),
            ]
        )

    def __len__(self):
        return len(self.files)

    def __getitem__(self, index):
        image = Image.open(
            self.files[index]
        ).convert("RGB")

        return self.transform(image)


class Generator(nn.Module):
    def __init__(self):
        super().__init__()

        self.model = nn.Sequential(
            nn.ConvTranspose2d(
                NOISE_DIM, 512, 4, 1, 0, bias=False
            ),
            nn.BatchNorm2d(512),
            nn.ReLU(True),

            nn.ConvTranspose2d(
                512, 256, 4, 2, 1, bias=False
            ),
            nn.BatchNorm2d(256),
            nn.ReLU(True),

            nn.ConvTranspose2d(
                256, 128, 4, 2, 1, bias=False
            ),
            nn.BatchNorm2d(128),
            nn.ReLU(True),

            nn.ConvTranspose2d(
                128, 64, 4, 2, 1, bias=False
            ),
            nn.BatchNorm2d(64),
            nn.ReLU(True),

            nn.ConvTranspose2d(
                64, CHANNELS, 4, 2, 1, bias=False
            ),
            nn.Tanh(),
        )

    def forward(self, noise):
        return self.model(noise)


class Critic(nn.Module):
    def __init__(self):
        super().__init__()

        self.model = nn.Sequential(
            nn.Conv2d(
                CHANNELS, 64, 4, 2, 1
            ),
            nn.LeakyReLU(0.2, inplace=True),

            nn.Conv2d(
                64, 128, 4, 2, 1
            ),
            nn.LeakyReLU(0.2, inplace=True),

            nn.Conv2d(
                128, 256, 4, 2, 1
            ),
            nn.LeakyReLU(0.2, inplace=True),

            nn.Conv2d(
                256, 512, 4, 2, 1
            ),
            nn.LeakyReLU(0.2, inplace=True),

            nn.Conv2d(
                512, 1, 4, 1, 0
            ),
        )

    def forward(self, image):
        return self.model(image).view(-1)


def gradient_penalty(
    critic,
    real,
    fake,
    device,
):
    batch_size = real.size(0)

    alpha = torch.rand(
        batch_size,
        1,
        1,
        1,
        device=device,
    )

    interpolated = (
        alpha * real
        + (1 - alpha) * fake
    )

    interpolated.requires_grad_(True)

    scores = critic(interpolated)

    gradients = torch.autograd.grad(
        outputs=scores,
        inputs=interpolated,
        grad_outputs=torch.ones_like(scores),
        create_graph=True,
        retain_graph=True,
        only_inputs=True,
    )[0]

    gradients = gradients.view(
        batch_size,
        -1,
    )

    penalty = (
        (
            gradients.norm(
                2,
                dim=1,
            )
            - 1
        )
        ** 2
    ).mean()

    return penalty


def reset_directory(directory: Path) -> None:
    if directory.exists():
        shutil.rmtree(directory)

    directory.mkdir(
        parents=True,
        exist_ok=True,
    )


def make_noise(
    count: int,
    device,
    seed: int,
):
    noise_generator = torch.Generator(
        device=device
    ).manual_seed(seed)

    return torch.randn(
        count,
        NOISE_DIM,
        1,
        1,
        generator=noise_generator,
        device=device,
    )


def save_final_samples(
    generator,
    output_dir,
    device,
) -> None:
    generator.eval()

    final_noise = make_noise(
        16,
        device,
        VISUAL_SEED + 1,
    )

    with torch.no_grad():
        samples = generator(final_noise)
        samples = (samples + 1) / 2

    for index, image in enumerate(
        samples,
        start=1,
    ):
        save_image(
            image,
            output_dir / f"sample_{index:02d}.png",
        )


def main() -> None:
    args = parse_args()

    if args.epochs < 1:
        raise ValueError(
            "--epochs는 1 이상이어야 합니다."
        )

    set_seed(SEED)
    paths = day02_paths(args.dataset)

    reset_directory(
        paths["wgan_epochs"]
    )

    reset_directory(
        paths["wgan_final"]
    )

    device = torch.device(
        "cuda"
        if torch.cuda.is_available()
        else "cpu"
    )

    print("Device :", device)
    print("Dataset:", args.dataset)

    dataset = FlatImageDataset(
        paths["train"]
    )

    loader_generator = torch.Generator()
    loader_generator.manual_seed(SEED)

    loader = DataLoader(
        dataset,
        batch_size=BATCH_SIZE,
        shuffle=True,
        generator=loader_generator,
        drop_last=False,
    )

    generator = Generator().to(device)
    critic = Critic().to(device)

    optimizer_g = torch.optim.Adam(
        generator.parameters(),
        lr=1e-4,
        betas=(0.0, 0.9),
    )

    optimizer_c = torch.optim.Adam(
        critic.parameters(),
        lr=1e-4,
        betas=(0.0, 0.9),
    )

    fixed_noise = make_noise(
        64,
        device,
        VISUAL_SEED,
    )

    history = []

    for epoch in range(
        1,
        args.epochs + 1,
    ):
        generator.train()
        critic.train()

        epoch_c = 0.0
        epoch_g = 0.0
        critic_update_count = 0
        batch_counter = 0

        for real_images in loader:
            real_images = real_images.to(
                device
            )

            batch_size = real_images.size(
                0
            )

            for _ in range(N_CRITIC):
                noise = torch.randn(
                    batch_size,
                    NOISE_DIM,
                    1,
                    1,
                    device=device,
                )

                fake_images = generator(
                    noise
                )

                critic_real = critic(
                    real_images
                ).mean()

                critic_fake = critic(
                    fake_images.detach()
                ).mean()

                gp = gradient_penalty(
                    critic,
                    real_images,
                    fake_images.detach(),
                    device,
                )

                loss_c = (
                    critic_fake
                    - critic_real
                    + LAMBDA_GP * gp
                )

                optimizer_c.zero_grad()
                loss_c.backward()
                optimizer_c.step()

                epoch_c += loss_c.item()
                critic_update_count += 1

            noise = torch.randn(
                batch_size,
                NOISE_DIM,
                1,
                1,
                device=device,
            )

            fake_images = generator(
                noise
            )

            loss_g = -critic(
                fake_images
            ).mean()

            optimizer_g.zero_grad()
            loss_g.backward()
            optimizer_g.step()

            epoch_g += loss_g.item()
            batch_counter += 1

        avg_c = (
            epoch_c
            / critic_update_count
        )

        avg_g = (
            epoch_g
            / batch_counter
        )

        history.append(
            {
                "epoch": epoch,
                "critic_loss": avg_c,
                "generator_loss": avg_g,
            }
        )

        print(
            f"Epoch {epoch:02d}/"
            f"{args.epochs} "
            f"C={avg_c:.4f} "
            f"G={avg_g:.4f}"
        )

        generator.eval()

        with torch.no_grad():
            samples = generator(
                fixed_noise
            )

            samples = (
                samples + 1
            ) / 2

            save_image(
                samples,
                paths["wgan_epochs"]
                / f"epoch_{epoch:03d}.png",
                nrow=8,
            )

    model_g = (
        paths["model"]
        / "wgan_gp_generator.pt"
    )

    model_c = (
        paths["model"]
        / "wgan_gp_critic.pt"
    )

    torch.save(
        generator.state_dict(),
        model_g,
    )

    torch.save(
        critic.state_dict(),
        model_c,
    )

    loss_path = (
        paths["report"]
        / "wgan_gp_loss.csv"
    )

    pd.DataFrame(
        history
    ).to_csv(
        loss_path,
        index=False,
        encoding="utf-8-sig",
    )

    save_final_samples(
        generator,
        paths["wgan_final"],
        device,
    )

    metadata_path = (
        paths["report"]
        / "wgan_gp_metadata.csv"
    )

    with metadata_path.open(
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "method",
                "dataset",
                "epochs",
                "batch_size",
                "noise_dim",
                "seed",
                "epoch_visual_seed",
                "final_sample_seed",
                "learning_rate",
                "n_critic",
                "lambda_gp",
                "model_generator",
                "model_critic",
            ],
        )

        writer.writeheader()

        writer.writerow(
            {
                "method": "wgan_gp",
                "dataset": args.dataset,
                "epochs": args.epochs,
                "batch_size": BATCH_SIZE,
                "noise_dim": NOISE_DIM,
                "seed": SEED,
                "epoch_visual_seed": VISUAL_SEED,
                "final_sample_seed": VISUAL_SEED + 1,
                "learning_rate": 1e-4,
                "n_critic": N_CRITIC,
                "lambda_gp": LAMBDA_GP,
                "model_generator": str(
                    model_g
                ),
                "model_critic": str(
                    model_c
                ),
            }
        )

    print(
        "WGAN-GP Training Completed"
    )

    print("Loss    :", loss_path)
    print(
        "Samples :",
        paths["wgan_final"],
    )


if __name__ == "__main__":
    main()
