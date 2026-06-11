from pathlib import Path
from PIL import Image
import torch
from torchvision import transforms
from transformers import (
    ViTForImageClassification
)

# -----------------------------
# SETTINGS
# -----------------------------

BASE_DIR = (
    Path(__file__)
    .resolve()
    .parent
    .parent
)

MODEL_PATH = (
    BASE_DIR /
    "models" /
    "vit_fruit_classifier.pth"
)

DEVICE = (
    "cuda"
    if torch.cuda.is_available()
    else "cpu"
)

FRUIT_CLASSES = [
    "apple",
    "banana",
    "grape",
    "guava",
    "mango",
    "orange",
    "pomegranate"
]

# -----------------------------
# MODEL
# -----------------------------

model = (
    ViTForImageClassification
    .from_pretrained(
        "WinKawaks/vit-tiny-patch16-224",
        num_labels=7,
        ignore_mismatched_sizes=True
    )
)

model.load_state_dict(
    torch.load(
        MODEL_PATH,
        map_location=
        DEVICE
    )
)

model.to(
    DEVICE
)

model.eval()

# -----------------------------
# TRANSFORM
# -----------------------------

transform = (
    transforms.Compose([
        transforms.Resize(
            (224, 224)
        ),
        transforms.ToTensor()
    ])
)

# -----------------------------
# PREDICT
# -----------------------------

def predict_fruit(
    image_path
):

    image = (
        Image.open(
            image_path
        )
        .convert("RGB")
    )

    image = transform(
        image
    )

    image = (
        image
        .unsqueeze(0)
        .to(DEVICE)
    )

    with torch.no_grad():

        outputs = model(
            pixel_values=
            image
        )

        probabilities = (
            torch.softmax(
                outputs.logits,
                dim=1
            )
        )

        confidence, predicted = (
            torch.max(
                probabilities,
                dim=1
            )
        )

    return {

        "fruit":
        FRUIT_CLASSES[
            predicted.item()
        ],

        "confidence":
        round(
            confidence.item()
            * 100,
            2
        )
    }