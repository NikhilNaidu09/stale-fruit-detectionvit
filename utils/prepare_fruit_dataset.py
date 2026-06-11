import random
import shutil
from pathlib import Path

# -----------------------------
# SETTINGS
# -----------------------------

random.seed(42)

BASE_DIR = (
    Path(__file__)
    .resolve()
    .parent
    .parent
)

RAW_DATASET = (
    BASE_DIR /
    "raw_datasets" /
    "fruit-quality-classification"
)

FINAL_DATASET = (
    BASE_DIR /
    "dataset_fruit"
)

FRUITS = [
    "apple",
    "banana",
    "orange",
    "guava",
    "pomegranate",
    "mango",
    "grape"
]

SPLITS = {
    "train": 0.7,
    "validation": 0.15,
    "test": 0.15
}

# -----------------------------
# CREATE FOLDERS
# -----------------------------

for split in SPLITS:

    for fruit in FRUITS:

        folder = (
            FINAL_DATASET /
            split /
            fruit
        )

        folder.mkdir(
            parents=True,
            exist_ok=True
        )

# -----------------------------
# COLLECT IMAGES
# -----------------------------

for fruit in FRUITS:

    print(
        f"\nProcessing "
        f"{fruit}"
    )

    all_images = []

    # Go inside:
    # Good Quality_Fruits
    # Bad Quality_Fruits
    # Mixed Qualit_Fruits

    for quality_folder in (
        RAW_DATASET.iterdir()
    ):

        if not (
            quality_folder.is_dir()
        ):
            continue

        # Check every folder
        # inside quality folder

        for folder in (
            quality_folder.iterdir()
        ):

            folder_name = (
                folder.name
                .lower()
            )

            # Example:
            # mango in mango_bad
            # grape in grape_bad

            if (
                fruit
                in folder_name
            ):

                images = list(
                    folder.glob("*")
                )

                all_images.extend(
                    images
                )

    random.shuffle(
        all_images
    )

    total = len(
        all_images
    )

    if total == 0:

        print(
            f"No images found "
            f"for {fruit}"
        )

        continue

    train_count = int(
        total * 0.7
    )

    validation_count = int(
        total * 0.15
    )

    train_images = (
        all_images[
            :train_count
        ]
    )

    validation_images = (
        all_images[
            train_count:
            train_count +
            validation_count
        ]
    )

    test_images = (
        all_images[
            train_count +
            validation_count:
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

    for (
        split,
        image_list
    ) in (
        split_data.items()
    ):

        save_folder = (
            FINAL_DATASET /
            split /
            fruit
        )

        for img in image_list:

            save_path = (
                save_folder /
                img.name
            )

            shutil.copy2(
                img,
                save_path
            )

    print(
        f"Added "
        f"{total} "
        f"images"
    )

print(
    "\n✅ Fruit dataset "
    "prepared successfully!"
)