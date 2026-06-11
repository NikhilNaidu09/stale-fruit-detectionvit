from pathlib import Path
import torch
from torch.utils.data import DataLoader
from torchvision.datasets import ImageFolder
from transformers import (
    ViTImageProcessor,
    ViTForImageClassification
)
from torchvision import transforms
from torch import nn
from tqdm import tqdm

# -----------------------------
# SETTINGS
# -----------------------------

BASE_DIR = (
    Path(__file__)
    .resolve()
    .parent
    .parent
)

DATASET_DIR = (
    BASE_DIR /
    "dataset_fruit"
)

MODEL_SAVE_PATH = (
    BASE_DIR /
    "models" /
    "vit_fruit_classifier.pth"
)

BATCH_SIZE = 8
EPOCHS = 5
LEARNING_RATE = 1e-4

DEVICE = (
    "cuda"
    if torch.cuda.is_available()
    else "cpu"
)

print(
    f"Using device: "
    f"{DEVICE}"
)

# -----------------------------
# IMAGE TRANSFORMS
# -----------------------------

processor = (
    ViTImageProcessor
    .from_pretrained(
        "WinKawaks/vit-tiny-patch16-224"
    )
)

transform = transforms.Compose([
    transforms.Resize((224, 224)),

    transforms.RandomHorizontalFlip(),

    transforms.RandomRotation(20),

    transforms.ColorJitter(
        brightness=0.2,
        contrast=0.2,
        saturation=0.2
    ),

    transforms.ToTensor()
])

# -----------------------------
# DATASET
# -----------------------------

train_dataset = (
    ImageFolder(
        DATASET_DIR /
        "train",
        transform=
        transform
    )
)

validation_dataset = (
    ImageFolder(
        DATASET_DIR /
        "validation",
        transform=
        transform
    )
)

train_loader = (
    DataLoader(
        train_dataset,
        batch_size=
        BATCH_SIZE,
        shuffle=True
    )
)

validation_loader = (
    DataLoader(
        validation_dataset,
        batch_size=
        BATCH_SIZE
    )
)

print(
    train_dataset.classes
)

# -----------------------------
# MODEL
# -----------------------------

model = (
    ViTForImageClassification
    .from_pretrained(
        "WinKawaks/vit-tiny-patch16-224",
        num_labels=
        len(
            train_dataset
            .classes
        ),
        ignore_mismatched_sizes=
        True
    )
)

model.to(
    DEVICE
)

optimizer = (
    torch.optim.AdamW(
        model.parameters(),
        lr=
        LEARNING_RATE
    )
)

criterion = (
    nn.CrossEntropyLoss()
)

# -----------------------------
# TRAINING
# -----------------------------

for epoch in range(
    EPOCHS
):

    model.train()

    total_loss = 0
    correct = 0
    total = 0

    loop = tqdm(
        train_loader
    )

    for (
        images,
        labels
    ) in loop:

        images = images.to(
            DEVICE
        )

        labels = labels.to(
            DEVICE
        )

        outputs = model(
            pixel_values=
            images
        )

        loss = criterion(
            outputs.logits,
            labels
        )

        optimizer.zero_grad()

        loss.backward()

        optimizer.step()

        total_loss += (
            loss.item()
        )

        predictions = (
            torch.argmax(
                outputs.logits,
                dim=1
            )
        )

        correct += (
            predictions
            ==
            labels
        ).sum().item()

        total += (
            labels.size(0)
        )

        accuracy = (
            100 *
            correct /
            total
        )

        loop.set_description(
            f"Epoch "
            f"{epoch+1}"
            f"/{EPOCHS}"
        )

        loop.set_postfix(
            loss=
            loss.item(),

            acc=
            accuracy
        )

    # -----------------
    # VALIDATION
    # -----------------

    model.eval()

    val_correct = 0
    val_total = 0

    with torch.no_grad():

        for (
            images,
            labels
        ) in (
            validation_loader
        ):

            images = (
                images.to(
                    DEVICE
                )
            )

            labels = (
                labels.to(
                    DEVICE
                )
            )

            outputs = model(
                pixel_values=
                images
            )

            predictions = (
                torch.argmax(
                    outputs.logits,
                    dim=1
                )
            )

            val_correct += (
                predictions
                ==
                labels
            ).sum().item()

            val_total += (
                labels.size(0)
            )

    validation_acc = (
        100 *
        val_correct /
        val_total
    )

    print(
        f"\nEpoch "
        f"{epoch+1}"
        f": Validation "
        f"Accuracy = "
        f"{validation_acc:.2f}%"
    )

# -----------------------------
# SAVE MODEL
# -----------------------------

torch.save(
    model.state_dict(),
    MODEL_SAVE_PATH
)

print(
    "\n✅ Fruit model "
    "saved successfully!"
)
