import os
import shutil
import random
from pathlib import Path
from PIL import Image

# -----------------------------
# PATHS
# -----------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DATASET = (
    BASE_DIR /
    "raw_datasets" /
    "fruit-quality-classification"
)

FINAL_DATASET = (
    BASE_DIR /
    "dataset"
)

# -----------------------------
# CLASS MAPPING
# -----------------------------

CLASS_MAPPING = {
    "Good Quality_Fruits": "fresh",
    "Mixed Qualit_Fruits": "semi_rotten",
    "Bad Quality_Fruits": "rotten"
}

# -----------------------------
# TRAIN / VALIDATION / TEST
# -----------------------------

TRAIN_SPLIT = 0.7
VALIDATION_SPLIT = 0.15
TEST_SPLIT = 0.15

random.seed(42)

# -----------------------------
# CREATE FOLDERS
# -----------------------------

for split in [
    "train",
    "validation",
    "test"
]:
    for label in [
        "fresh",
        "semi_rotten",
        "rotten"
    ]:

        folder = (
            FINAL_DATASET /
            split /
            label
        )

        folder.mkdir(
            parents=True,
            exist_ok=True
        )

# -----------------------------
# IMAGE VALIDATION
# -----------------------------

def is_valid_image(image_path):

    try:
        with Image.open(image_path) as img:
            img.verify()

        return True

    except:
        return False

# -----------------------------
# PROCESS DATASET
# -----------------------------

for raw_folder, label in (
    CLASS_MAPPING.items()
):

    folder_path = (
        RAW_DATASET /
        raw_folder
    )

    image_paths = []

    # Traverse subfolders
    for root, _, files in os.walk(folder_path):

        for file in files:

            if file.lower().endswith(
                (
                    ".jpg",
                    ".jpeg",
                    ".png"
                )
            ):

                image_path = (
                    Path(root) / file
                )

                if is_valid_image(
                    image_path
                ):
                    image_paths.append(
                        image_path
                    )

    # Shuffle images
    random.shuffle(image_paths)

    total_images = len(image_paths)

    train_end = int(
        total_images *
        TRAIN_SPLIT
    )

    validation_end = int(
        total_images *
        (
            TRAIN_SPLIT +
            VALIDATION_SPLIT
        )
    )

    train_images = (
        image_paths[:train_end]
    )

    validation_images = (
        image_paths[
            train_end:
            validation_end
        ]
    )

    test_images = (
        image_paths[
            validation_end:
        ]
    )

    split_data = {
        "train":
        train_images,

        "validation":
        validation_images,

        "test":
        test_images
    }

    # Copy Images
    for split, images in (
        split_data.items()
    ):

        for image_path in images:

            destination = (
                FINAL_DATASET /
                split /
                label /
                image_path.name
            )

            shutil.copy(
                image_path,
                destination
            )

print(
    "✅ Dataset prepared successfully!"
)