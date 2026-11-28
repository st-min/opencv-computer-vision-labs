import argparse
import os
import numpy as np
import cv2 as cv

# Calibrated camera parameters matching the landscape chessboard capture
DEFAULT_K = np.array(
    [
        [935.64197163, 0.0, 963.02886755],
        [0.0, 924.48881325, 513.33345825],
        [0.0, 0.0, 1.0],
    ],
    dtype=np.float64,
)
DEFAULT_DIST_COEFF = np.array(
    [-0.01728153, 0.11668051, -0.0026063, 0.00025818, -0.12958552],
    dtype=np.float64,
)
BOARD_CRITERIA = (
    cv.CALIB_CB_ADAPTIVE_THRESH
    + cv.CALIB_CB_NORMALIZE_IMAGE
    + cv.CALIB_CB_FAST_CHECK
)


def build_hi_wireframes(board_cellsize: float):
    """Construct 3D lower/upper polygon pairs spelling 'Hi' on the chessboard plane (Z=0 to Z=-cellsize)."""
    h_lower = board_cellsize * np.array(
        [
            [1, 1, 0], [2, 1, 0], [2, 2.5, 0], [3, 2.5, 0],
            [3, 1, 0], [4, 1, 0], [4, 5, 0], [3, 5, 0],
            [3, 3.5, 0], [2, 3.5, 0], [2, 5, 0], [1, 5, 0],
        ],
        dtype=np.float64,
    )
    h_upper = h_lower.copy()
    h_upper[:, 2] = -board_cellsize

    i_dot_lower = board_cellsize * np.array(
        [[5, 1, 0], [6, 1, 0], [6, 2, 0], [5, 2, 0]],
        dtype=np.float64,
    )
    i_dot_upper = i_dot_lower.copy()
    i_dot_upper[:, 2] = -board_cellsize

    i_stem_lower = board_cellsize * np.array(
        [[5, 2.5, 0], [6, 2.5, 0], [6, 5, 0], [5, 5, 0]],
        dtype=np.float64,
    )
    i_stem_upper = i_stem_lower.copy()
    i_stem_upper[:, 2] = -board_cellsize

    return [
        (h_lower, h_upper),
        (i_dot_lower, i_dot_upper),
        (i_stem_lower, i_stem_upper),
    ]


def draw_ar_overlay(
    img: np.ndarray,
    obj_points: np.ndarray,
    wireframes,
    board_pattern: tuple[int, int],
    K: np.ndarray = DEFAULT_K,
    dist_coeff: np.ndarray = DEFAULT_DIST_COEFF,
) -> tuple[np.ndarray, bool]:
    """Detect chessboard corners, solve camera pose via solvePnP, and project 3D 'Hi' wireframes onto the frame."""
    out = img.copy()
    success, img_points = cv.findChessboardCorners(out, board_pattern, BOARD_CRITERIA)
    if not success:
        return out, False

    _, rvec, tvec = cv.solvePnP(obj_points, img_points, K, dist_coeff)

    for lower, upper in wireframes:
        line_lower, _ = cv.projectPoints(lower, rvec, tvec, K, dist_coeff)
        line_upper, _ = cv.projectPoints(upper, rvec, tvec, K, dist_coeff)
        cv.polylines(out, [np.int32(line_lower)], True, (255, 0, 0), 2)
        cv.polylines(out, [np.int32(line_upper)], True, (0, 0, 255), 2)
        for b, t in zip(line_lower, line_upper):
            cv.line(out, np.int32(b.flatten()), np.int32(t.flatten()), (0, 255, 0), 2)

    R, _ = cv.Rodrigues(rvec)
    camera_pos = (-R.T @ tvec).flatten()
    info = f"XYZ: [{camera_pos[0]:.3f} {camera_pos[1]:.3f} {camera_pos[2]:.3f}]"
    cv.putText(out, info, (10, 25), cv.FONT_HERSHEY_DUPLEX, 0.6, (0, 255, 0))
    return out, True


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="PnP camera pose estimation and 3D 'Hi' AR overlay on a chessboard.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--video", help="Input chessboard video path (.mp4 / .mov)")
    group.add_argument("--image", help="Input single chessboard image path for headless/static AR projection")
    parser.add_argument("--output", default="outputs/ar_pose_output.png", help="Output path when using --image")
    parser.add_argument("--board-cols", type=int, default=8, help="Inner corner columns (default: 8)")
    parser.add_argument("--board-rows", type=int, default=6, help="Inner corner rows (default: 6)")
    parser.add_argument("--cell-size", type=float, default=0.029, help="Chessboard square size in meters (default: 0.029)")
    parser.add_argument("--no-gui", action="store_true", help="Disable cv.imshow window in --image mode")
    return parser


if __name__ == "__main__":
    args = build_parser().parse_args()
    board_pattern = (args.board_cols, args.board_rows)
    obj_points = args.cell_size * np.array(
        [[c, r, 0] for r in range(board_pattern[1]) for c in range(board_pattern[0])],
        dtype=np.float64,
    )
    wireframes = build_hi_wireframes(args.cell_size)

    if args.image:
        frame = cv.imread(args.image)
        if frame is None:
            raise FileNotFoundError(f"Cannot read input image: {args.image}")
        rendered, detected = draw_ar_overlay(frame, obj_points, wireframes, board_pattern)
        os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
        cv.imwrite(args.output, rendered)
        print(f"Chessboard detected: {detected} | Saved AR output to: {args.output}")
        if not args.no_gui:
            cv.imshow("Pose Estimation (Chessboard)", rendered)
            cv.waitKey(0)
            cv.destroyAllWindows()
    else:
        video = cv.VideoCapture(args.video)
        if not video.isOpened():
            raise FileNotFoundError(f"Cannot open input video: {args.video}")
        while True:
            valid, frame = video.read()
            if not valid:
                break
            rendered, _ = draw_ar_overlay(frame, obj_points, wireframes, board_pattern)
            cv.imshow("Pose Estimation (Chessboard)", rendered)
            key = cv.waitKey(10)
            if key == ord(" "):  # Space: pause
                key = cv.waitKey(0)
            if key == 27:  # ESC: exit
                break
        video.release()
        cv.destroyAllWindows()
