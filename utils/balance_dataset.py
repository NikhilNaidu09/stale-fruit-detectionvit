import random
from pathlib import Path
from PIL import Image, ImageEnhance

# -----------------------------
# SETTINGS
# -----------------------------

TARGET_SIZE = 3000
random.seed(42)

BASE_DIR = (
    Path(__file__)
    .resolve()
    .parent
    .parent
)

DATASET_DIR = (
    BASE_DIR /
    "dataset"
)

CLASSES = [
    "fresh",
    "semi_rotten",
    "rotten"
]

# IMPORTANT:
# Only balance TRAIN set
SPLITS = [
    "train"
]

# -----------------------------
# AUGMENTATION
# -----------------------------

def augment_image(image):

    operation = random.choice([
        "flip",
        "rotate",
        "brightness",
        "contrast",
        "crop"
    ])

    if operation == "flip":

        image = image.transpose(
            Image.FLIP_LEFT_RIGHT
        )

    elif operation == "rotate":

        angle = random.choice(
            [10, -10, 15, -15]
        )

        image = image.rotate(
            angle
        )

    elif operation == "brightness":

        enhancer = (
            ImageEnhance.Brightness(
                image
            )
        )

        factor = random.uniform(
            0.7,
            1.3
        )

        image = enhancer.enhance(
            factor
        )

    elif operation == "contrast":

        enhancer = (
            ImageEnhance.Contrast(
                image
            )
        )

        factor = random.uniform(
            0.7,
            1.4
        )

        image = enhancer.enhance(
            factor
        )

    elif operation == "crop":

        width, height = (
            image.size
        )

        left = random.randint(
            0,
            width // 10
        )

        top = random.randint(
            0,
            height // 10
        )

        right = width - random.randint(
            0,
            width // 10
        )

        bottom = height - random.randint(
            0,
            height // 10
        )

        image = image.crop(
            (
                left,
                top,
                right,
                bottom
            )
        )

        image = image.resize(
            (224, 224)
        )

    return image

# -----------------------------
# BALANCE DATASET
# -----------------------------

for split in SPLITS:

    print(
        f"\nProcessing "
        f"{split.upper()}"
    )

    for cls in CLASSES:

        class_path = (
            DATASET_DIR /
            split /
            cls
        )

        images = list(
            class_path.glob("*")
        )

        current_count = len(
            images
        )

        print(
            f"{cls}: "
            f"{current_count}"
        )

        # -----------------
        # DOWNSAMPLE
        # -----------------

        if (
            current_count >
            TARGET_SIZE
        ):

            extra_images = (
                current_count -
                TARGET_SIZE
            )

            remove_images = (
                random.sample(
                    images,
                    extra_images
                )
            )

            for img_path in (
                remove_images
            ):

                img_path.unlink()

            print(
                f"Reduced "
                f"{cls} "
                f"to "
                f"{TARGET_SIZE}"
            )

        # -----------------
        # UPSAMPLE
        # -----------------

        elif (
            current_count <
            TARGET_SIZE
        ):

            needed = (
                TARGET_SIZE -
                current_count
            )

            source_images = list(
                class_path.glob("*")
            )

            for i in range(
                needed
            ):

                source = (
                    random.choice(
                        source_images
                    )
                )

                image = (
                    Image.open(
                        source
                    )
                    .convert("RGB")
                )

                aug_image = (
                    augment_image(
                        image
                    )
                )

                save_name = (
                    f"aug_{i}_"
                    f"{source.name}"
                )

                save_path = (
                    class_path /
                    save_name
                )

                aug_image.save(
                    save_path
                )

            print(
                f"Increased "
                f"{cls} "
                f"to "
                f"{TARGET_SIZE}"
            )

        else:

            print(
                f"{cls} "
                f"already balanced"
            )

print(
    "\n✅ Dataset "
    "balanced successfully!"
)