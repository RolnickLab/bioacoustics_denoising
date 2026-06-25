import argparse
from pathlib import Path

import numpy as np

from specprune.audio2spec import wav_to_samples, samples_to_spec, spec_to_samples, _amp_to_db
from specprune.spec_pruning import (
    compute_noise_reduce_mask,
    compute_specprune_mask,
    apply_mask_to_spec,
)
from specprune.filters import wiener_filter, savitzky_golay
from specprune.evaluate import compute_metrics
from specprune.plotting import plot_spec_comparison

# -----------------------------------------------------------------------------
# Configuration
# -----------------------------------------------------------------------------

NOIZEUS_PATH = "/home/mila/j/julien.boussard/scratch/birdsong_noizeus"
DATA_PATH = "data/example.wav" # Loop through recording + save plots 
METHOD = "specprune"  # options: noise_reduce, specprune, wiener_filter, savitzky_golay

# STFT / spectrogram parameters
N_FFT = 2048
HOP_LENGTH = 512

# Spec pruning mask parameters
NOISE_REDUCE_Z_SCORE = 1.5
# SPEC_PRUNE_Z_SCORE = 1.0
SPEC_PRUNE_MIN_REGION_SIZE = 20
SPEC_PRUNE_SEARCH_VALUES = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95, 100]
NOISE_REDUCE_SEARCH_VALUES = [0.25, 0.5, 0.75, 1, 1.25, 1.5, 1.75, 2, 2.25, 2.5, 2.75, 3]
WIENER_OVERLAP_SEARCH_VALUES = [0.5, 0.6, 0.7, 0.8, 0.9, 0.95]
SAVGOL_DEGREE_SEARCH_VALUES = [3, 4, 5, 6, 7, 8, 9, 10]
SPEC_PRUNE_SEARCH_TARGET = "B335_2008-06-17_10-58-00-000000"  # Base recording name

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
    specprune_zscore: float | None = None,
    noise_reduce_z_score: float | None = None,
    wiener_overlap: float | None = None,
    savgol_degree: int | None = None,
) -> np.ndarray:
    """Denoise using the specified method.

    For mask-based methods, this applies a binary mask to the STFT and reconstructs
    the audio with the original phase. For signal-based methods, it denoises directly.
    """
    if method == "noise_reduce":
        magnitude = _amp_to_db(spec)
        z_score_value = noise_reduce_z_score if noise_reduce_z_score is not None else NOISE_REDUCE_Z_SCORE
        mask = compute_noise_reduce_mask(magnitude, z_score_value=z_score_value)
        denoised_spec = apply_mask_to_spec(spec, mask)
        return spec_to_samples(
            denoised_spec,
            n_fft=N_FFT,
            hop_length=HOP_LENGTH,
            len_original_samples=len(samples),
        )

    if method == "specprune":
        magnitude = _amp_to_db(spec)
        z_score_value = specprune_zscore if specprune_zscore is not None else NOISE_REDUCE_Z_SCORE
        mask = compute_specprune_mask(
            magnitude,
            z_score_value=z_score_value,
        )
        denoised_spec = apply_mask_to_spec(spec, mask)
        return spec_to_samples(
            denoised_spec,
            n_fft=N_FFT,
            hop_length=HOP_LENGTH,
            len_original_samples=len(samples),
        )

    if method == "wiener_filter":
        overlap = wiener_overlap if wiener_overlap is not None else WIENER_OVERLAP
        return wiener_filter(
            samples,
            sample_rate=sr,
            noise_estimate_duration=WIENER_NOISE_ESTIMATE_DURATION,
            frame_size=WIENER_FRAME_SIZE,
            overlap=overlap,
        )

    if method == "savitzky_golay":
        degree = savgol_degree if savgol_degree is not None else SAVGOL_DEGREE
        return savitzky_golay(
            samples,
            window=SAVGOL_WINDOW,
            degree=degree,
        )

    raise ValueError(
        f"Unsupported method '{method}'. Choose one of: noise_reduce, specprune, wiener_filter, savitzky_golay"
    )


METHODS = ["specprune", "noise_reduce", "wiener_filter", "savitzky_golay"]


