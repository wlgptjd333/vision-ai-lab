from __future__ import annotations

import argparse
import random
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F

from PIL import Image

from torch.utils.data import (
    DataLoader,
    Dataset,
)

from torchvision import transforms
from torchvision.utils import save_image


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.day01_common import (
    dataset_paths,
    list_images,
)


IMAGE_SIZE = 64
BATCH_SIZE = 32
SEED = 42
BETA = 0.001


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
        default=10,
    )

    parser.add_argument(
        "--latent",
        type=int,
        default=32,
    )

    parser.add_argument(
        "--eval-split",
        choices=["val", "test"],
        default="test",
        help=(
            "Reconstruction을 만들 Split. "
            "조건 비교는 val, 최종 확인은 test를 사용합니다."
        ),
    )

    parser.add_argument(
        "--eval-only",
        action="store_true",
        help=(
            "이미 학습된 동일 조건의 Model을 불러와 "
            "선택한 Split의 Reconstruction만 생성합니다."
        ),
    )

    return parser.parse_args()


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)

    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


class FlatImageDataset(Dataset):
    def __init__(
        self,
        root_dir,
        image_size=64,
    ):
        self.files = list_images(
            Path(root_dir)
        )

        if not self.files:
            raise RuntimeError(
                f"No images found: {root_dir}"
            )

        self.transform = transforms.Compose(
            [
                transforms.Resize(
                    (image_size, image_size)
                ),
                transforms.ToTensor(),
            ]
        )

    def __len__(self):
        return len(self.files)

    def __getitem__(self, index):
        path = self.files[index]

        image = Image.open(
            path
        ).convert("RGB")

        return self.transform(
            image
        )


class VAE(nn.Module):
    def __init__(
        self,
        latent_dim=32,
    ):
        super().__init__()

        self.encoder = nn.Sequential(
            nn.Conv2d(
                3,
                32,
                4,
                2,
                1,
            ),
            nn.ReLU(),
            nn.Conv2d(
                32,
                64,
                4,
                2,
                1,
            ),
            nn.ReLU(),
            nn.Conv2d(
                64,
                128,
                4,
                2,
                1,
            ),
            nn.ReLU(),
        )

        self.fc_mu = nn.Linear(
            128 * 8 * 8,
            latent_dim,
        )

        self.fc_logvar = nn.Linear(
            128 * 8 * 8,
            latent_dim,
        )

        self.fc_decode = nn.Linear(
            latent_dim,
            128 * 8 * 8,
        )

        self.decoder = nn.Sequential(
            nn.ConvTranspose2d(
                128,
                64,
                4,
                2,
                1,
            ),
            nn.ReLU(),
            nn.ConvTranspose2d(
                64,
                32,
                4,
                2,
                1,
            ),
            nn.ReLU(),
            nn.ConvTranspose2d(
                32,
                3,
                4,
                2,
                1,
            ),
            nn.Sigmoid(),
        )

    def encode(self, x):
        feature = self.encoder(x)

        feature = feature.view(
            feature.size(0),
            -1,
        )

        mu = self.fc_mu(
            feature
        )

        logvar = self.fc_logvar(
            feature
        )

        return mu, logvar

    def reparameterize(
        self,
        mu,
        logvar,
    ):
        std = torch.exp(
            0.5 * logvar
        )

        eps = torch.randn_like(
            std
        )

        return (
            mu
            + eps * std
        )

    def decode(self, z):
        feature = self.fc_decode(
            z
        )

        feature = feature.view(
            -1,
            128,
            8,
            8,
        )

        return self.decoder(
            feature
        )

    def forward(self, x):
        mu, logvar = self.encode(
            x
        )

        z = self.reparameterize(
            mu,
            logvar,
        )

        reconstruction = self.decode(
            z
        )

        return (
            reconstruction,
            mu,
            logvar,
        )


def vae_loss(
    reconstruction,
    original,
    mu,
    logvar,
):
    reconstruction_loss = F.mse_loss(
        reconstruction,
        original,
        reduction="mean",
    )

    kl_loss = -0.5 * torch.mean(
        1
        + logvar
        - mu.pow(2)
        - logvar.exp()
    )

    total_loss = (
        reconstruction_loss
        + BETA * kl_loss
    )

    return (
        total_loss,
        reconstruction_loss,
        kl_loss,
    )


def evaluate(
    model,
    loader,
    device,
):
    model.eval()

    total = 0.0
    reconstruction_total = 0.0
    kl_total = 0.0
    count = 0

    with torch.no_grad():
        for images in loader:
            images = images.to(
                device
            )

            reconstruction, mu, logvar = (
                model(images)
            )

            loss, recon_loss, kl_loss = (
                vae_loss(
                    reconstruction,
                    images,
                    mu,
                    logvar,
                )
            )

            batch_size = images.size(0)

            total += (
                loss.item()
                * batch_size
            )

            reconstruction_total += (
                recon_loss.item()
                * batch_size
            )

            kl_total += (
                kl_loss.item()
                * batch_size
            )

            count += batch_size

    if count == 0:
        raise RuntimeError(
            "Validation 데이터가 없습니다."
        )

    return (
        total / count,
        reconstruction_total / count,
        kl_total / count,
    )


