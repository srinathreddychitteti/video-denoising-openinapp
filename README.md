# Video Denoising with BM3D

[![CI](https://github.com/srinathreddychitteti/video-denoising-openinapp/actions/workflows/ci.yml/badge.svg)](https://github.com/srinathreddychitteti/video-denoising-openinapp/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

A command-line tool that removes noise from videos frame by frame with the **BM3D** (Block-Matching and 3D filtering) algorithm and OpenCV, reporting the PSNR of each frame. It was originally written as a take-home assignment for OpenInApp.

## Features

- Denoises each BGR channel of every frame with BM3D.
- Reads local files or downloads them from Google Drive (`--drive-id`).
- Writes MP4 output at the original resolution and frame rate.
- Prints per-frame and average PSNR.
- `--max-frames` for quick previews, since BM3D is computationally heavy.

## Installation

```bash
git clone https://github.com/srinathreddychitteti/video-denoising-openinapp.git
cd video-denoising-openinapp
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

```bash
# Denoise the included sample (preview the first 10 frames)
python video_denoising.py sample_input.mp4 --max-frames 10

# Choose the output file and filter strength
python video_denoising.py input.mp4 -o clean.mp4 --sigma 15

# Download from Google Drive and denoise (repeat --drive-id for more videos)
python video_denoising.py --drive-id <FILE_ID>
```

| Option | Default | Description |
|---|---|---|
| `inputs` | – | one or more local video files |
| `--drive-id ID` | – | Google Drive file to download and process (repeatable) |
| `-o, --output` | `output_videos/<name>_denoised.mp4` | output path (single input only) |
| `--sigma` | `20` | BM3D noise standard deviation. Higher values smooth more. |
| `--max-frames N` | all | process only the first N frames |

**Performance:** BM3D runs on the CPU. On a typical laptop, one 406×720 frame takes about 30 seconds, so the full 823-frame sample takes hours. Use `--max-frames` to try settings first.

## About the PSNR metric

There is no clean reference video, so PSNR is computed between each **input** frame and its **denoised** version. It shows how much the filter changed the frame: lower PSNR means stronger smoothing. It does not measure how close the output is to the true clean signal. The unit tests check that BM3D actually reduces noise, using synthetic frames where the clean image is known.

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

## Files

| File | Description |
|---|---|
| `video_denoising.py` | the denoising tool |
| `sample_input.mp4` | sample noisy video (406×720, 30 fps) |
| `tests/` | unit tests using small synthetic videos |

## License

[MIT](LICENSE) © Srinath Reddy Chitteti
