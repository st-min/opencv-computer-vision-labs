import argparse
import os
import cv2 as cv


def photo_to_cartoon(
    image_path: str,
    output_path: str,
    blur_ksize: int = 5,
    block_size: int = 9,
    c_value: int = 9,
    bilateral_d: int = 9,
    sigma_color: float = 250.0,
    sigma_space: float = 250.0,
    show_gui: bool = True,
) -> None:
    """Convert an input photo into a cartoon-style image using bilateral smoothing and adaptive edge masking."""
    image = cv.imread(image_path)
    if image is None:
        raise FileNotFoundError(f"Could not read input image: {image_path}")

    # 1. Convert to grayscale and denoise with a median filter
    gray = cv.cvtColor(image, cv.COLOR_BGR2GRAY)
    blurred = cv.medianBlur(gray, blur_ksize)

    # 2. Extract crisp dark contour lines via adaptive thresholding
    edges = cv.adaptiveThreshold(
        blurred,
        255,
        cv.ADAPTIVE_THRESH_MEAN_C,
        cv.THRESH_BINARY,
        block_size,
        c_value,
    )

    # 3. Apply edge-preserving color quantization / smoothing with a bilateral filter
    color = cv.bilateralFilter(image, bilateral_d, sigma_color, sigma_space)

    # 4. Combine smoothed color regions with the binary edge mask
    cartoon = cv.bitwise_and(color, color, mask=edges)

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    if not cv.imwrite(output_path, cartoon):
        raise IOError(f"Failed to write output image: {output_path}")

    if show_gui:
        for title, frame in [
            ("1. Grayscale", gray),
            ("2. Median Blurred", blurred),
            ("3. Adaptive Edges", edges),
            ("4. Bilateral Color", color),
            ("5. Cartoon Output", cartoon),
        ]:
            cv.imshow(title, frame)
            if cv.waitKey(0) == 27:  # ESC
                break
        cv.destroyAllWindows()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Convert a photo into a cartoon-style image using OpenCV bilateral filtering and adaptive edge masking."
    )
    parser.add_argument("--input", default="samples/sample_photo.jpg", help="Input image path")
    parser.add_argument("--output", default="outputs/cartoon_output.jpg", help="Output image path")
    parser.add_argument("--blur-ksize", type=int, default=5, help="Median blur kernel size (odd >= 3)")
    parser.add_argument("--block-size", type=int, default=9, help="Adaptive threshold neighborhood size (odd >= 3)")
    parser.add_argument("--c-value", type=int, default=9, help="Constant subtracted from local mean in adaptive threshold")
    parser.add_argument("--bilateral-d", type=int, default=9, help="Pixel neighborhood diameter for bilateral filter")
    parser.add_argument("--sigma-color", type=float, default=250.0, help="Filter sigma in the color space")
    parser.add_argument("--sigma-space", type=float, default=250.0, help="Filter sigma in the coordinate space")
    parser.add_argument("--no-gui", action="store_true", help="Run headless without cv.imshow windows")
    return parser


if __name__ == "__main__":
    args = build_parser().parse_args()
    photo_to_cartoon(
        image_path=args.input,
        output_path=args.output,
        blur_ksize=args.blur_ksize,
        block_size=args.block_size,
        c_value=args.c_value,
        bilateral_d=args.bilateral_d,
        sigma_color=args.sigma_color,
        sigma_space=args.sigma_space,
        show_gui=not args.no_gui,
    )
    print(f"Saved cartoon image to: {args.output}")
