import numpy as np
from scipy.signal import stft, istft, savgol_filter

def wiener_filter(noisy_signal: np.ndarray, sample_rate: int,
                  noise_estimate_duration: float = 0.1,
                  frame_size: int = 1024,
                  overlap: float = 0.75) -> np.ndarray:
    """
    Denoise an audio signal using a Wiener filter in the STFT domain.

    Args:
        noisy_signal: 1D float array of the noisy audio
        sample_rate: sample rate in Hz
        noise_estimate_duration: seconds of leading audio assumed to be noise-only
        frame_size: FFT window size (samples)
        overlap: fractional overlap between frames (0–1) --> this controls the smoothing of the output

    Returns:
        Denoised signal as a 1D float array
    """
    hop = int(frame_size * (1 - overlap))

    # 1. Compute STFT of the noisy signal
    freqs, times, Z = stft(noisy_signal, fs=sample_rate,
                           nperseg=frame_size, noverlap=frame_size - hop)
    noisy_power = np.abs(Z) ** 2  # shape: (freq_bins, time_frames)

    # 2. Estimate noise PSD from the first N frames (assumed noise-only)
    noise_frames = int(noise_estimate_duration * sample_rate / hop)
    noise_frames = max(noise_frames, 1)
    noise_psd = np.mean(noisy_power[:, :noise_frames], axis=1, keepdims=True)

    # 3. Estimate signal PSD (noisy power minus noise floor, clipped to 0)
    signal_psd = np.maximum(noisy_power - noise_psd, 0)

    # 4. Compute Wiener gain: H = S_signal / (S_signal + S_noise)
    gain = signal_psd / (signal_psd + noise_psd + 1e-10)  # epsilon avoids /0

    # 5. Apply gain and reconstruct via inverse STFT
    Z_filtered = gain * Z
    _, denoised = istft(Z_filtered, fs=sample_rate,
                        nperseg=frame_size, noverlap=frame_size - hop)
    
    if len(denoised) < len(noisy_signal):
        denoised = np.pad(denoised, (0, len(noisy_signal) - len(denoised)))
    if len(denoised) > len(noisy_signal):
        denoised = denoised[:len(noisy_signal)]

    return denoised.astype(noisy_signal.dtype)

def savitzky_golay(y: np.ndarray, window: int, degree: int, deriv: int = 0, delta: float = 1.0) -> np.ndarray:
    """
    Apply a Savitzky-Golay filter to a 1D signal.

    Args:
        y:       Input signal (1D array)
        window:  Window length — must be odd and > degree
        degree:  Polynomial degree (e.g. 2, 3, 4) --> this is the parameter to tune for more or less smoothing
        deriv:   Derivative order (0 = smooth, 1 = first derivative, etc.)
        delta:   Sample spacing (used when deriv > 0)

    Returns:
        Smoothed (or differentiated) signal
    """
    if window % 2 == 0:
        raise ValueError("window must be odd")
    if degree >= window:
        raise ValueError("degree must be less than window")

    return savgol_filter(y, window_length=window, polyorder=degree,
                         deriv=deriv, delta=delta)
