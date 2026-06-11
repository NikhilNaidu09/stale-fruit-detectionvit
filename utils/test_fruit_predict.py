from predict_fruit import (
    predict_fruit
)

test_images = [

    "uploads/fresh.jpg",

    "uploads/rotten.jpg",

    "uploads/semi.jpg"
]

for image_path in test_images:

    result = predict_fruit(
        image_path
    )

    print(
        "\nImage:",
        image_path
    )

    print(
        result
    )