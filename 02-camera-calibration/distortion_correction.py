import argparse
import os
import numpy as np
import cv2 as cv

# Calibrated intrinsic parameters derived from camera_calibration.py
DEFAULT_K = np.array(
    [
        [923.89766921, 0.0, 565.91228702],
        [0.0, 934.88715625, 960.22700838],
        [0.0, 0.0, 1.0],
    ],
    dtype=np.float64,
)
DEFAULT_DIST_COEFF = np.array(
    [-0.01840987, 0.11370086, -0.00015746, 0.00221229, -0.11312259],
    dtype=np.float64,
)


def rectify_image(
    image_path: str,
    output_path: str,
    K: np.ndarray = DEFAULT_K,
    dist_coeff: np.ndarray = DEFAULT_DIST_COEFF,
    show_gui: bool = False,
) -> None:
    """Apply geometric lens distortion correction to a single still image."""
    img = cv.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"Cannot read input image: {image_path}")

    map1, map2 = cv.initUndistortRectifyMap(
        K, dist_coeff, None, None, (img.shape[1], img.shape[0]), cv.CV_32FC1
    )
    rectified = cv.remap(img, map1, map2, interpolation=cv.INTER_LINEAR)

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    if not cv.imwrite(output_path, rectified):
        raise IOError(f"Failed to save rectified image: {output_path}")

    if show_gui:
        cv.imshow("Geometric Distortion Correction (Rectified)", rectified)
        cv.waitKey(0)
        cv.destroyAllWindows()


def run_video_rectification(
    video_file: str,
    K: np.ndarray = DEFAULT_K,
    dist_coeff: np.ndarray = DEFAULT_DIST_COEFF,
) -> None:
    """Play a video with real-time Tab toggle between Original and Rectified views."""
    video = cv.VideoCapture(video_file)
    if not video.isOpened():
        raise FileNotFoundError(f"Cannot read input video: {video_file}")

    show_rectify = True
    map1, map2 = None, None
    while True:
        valid, img = video.read()
        if not valid:
            break

        info = "Original"
        if show_rectify:
            if map1 is None or map2 is None:
                map1, map2 = cv.initUndistortRectifyMap(
                    K, dist_coeff, None, None, (img.shape[1], img.shape[0]), cv.CV_32FC1
                )
            img = cv.remap(img, map1, map2, interpolation=cv.INTER_LINEAR)
            info = "Rectified"

        cv.putText(img, info, (10, 25), cv.FONT_HERSHEY_DUPLEX, 0.6, (0, 255, 0))
        cv.imshow("Geometric Distortion Correction", img)

        key = cv.waitKey(10)
        if key == ord(" "):  # Space: pause
            key = cv.waitKey(0)
        if key == 27:  # ESC: exit
            break
        elif key == ord("\t"):  # Tab: toggle original / rectified
            show_rectify = not show_rectify
            key = cv.waitKey(0)

    video.release()
    cv.destroyAllWindows()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Geometric lens distortion correction using calibrated K and distortion coefficients.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--video", help="Input video path for interactive Original/Rectified playback")
    group.add_argument("--image", help="Input still image path for single-frame rectification")
    parser.add_argument("--output", default="outputs/rectified.png", help="Output path when using --image")
    parser.add_argument("--no-gui", action="store_true", help="Disable cv.imshow window in --image mode")
    return parser


if __name__ == "__main__":
    args = build_parser().parse_args()
    if args.image:
        rectify_image(args.image, args.output, show_gui=not args.no_gui)
        print(f"Saved rectified image to: {args.output}")
    else:
        run_video_rectification(args.video)
