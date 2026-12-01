import sys

import cv2
import numpy as np
import pandas as pd
import torch
import torchvision
from PIL import Image


def main() -> None:
    print("=" * 60)
    print("Subject 11 - Day 01 Environment Check")
    print("=" * 60)

    print("Python      :", sys.version.split()[0])
    print("OpenCV      :", cv2.__version__)
    print("NumPy       :", np.__version__)
    print("Pandas      :", pd.__version__)
    print("PyTorch     :", torch.__version__)
    print("TorchVision :", torchvision.__version__)
    print("Pillow      :", Image.__version__)

    print("-" * 60)

    cuda_available = torch.cuda.is_available()

    print("CUDA Available :", cuda_available)

    if cuda_available:
        print("GPU            :", torch.cuda.get_device_name(0))
    else:
        print("GPU            : CPU mode")

    print("=" * 60)
    print("Environment check completed.")


if __name__ == "__main__":
    main()
