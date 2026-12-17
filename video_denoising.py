"""Denoise videos frame by frame with BM3D.

Examples:
    python video_denoising.py sample_input.mp4
    python video_denoising.py input.mp4 -o clean.mp4 --sigma 15 --max-frames 50
    python video_denoising.py --drive-id 1AQDLDkZTFXBkZcgyV4PZz9oA8Jw5dm88
"""

import argparse
import os
import sys
import tempfile
from dataclasses import dataclass
from typing import Optional

import bm3d
import cv2
import numpy as np

OUTPUT_DIR = "output_videos"
DEFAULT_SIGMA = 20.0


@dataclass
class DenoiseResult:
    frames: int
    average_psnr: float


def denoise_frame(frame: np.ndarray, sigma: float = DEFAULT_SIGMA) -> np.ndarray:
    """Run BM3D on each BGR channel of a uint8 frame and return a uint8 frame."""
    denoised = np.empty_like(frame)
    for channel in range(frame.shape[2]):
        result = bm3d.bm3d(frame[:, :, channel].astype(np.float64), sigma_psd=sigma)
        denoised[:, :, channel] = np.clip(result, 0, 255).astype(np.uint8)
    return denoised


def process_video(
    input_path: str,
    output_path: str,
    sigma: float = DEFAULT_SIGMA,
    max_frames: Optional[int] = None,
    verbose: bool = True,
) -> DenoiseResult:
    """Denoise every frame of ``input_path`` and write the result to ``output_path``.

    PSNR is measured between each input frame and its denoised version. With no
    clean reference available, it shows how strongly the filter changed the frame.
    """
    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        raise ValueError(f"Couldn't open the video {input_path}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    # mp4v matches the .mp4 container (XVID is meant for .avi).
    out = cv2.VideoWriter(output_path, cv2.VideoWriter_fourcc(*"mp4v"), fps, (width, height))

    frames = 0
    total_psnr = 0.0
    try:
        while max_frames is None or frames < max_frames:
            ok, frame = cap.read()
            if not ok:
                break
            denoised = denoise_frame(frame, sigma)
            psnr = cv2.PSNR(frame, denoised)
            total_psnr += psnr
            frames += 1
            if verbose:
                print(f"Frame {frames}: PSNR = {psnr:.2f} dB")
            out.write(denoised)
    finally:
        cap.release()
        out.release()

    if frames == 0:
        raise ValueError(f"No frames could be read from {input_path}")

    average = total_psnr / frames
    if verbose:
        print(f"\nAverage PSNR over {frames} frames: {average:.2f} dB")
        print(f"Saved {output_path}")
    return DenoiseResult(frames=frames, average_psnr=average)


def download_from_drive(drive_id: str, output_path: str) -> None:
    import gdown  # only needed for --drive-id

    gdown.download(f"https://drive.google.com/uc?id={drive_id}", output_path, quiet=False)


def parse_args(argv=None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Denoise videos with BM3D.")
    parser.add_argument("inputs", nargs="*", help="local video files to denoise")
    parser.add_argument("--drive-id", action="append", default=[],
                        help="Google Drive file ID to download and denoise (repeatable)")
    parser.add_argument("-o", "--output",
                        help="output file (only with a single input); "
                             f"default: {OUTPUT_DIR}/<name>_denoised.mp4")
    parser.add_argument("--sigma", type=float, default=DEFAULT_SIGMA,
                        help=f"BM3D noise standard deviation (default {DEFAULT_SIGMA})")
    parser.add_argument("--max-frames", type=int,
                        help="only process the first N frames (BM3D is slow)")
    args = parser.parse_args(argv)
    if not args.inputs and not args.drive_id:
        parser.error("give at least one video file or --drive-id")
    if args.output and len(args.inputs) + len(args.drive_id) > 1:
        parser.error("--output can only be used with a single input")
    return args


def main(argv=None) -> int:
    args = parse_args(argv)

    jobs = [(path, os.path.splitext(os.path.basename(path))[0]) for path in args.inputs]
    tmpdir = tempfile.mkdtemp() if args.drive_id else None
    for drive_id in args.drive_id:
        path = os.path.join(tmpdir, f"{drive_id}.mp4")
        download_from_drive(drive_id, path)
        jobs.append((path, drive_id))

    for path, name in jobs:
        output = args.output or os.path.join(OUTPUT_DIR, f"{name}_denoised.mp4")
        try:
            process_video(path, output, sigma=args.sigma, max_frames=args.max_frames)
        except ValueError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1
    print("Processing complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
