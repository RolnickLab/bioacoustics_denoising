import numpy as np
import librosa
from scipy.signal import stft, istft


def wav_to_samples(
    filepath: str
):
    samples, sr = librosa.load(filepath, sr=None)
    return samples, sr

def samples_to_spec(
    samples: np.ndarray,
    n_fft: int = 2048,
    hop_length: int = 512

):
    _, _, spec = stft(
        samples,
        nfft=n_fft,
        noverlap=n_fft - hop_length,
        nperseg=n_fft,
        padded=True
    )
    return spec

def spec_to_samples(
    spec: np.ndarray,
    n_fft: int = 2048,
    hop_length: int = 512,
    len_original_samples: int = None
):
    _, samples = istft(
        spec,
        nfft=n_fft,
        noverlap=n_fft - hop_length,
        nperseg=n_fft,
        input_onesided=True
    )
    if len_original_samples is not None:
        samples = samples[:len_original_samples]
    return samples


def _amp_to_db(x, top_db=80.0, eps=np.finfo(np.float64).eps):
    """
    Convert the input tensor from amplitude to decibel scale.
    """
    x_db = 20 * np.log10(np.abs(x) + eps)
    return np.maximum(x_db, np.max(x_db, axis=-1, keepdims=True) - top_db)

