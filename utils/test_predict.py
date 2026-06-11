from predict_vit import (
    predict_image
)

test_images = [

    "uploads/fresh.jpg",

    "uploads/rotten.jpg",

    "uploads/semi.jpg"
]

for image_path in test_images:

    result = predict_image(
        image_path
    )

    print("\nImage:", image_path)

    print(result)