def main(
    data_path: str | None,
    clean_data_path: str | None,
    noizeus_path: str | None,
):
    
    if data_path and clean_data_path:
        samples, sr = wav_to_samples(data_path)
        clean_samples, _ = wav_to_samples(clean_data_path)

        spec = samples_to_spec(samples, N_FFT, HOP_LENGTH)
        for method in METHODS:
            print(f"Running {method} on single file...")
            if method == "specprune":
                denoised_samples = apply_denoising(method, samples, spec, sr)
            elif method == "noise_reduce":
                denoised_samples = apply_denoising(method, samples, spec, sr)
            elif method == "wiener_filter":
                denoised_samples = apply_denoising(method, samples, spec, sr)
            else:
                denoised_samples = apply_denoising(method, samples, spec, sr)

            print(f"Metrics for {method}:")
            compute_metrics(clean_samples, denoised_samples, sr)
        return

    if not noizeus_path:
        raise ValueError(
            "Either --data-path and --clean-data-path must be provided for a single file, or --noizeus-path must point to the Noizeus dataset root."
        )

    root = Path(noizeus_path)
    clean_root = root / "clean"
    noisy_root = root / "noisy"

    if not clean_root.exists() or not noisy_root.exists():
        raise FileNotFoundError(
            f"Expected Noizeus dataset structure under {root}: clean/ and noisy/ directories must exist."
        )

    noise_levels = [0, 5, 10, 15]

    for method in METHODS:
        output_root = Path(NOIZEUS_PATH) / f"results_{method}"
        output_root.mkdir(parents=True, exist_ok=True)

        if method in {"specprune", "noise_reduce", "wiener_filter", "savitzky_golay"}:
            # Discover all available noise types for the target recording
            noise_types = ['forest', 'frogs', 'insect', 'rain', 'swamp', 'town', 'waterfall', 'wind']

            # noise_types = set()
            # for nl in noise_levels:
            #     noise_level_dir = noisy_root / f"{nl}dB"
            #     if not noise_level_dir.exists():
            #         continue
            #     for wav_file in noise_level_dir.glob(f"{SPEC_PRUNE_SEARCH_TARGET}_*.wav"):
            #         # Extract noise type from filename
            #         parts = wav_file.stem.split("_")
            #         base_parts = SPEC_PRUNE_SEARCH_TARGET.split("_")
            #         if len(parts) > len(base_parts):
            #             noise_type = "_".join(parts[len(base_parts):len(base_parts)+1])
            #             noise_types.add(noise_type)
            
            # if not noise_types:
            #     print(f"No matching recordings found for {SPEC_PRUNE_SEARCH_TARGET}")
            #     continue
            
            print(f"Found noise types: {sorted(noise_types)}")
            
            # Hyperparameter search per noise type per noise level
            best_params: dict[str, dict[int, float | int]] = {nt: {} for nt in noise_types}
            
            for noise_type in sorted(noise_types):
                print(f"\n--- Searching hyperparameters for {method} with noise type '{noise_type}' ---")
                for nl in noise_levels:
                    noise_level_dir = noisy_root / f"{nl}dB"
                    if not noise_level_dir.exists():
                        print(f"Warning: expected directory {noise_level_dir} does not exist, skipping.")
                        continue

                    target_pattern = f"{SPEC_PRUNE_SEARCH_TARGET}_{noise_type}_{nl}"
                    matches = [p for p in noise_level_dir.glob("*.wav") if p.stem == target_pattern]
                    if not matches:
                        print(f"Warning: target {target_pattern} not found in {noise_level_dir}, skipping search for {nl}dB.")
                        continue

                    noisy_file = matches[0]
                    name = SPEC_PRUNE_SEARCH_TARGET
                    clean_file = clean_root / f"{name}.wav"
                    if not clean_file.exists():
                        print(f"Warning: missing clean file for {name}: {clean_file}, skipping search.")
                        continue

                    samples, sr = wav_to_samples(noisy_file)
                    clean_samples, _ = wav_to_samples(clean_file)
                    spec = samples_to_spec(samples, N_FFT, HOP_LENGTH)

                    if method == "specprune":
                        search_values = NOISE_REDUCE_SEARCH_VALUES  # SPEC_PRUNE_SEARCH_VALUES
                    elif method == "noise_reduce":
                        search_values = NOISE_REDUCE_SEARCH_VALUES
                    elif method == "wiener_filter":
                        search_values = WIENER_OVERLAP_SEARCH_VALUES
                    else:
                        search_values = SAVGOL_DEGREE_SEARCH_VALUES

                    best_value = None
                    best_sdr = -float("inf")
                    for value in search_values:
                        kwargs = {}
                        if method == "specprune":
                            kwargs["specprune_zscore"] = float(value)
                        elif method == "noise_reduce":
                            kwargs["noise_reduce_z_score"] = float(value)
                        elif method == "wiener_filter":
                            kwargs["wiener_overlap"] = float(value)
                        else:
                            kwargs["savgol_degree"] = int(value)

                        denoised = apply_denoising(method, samples, spec, sr, **kwargs)
                        metrics = compute_metrics(clean_samples, denoised, sr)
                        sdr = metrics.get("SI-SDR")
                        if sdr is None:
                            continue
                        if sdr > best_sdr:
                            best_sdr = sdr
                            best_value = value

                    if best_value is None:
                        if method == "specprune":
                            default_value = NOISE_REDUCE_Z_SCORE
                        elif method == "noise_reduce":
                            default_value = NOISE_REDUCE_Z_SCORE
                        elif method == "wiener_filter":
                            default_value = WIENER_OVERLAP
                        else:
                            default_value = SAVGOL_DEGREE
                        print(f"Search failed for {noise_type} at {nl}dB, using default {default_value}.")
                        best_value = default_value

                    best_params[noise_type][nl] = best_value
                    print(f"Best {method} hyperparameter for {noise_type} at {nl}dB: {best_value} (SI-SDR={best_sdr:.2f})")

            # Run full processing using best per-noise-type parameter
            print(f"\n--- Running full processing for {method} ---")
            for noise_type in sorted(noise_types):
                for nl in noise_levels:
                    noise_level_dir = noisy_root / f"{nl}dB"
                    if not noise_level_dir.exists():
                        continue

                    best_value = best_params[noise_type].get(nl)
                    print(f"best_value USED for {method} {noise_type} at {nl}dB is {best_value}")
                    if best_value is None:
                        if method == "specprune":
                            best_value = NOISE_REDUCE_Z_SCORE
                        elif method == "noise_reduce":
                            best_value = NOISE_REDUCE_Z_SCORE
                        elif method == "wiener_filter":
                            best_value = WIENER_OVERLAP
                        else:
                            best_value = SAVGOL_DEGREE

                    files_to_process: list[tuple[Path, str, Path]] = []
                    suffix = f"_{nl}"
                    token = f"_{noise_type}"
                    for wav_file in noise_level_dir.glob(f"*_{nl}.wav"):
                        stem = wav_file.stem

                        prefix = stem[:-len(suffix)]
                        if not prefix.endswith(token):
                            continue

                        name = prefix[:-len(token)]
                        clean_file = clean_root / f"{name}.wav"
                        if not clean_file.exists():
                            print(f"Missing clean file for {name}: {clean_file}, skipping {wav_file.stem}.")
                            continue

                        files_to_process.append((wav_file, name, clean_file))

                    assert len(files_to_process) > 0, f"No files found for {noise_type} at {nl}dB with token '{token}' and suffix '{suffix}' in {noise_level_dir}"

                    output_dir = output_root / f"{nl}dB"
                    output_dir.mkdir(parents=True, exist_ok=True)

                    for noisy_file, name, clean_file in files_to_process:
                        
                        samples, sr = wav_to_samples(noisy_file)
                        clean_samples, _ = wav_to_samples(clean_file)

                        spec = samples_to_spec(samples, N_FFT, HOP_LENGTH)
                        clean_spec = samples_to_spec(clean_samples, N_FFT, HOP_LENGTH)

                        kwargs = {}
                        if method == "specprune":
                            kwargs["specprune_zscore"] = float(best_value)
                        elif method == "noise_reduce":
                            kwargs["noise_reduce_z_score"] = float(best_value)
                        elif method == "wiener_filter":
                            kwargs["wiener_overlap"] = float(best_value)
                        else:
                            kwargs["savgol_degree"] = int(best_value)

                        denoised_samples = apply_denoising(method, samples, spec, sr, **kwargs)
                        denoised_spec = samples_to_spec(denoised_samples, N_FFT, HOP_LENGTH)

                        metrics_save_path = output_dir / f"metrics_{noisy_file.stem}.npz"
                        plot_save_path = output_dir / f"plot_{noisy_file.stem}_{method}.png"

                        compute_metrics(
                            clean_samples,
                            denoised_samples,
                            sr,
                            save_path=str(metrics_save_path),
                        )

                        plot_spec_comparison(_amp_to_db(clean_spec), _amp_to_db(spec), _amp_to_db(denoised_spec), save_path=str(plot_save_path))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run denoising and compute metrics.")
    parser.add_argument(
        "--data-path",
        default=None,
        help="Path to a noisy WAV audio file for single-file operation. None makes a loop through noizeus-path",
    )
    parser.add_argument(
        "--clean-data-path",
        default=None,
        help="Path to the corresponding clean WAV audio file for single-file operation. None makes a loop through noizeus-path",
    )
    parser.add_argument(
        "--noizeus-path",
        default=NOIZEUS_PATH,
        help="Path to the root Noizeus dataset containing clean/ and noisy/ subdirectories.",
    )
    args = parser.parse_args()
    main(
        args.data_path,
        args.clean_data_path,
        args.noizeus_path
    )
