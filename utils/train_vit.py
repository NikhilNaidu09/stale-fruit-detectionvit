import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from torchvision import datasets, transforms
from transformers import ViTForImageClassification
from tqdm import tqdm
from pathlib import Path

# -----------------------------
# DEVICE
# -----------------------------

device = torch.device(
    "cuda"
    if torch.cuda.is_available()
    else "cpu"
)

print(
    f"Using device: {device}"
)

# -----------------------------
# PATHS
# -----------------------------

BASE_DIR = (
    Path(__file__)
    .resolve()
    .parent
    .parent
)

TRAIN_DIR = (
    BASE_DIR /
    "dataset" /
    "train"
)

VALIDATION_DIR = (
    BASE_DIR /
    "dataset" /
    "validation"
)

MODEL_SAVE_PATH = (
    BASE_DIR /
    "models" /
    "vit_stale_fruit.pth"
)

# -----------------------------
# IMAGE TRANSFORMS
# -----------------------------

transform = transforms.Compose([

    transforms.Resize(
        (224, 224)
    ),

    transforms.RandomHorizontalFlip(),

    transforms.RandomRotation(
        10
    ),

    transforms.ColorJitter(
        brightness=0.2
    ),

    transforms.ToTensor(),

    transforms.Normalize(
        mean=[0.5, 0.5, 0.5],
        std=[0.5, 0.5, 0.5]
    )
])

# -----------------------------
# DATASETS
# -----------------------------

train_dataset = (
    datasets.ImageFolder(
        TRAIN_DIR,
        transform=transform
    )
)

validation_dataset = (
    datasets.ImageFolder(
        VALIDATION_DIR,
        transform=transform
    )
)

# -----------------------------
# DATALOADERS
# -----------------------------

train_loader = DataLoader(
    train_dataset,
    batch_size=64,
    shuffle=True
)

validation_loader = (
    DataLoader(
        validation_dataset,
        batch_size=16,
        shuffle=False
    )
)

# -----------------------------
# CLASS LABELS
# -----------------------------

print(
    train_dataset.classes
)

num_classes = len(
    train_dataset.classes
)

# -----------------------------
# LOAD PRETRAINED ViT
# -----------------------------

model = (
    ViTForImageClassification
    .from_pretrained(

        "WinKawaks/vit-tiny-patch16-224",

        num_labels=num_classes,

        ignore_mismatched_sizes=True
    )
)

model.to(device)

# -----------------------------
# LOSS & OPTIMIZER
# -----------------------------

criterion = nn.CrossEntropyLoss()

optimizer = torch.optim.AdamW(
    model.parameters(),
    lr=1e-4
)

# -----------------------------
# TRAINING SETTINGS
# -----------------------------

EPOCHS = 3

best_accuracy = 0

# -----------------------------
# TRAINING LOOP
# -----------------------------

for epoch in range(
    EPOCHS
):

    print(
        f"\nEpoch "
        f"{epoch + 1}"
        f"/{EPOCHS}"
    )

    model.train()

    running_loss = 0
    correct = 0
    total = 0

    progress_bar = tqdm(
        train_loader
    )

    for images, labels in (
        progress_bar
    ):

        images = (
            images.to(device)
        )

        labels = (
            labels.to(device)
        )

        optimizer.zero_grad()

        outputs = model(
            pixel_values=images
        )

        loss = criterion(
            outputs.logits,
            labels
        )

        loss.backward()

        optimizer.step()

        running_loss += (
            loss.item()
        )

        _, predicted = (
            torch.max(
                outputs.logits,
                1
            )
        )

        total += (
            labels.size(0)
        )

        correct += (
            predicted
            == labels
        ).sum().item()

        accuracy = (
            100 *
            correct /
            total
        )

        progress_bar.set_description(
            f"Loss: "
            f"{loss.item():.4f} "
            f"Acc: "
            f"{accuracy:.2f}%"
        )

    # -------------------------
    # VALIDATION
    # -------------------------

    model.eval()

    correct = 0
    total = 0

    with torch.no_grad():

        for (
            images,
            labels
        ) in (
            validation_loader
        ):

            images = (
                images.to(
                    device
                )
            )

            labels = (
                labels.to(
                    device
                )
            )

            outputs = model(
                pixel_values=
                images
            )

            _, predicted = (
                torch.max(
                    outputs.logits,
                    1
                )
            )

            total += (
                labels.size(0)
            )

            correct += (
                predicted
                == labels
            ).sum().item()

    validation_accuracy = (
        100 *
        correct /
        total
    )

    print(
        f"Validation "
        f"Accuracy: "
        f"{validation_accuracy:.2f}%"
    )

    # Save Best Model
    if (
        validation_accuracy >
        best_accuracy
    ):

        best_accuracy = (
            validation_accuracy
        )

        torch.save(
            model.state_dict(),
            MODEL_SAVE_PATH
        )

        print(
            "✅ Best "
            "model saved!"
        )

print(
    "\n🎉 Training "
    "Completed!"
)