def main() -> None:
    args = parse_args()

    if args.epochs < 1:
        raise ValueError(
            "--epochs는 1 이상이어야 합니다."
        )

    if args.latent < 1:
        raise ValueError(
            "--latent는 1 이상이어야 합니다."
        )

    set_seed(SEED)

    paths = dataset_paths(
        args.dataset
    )

    train_dataset = FlatImageDataset(
        paths["split_train"],
        image_size=IMAGE_SIZE,
    )

    val_dataset = FlatImageDataset(
        paths["split_val"],
        image_size=IMAGE_SIZE,
    )

    test_dataset = FlatImageDataset(
        paths["split_test"],
        image_size=IMAGE_SIZE,
    )

    generator = torch.Generator()
    generator.manual_seed(SEED)

    train_loader = DataLoader(
        train_dataset,
        batch_size=BATCH_SIZE,
        shuffle=True,
        generator=generator,
    )

    val_loader = DataLoader(
        val_dataset,
        batch_size=BATCH_SIZE,
        shuffle=False,
    )

    test_loader = DataLoader(
        test_dataset,
        batch_size=BATCH_SIZE,
        shuffle=False,
    )

    eval_loader = (
        val_loader
        if args.eval_split == "val"
        else test_loader
    )

    device = torch.device(
        "cuda"
        if torch.cuda.is_available()
        else "cpu"
    )

    print("Device     :", device)
    print("Train      :", len(train_dataset))
    print("Val        :", len(val_dataset))
    print("Test       :", len(test_dataset))
    print("Eval Split :", args.eval_split)
    print("Eval Only  :", args.eval_only)

    model = VAE(
        latent_dim=args.latent
    ).to(device)

    model_path = (
        paths["model"]
        / (
            f"vae_latent"
            f"{args.latent}"
            f"_e{args.epochs}.pt"
        )
    )

    loss_path = (
        paths["report"]
        / (
            f"vae_loss_latent"
            f"{args.latent}"
            f"_e{args.epochs}.csv"
        )
    )

    if args.eval_only:
        if not model_path.exists():
            raise FileNotFoundError(
                "먼저 같은 Epoch / Latent 조건으로 "
                f"학습해야 합니다: {model_path}"
            )

        state_dict = torch.load(
            model_path,
            map_location=device,
        )

        model.load_state_dict(
            state_dict
        )

        print(
            "Loaded Model:",
            model_path,
        )

    else:
        optimizer = torch.optim.Adam(
            model.parameters(),
            lr=1e-3,
        )

        history = []

        for epoch in range(
            1,
            args.epochs + 1,
        ):
            model.train()

            train_total = 0.0
            train_reconstruction = 0.0
            train_kl = 0.0
            train_count = 0

            for images in train_loader:
                images = images.to(
                    device
                )

                optimizer.zero_grad()

                reconstruction, mu, logvar = (
                    model(images)
                )

                loss, recon_loss, kl_loss = (
                    vae_loss(
                        reconstruction,
                        images,
                        mu,
                        logvar,
                    )
                )

                loss.backward()
                optimizer.step()

                batch_size = images.size(0)

                train_total += (
                    loss.item()
                    * batch_size
                )

                train_reconstruction += (
                    recon_loss.item()
                    * batch_size
                )

                train_kl += (
                    kl_loss.item()
                    * batch_size
                )

                train_count += batch_size

            train_loss = (
                train_total
                / train_count
            )

            train_recon = (
                train_reconstruction
                / train_count
            )

            train_kl_loss = (
                train_kl
                / train_count
            )

            (
                val_loss,
                val_recon,
                val_kl,
            ) = evaluate(
                model,
                val_loader,
                device,
            )

            history.append(
                {
                    "epoch": epoch,
                    "train_loss": train_loss,
                    "train_recon": train_recon,
                    "train_kl": train_kl_loss,
                    "val_loss": val_loss,
                    "val_recon": val_recon,
                    "val_kl": val_kl,
                }
            )

            print(
                f"Epoch "
                f"{epoch:02d}/"
                f"{args.epochs} "
                f"Train={train_loss:.6f} "
                f"Val={val_loss:.6f}"
            )

        torch.save(
            model.state_dict(),
            model_path,
        )

        pd.DataFrame(
            history
        ).to_csv(
            loss_path,
            index=False,
            encoding="utf-8-sig",
        )

    model.eval()

    with torch.no_grad():
        sample = next(
            iter(eval_loader)
        ).to(device)

        mu, _ = model.encode(
            sample
        )

        reconstruction = model.decode(
            mu
        )

        count = min(
            8,
            sample.size(0),
        )

        comparison = torch.cat(
            [
                sample[:count],
                reconstruction[:count],
            ],
            dim=0,
        )

        reconstruction_path = (
            paths["result_vae"]
            / (
                f"reconstruction_"
                f"{args.eval_split}_"
                f"latent{args.latent}"
                f"_e{args.epochs}.png"
            )
        )

        save_image(
            comparison,
            reconstruction_path,
            nrow=count,
        )

        generated_path = None

        if not args.eval_only:
            random_z = torch.randn(
                16,
                args.latent,
                device=device,
            )

            generated = model.decode(
                random_z
            )

            generated_path = (
                paths["result_vae"]
                / (
                    f"generated_samples_"
                    f"latent{args.latent}"
                    f"_e{args.epochs}.png"
                )
            )

            save_image(
                generated,
                generated_path,
                nrow=4,
            )

    print()
    print("Model          :", model_path)

    if loss_path.exists():
        print("Loss           :", loss_path)

    print(
        "Reconstruction :",
        reconstruction_path,
    )

    if generated_path is not None:
        print(
            "Random Samples :",
            generated_path,
        )

if __name__ == "__main__":
    main()
