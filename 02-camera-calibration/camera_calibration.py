import argparse
import numpy as np
import cv2 as cv


def select_img_from_video(
    video_file: str,
    board_pattern: tuple[int, int],
    select_all: bool = False,
    wait_msec: int = 10,
    wnd_name: str = "Camera Calibration",
):
    """Select chessboard frames interactively (Space: preview corners, Enter: keep, ESC: finish) or collect all frames."""
    video = cv.VideoCapture(video_file)
    if not video.isOpened():
        raise FileNotFoundError(f"Cannot open video file: {video_file}")

    img_select = []
    while True:
        valid, img = video.read()
        if not valid:
            break

        if select_all:
            img_select.append(img)
        else:
            display = img.copy()
            cv.putText(
                display,
                f"NSelect: {len(img_select)}",
                (10, 25),
                cv.FONT_HERSHEY_DUPLEX,
                0.6,
                (0, 255, 0),
            )
            cv.imshow(wnd_name, display)

            key = cv.waitKey(wait_msec)
            if key == ord(" "):  # Space: pause and visualize detected corners
                complete, pts = cv.findChessboardCorners(img, board_pattern)
                cv.drawChessboardCorners(display, board_pattern, pts, complete)
                cv.imshow(wnd_name, display)
                key = cv.waitKey(0)
                if key in (ord("\r"), ord("\n")):  # Enter: select frame
                    img_select.append(img)
            if key == 27:  # ESC: finish selection
                break

    video.release()
    if not select_all:
        cv.destroyAllWindows()
    return img_select


def calib_camera_from_chessboard(
    images,
    board_pattern: tuple[int, int],
    board_cellsize: float,
    K=None,
    dist_coeff=None,
    calib_flags=None,
):
    """Detect 2D chessboard corners across frames and solve intrinsic matrix K and lens distortion coefficients."""
    img_points = []
    gray_shape = None
    for img in images:
        gray = cv.cvtColor(img, cv.COLOR_BGR2GRAY)
        complete, pts = cv.findChessboardCorners(gray, board_pattern)
        if complete:
            img_points.append(pts)
            gray_shape = gray.shape[::-1]

    if len(img_points) == 0:
        raise ValueError("No valid chessboard corners were detected in the selected frames.")

    obj_pts = [[c, r, 0] for r in range(board_pattern[1]) for c in range(board_pattern[0])]
    obj_points = [np.array(obj_pts, dtype=np.float32) * board_cellsize] * len(img_points)

    return cv.calibrateCamera(obj_points, img_points, gray_shape, K, dist_coeff, flags=calib_flags)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Pinhole camera calibration from a chessboard video.")
    parser.add_argument("--video", required=True, help="Input chessboard video path (.mp4 / .mov)")
    parser.add_argument("--board-cols", type=int, default=8, help="Inner corner columns of chessboard (default: 8)")
    parser.add_argument("--board-rows", type=int, default=6, help="Inner corner rows of chessboard (default: 6)")
    parser.add_argument("--cell-size", type=float, default=0.029, help="Chessboard square size in meters (default: 0.029)")
    parser.add_argument("--select-all", action="store_true", help="Use all frames headless without GUI selection")
    return parser


if __name__ == "__main__":
    args = build_parser().parse_args()
    board_pattern = (args.board_cols, args.board_rows)

    img_select = select_img_from_video(args.video, board_pattern, select_all=args.select_all)
    if len(img_select) == 0:
        raise ValueError("No frames were selected for calibration.")

    rms, K, dist_coeff, rvecs, tvecs = calib_camera_from_chessboard(
        img_select, board_pattern, args.cell_size
    )

    print("## Camera Calibration Results")
    print(f"* The number of selected images = {len(img_select)}")
    print(f"* RMS error = {rms}")
    print(f"* Camera matrix (K) = \n{K}")
    print(f"* Distortion coefficient (k1, k2, p1, p2, k3, ...) = {dist_coeff.flatten()}")
