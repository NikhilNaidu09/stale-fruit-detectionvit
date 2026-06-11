from pathlib import Path

base = Path("dataset")

for split in [
    "train",
    "validation",
    "test"
]:
    print(f"\n{split.upper()}")

    for cls in [
        "fresh",
        "semi_rotten",
        "rotten"
    ]:

        count = len(
            list(
                (
                    base /
                    split /
                    cls
                ).glob("*")
            )
        )

        print(
            f"{cls}: {count}"
        )