import cv2
import numpy as np
import pytest

from video_denoising import denoise_frame, parse_args, process_video


def make_noisy_video(path, frames=3, size=(48, 32)):
    rng = np.random.default_rng(0)
    width, height = size
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), 10, (width, height))
    clean = np.full((height, width, 3), 128, dtype=np.uint8)
    for _ in range(frames):
        noise = rng.normal(0, 20, clean.shape)
        writer.write(np.clip(clean + noise, 0, 255).astype(np.uint8))
    writer.release()


def test_denoise_frame_reduces_noise():
    rng = np.random.default_rng(1)
    clean = np.full((32, 32, 3), 100, dtype=np.uint8)
    noisy = np.clip(clean + rng.normal(0, 20, clean.shape), 0, 255).astype(np.uint8)

    denoised = denoise_frame(noisy, sigma=20)

    assert denoised.shape == noisy.shape and denoised.dtype == np.uint8
    assert cv2.PSNR(clean, denoised) > cv2.PSNR(clean, noisy)


def test_process_video_writes_every_frame(tmp_path):
    source = tmp_path / "noisy.mp4"
    output = tmp_path / "out" / "clean.mp4"
    make_noisy_video(source, frames=3)

    result = process_video(str(source), str(output), sigma=20, verbose=False)

    assert result.frames == 3
    assert result.average_psnr > 0
    cap = cv2.VideoCapture(str(output))
    assert int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) == 3
    cap.release()


def test_max_frames_limits_processing(tmp_path):
    source = tmp_path / "noisy.mp4"
    make_noisy_video(source, frames=4)

    result = process_video(str(source), str(tmp_path / "o.mp4"), max_frames=2, verbose=False)

    assert result.frames == 2


def test_unreadable_input_raises(tmp_path):
    with pytest.raises(ValueError):
        process_video(str(tmp_path / "missing.mp4"), str(tmp_path / "o.mp4"), verbose=False)


def test_cli_requires_an_input():
    with pytest.raises(SystemExit):
        parse_args([])
