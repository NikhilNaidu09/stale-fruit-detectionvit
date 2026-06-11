import torch
from torchvision import transforms
from transformers import (
    ViTForImageClassification
)
from PIL import Image
from pathlib import Path

# -----------------------------
# DEVICE
# -----------------------------

device = torch.device(
    "cuda"
    if torch.cuda.is_available()
    else "cpu"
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

MODEL_PATH = (
    BASE_DIR /
    "models" /
    "vit_stale_fruit.pth"
)

# -----------------------------
# CLASS LABELS
# -----------------------------

CLASS_NAMES = [
    "fresh",
    "rotten",
    "semi_rotten"
]

# -----------------------------
# IMAGE TRANSFORM
# -----------------------------

transform = transforms.Compose([

    transforms.Resize(
        (224, 224)
    ),

    transforms.ToTensor(),

    transforms.Normalize(
        mean=[0.5, 0.5, 0.5],
        std=[0.5, 0.5, 0.5]
    )
])

# -----------------------------
# LOAD MODEL
# -----------------------------

model = (
    ViTForImageClassification
    .from_pretrained(

        "WinKawaks/vit-tiny-patch16-224",

        num_labels=3,

        ignore_mismatched_sizes=True
    )
)

model.load_state_dict(
    torch.load(
        MODEL_PATH,
        map_location=device
    )
)

model.to(device)

model.eval()

# -----------------------------
# PREDICTION FUNCTION
# -----------------------------

def predict_image(
    image_path
):

    image = Image.open(
        image_path
    ).convert("RGB")

    image = transform(
        image
    ).unsqueeze(0)

    image = image.to(
        device
    )

    with torch.no_grad():

        outputs = model(
            pixel_values=image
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

    prediction = (
        CLASS_NAMES[
            predicted.item()
        ]
    )

    confidence_score = (
        confidence.item() *
        100
    )

    return {
        "prediction":
        prediction,

        "confidence":
        round(
            confidence_score,
            2
        )
    }