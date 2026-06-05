import argparse
from pathlib import Path

import numpy as np

from specprune.audio2spec import wav_to_samples, samples_to_db, spec_to_samples
from specprune.spec_pruning import (
    compute_noise_reduce_mask,
    compute_specprune_mask,
    apply_mask_to_spec,
)
from specprune.filters import wiener_filter, savitzky_golay
from specprune.evaluate import compute_metrics

# -----------------------------------------------------------------------------
# Configuration
# -----------------------------------------------------------------------------

NOIZEUS_PATH = "/home/mila/j/julien.boussard/scratch/birdsong_noizeus"
DATA_PATH = "data/example.wav" # Loop through recording + save plots 
METHOD = "specprune"  # options: noise_reduce, specprune, wiener_filter, savitzky_golay
SAVE_METRICS_PATH = "metrics.npy"
SAVE_OUTPUT_PATH = None  # set to path like "denoised.wav" if you want to save output audio

# STFT / spectrogram parameters
N_FFT = 2048
HOP_LENGTH = 512

# Spec pruning mask parameters
NOISE_REDUCE_Z_SCORE = 1.5
SPEC_PRUNE_Z_SCORE = 1.0
SPEC_PRUNE_MIN_REGION_SIZE = 20

# Wiener filter parameters
WIENER_NOISE_ESTIMATE_DURATION = 0.1
WIENER_FRAME_SIZE = 1024
WIENER_OVERLAP = 0.75

# Savitzky-Golay parameters
SAVGOL_WINDOW = 11
SAVGOL_DEGREE = 3


def apply_denoising(
    method: str,
    samples: np.ndarray,
    spec: np.ndarray,
    sr: int,
) -> np.ndarray:
    """Denoise using the specified method.

    For mask-based methods, this applies a binary mask to the STFT and reconstructs
    the audio with the original phase. For signal-based methods, it denoises directly.
    """
    if method == "noise_reduce":
        magnitude = np.abs(spec)
        mask = compute_noise_reduce_mask(magnitude, z_score_value=NOISE_REDUCE_Z_SCORE)
        denoised_spec = apply_mask_to_spec(spec, mask)
        return spec_to_samples(
            denoised_spec,
            n_fft=N_FFT,
            hop_length=HOP_LENGTH,
            len_original_samples=len(samples),
        )

    if method == "specprune":
        magnitude = np.abs(spec)
        mask = compute_specprune_mask(
            magnitude,
            z_score_value=SPEC_PRUNE_Z_SCORE,
            n_min=SPEC_PRUNE_MIN_REGION_SIZE,
        )
        denoised_spec = apply_mask_to_spec(spec, mask)
        return spec_to_samples(
            denoised_spec,
            n_fft=N_FFT,
            hop_length=HOP_LENGTH,
            len_original_samples=len(samples),
        )

    if method == "wiener_filter":
        return wiener_filter(
            samples,
            sample_rate=sr,
            noise_estimate_duration=WIENER_NOISE_ESTIMATE_DURATION,
            frame_size=WIENER_FRAME_SIZE,
            overlap=WIENER_OVERLAP,
        )

    if method == "savitzky_golay":
        return savitzky_golay(
            samples,
            window=SAVGOL_WINDOW,
            degree=SAVGOL_DEGREE,
        )

    raise ValueError(
        f"Unsupported method '{method}'. Choose one of: noise_reduce, specprune, wiener_filter, savitzky_golay"
    )


def main(
    data_path: str,
    method: str,
    save_metrics_path: str | None,
):
    samples, sr = wav_to_samples(data_path)
    spec = samples_to_db(samples, N_FFT, HOP_LENGTH)

    denoised_samples = apply_denoising(method, samples, spec, sr)

    if save_metrics_path:
        compute_metrics(samples, denoised_samples, sr, save_path=save_metrics_path)
        print(f"Saved metrics to {save_metrics_path}")
    else:
        compute_metrics(samples, denoised_samples, sr)

    if SAVE_OUTPUT_PATH:
        try:
            import soundfile as sf

            sf.write(SAVE_OUTPUT_PATH, denoised_samples, sr)
            print(f"Saved denoised audio to {SAVE_OUTPUT_PATH}")
        except ImportError:
            print(
                "soundfile not installed; skipping saving denoised audio. "
                "Install soundfile to enable WAV output."
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run denoising and compute metrics.")
    parser.add_argument(
        "--data-path",
        default=DATA_PATH,
        help="Path to the input WAV audio file.",
    )
    parser.add_argument(
        "--method",
        default=METHOD,
        choices=[
            "noise_reduce",
            "specprune",
            "wiener_filter",
            "savitzky_golay",
        ],
        help="Denoising method to apply.",
    )
    parser.add_argument(
        "--save-metrics-path",
        default=SAVE_METRICS_PATH,
        help="Path to save computed metric results as a .npy file.",
    )
    args = parser.parse_args()
    main(args.data_path, args.method, args.save_metrics_path)
