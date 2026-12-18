"""Center-crop and resize a photo for profile-art assets."""

import argparse
from pathlib import Path

from PIL import Image, ImageOps


def positive_int(value: str) -> int:
    """Parse a positive integer for the output size."""
    try:
        size = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("size must be a positive integer") from exc
    if size <= 0:
        raise argparse.ArgumentTypeError("size must be a positive integer")
    return size


def prepare_photo(input_path: Path, output_path: Path, size: int) -> None:
    if input_path.resolve() == output_path.resolve():
        raise ValueError("input and output paths must be different")

    with Image.open(input_path) as source:
        image = ImageOps.exif_transpose(source)
        has_alpha = (
            image.mode in ("RGBA", "LA")
            or (image.mode == "P" and "transparency" in image.info)
        )
        image = image.convert("RGBA" if has_alpha else "RGB")
        image = ImageOps.fit(
            image,
            (size, size),
            method=Image.Resampling.LANCZOS,
            centering=(0.5, 0.5),
        )

        if output_path.suffix.lower() in (".jpg", ".jpeg") and has_alpha:
            background = Image.new("RGB", image.size, "white")
            background.paste(image, mask=image.getchannel("A"))
            image = background

        image.save(output_path)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Center-crop a photo to a square and resize it."
    )
    parser.add_argument("input", type=Path, help="source image")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="destination image (default: <input>_prepared.png)",
    )
    parser.add_argument(
        "--size",
        type=positive_int,
        default=512,
        help="width and height of the square output (default: 512)",
    )
    args = parser.parse_args()

    output_path = args.output or args.input.with_name(
        "{}_prepared.png".format(args.input.stem)
    )
    try:
        prepare_photo(args.input, output_path, args.size)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print("Prepared photo: {}".format(output_path))


if __name__ == "__main__":
    main()