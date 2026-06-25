import numpy as np
from pathlib import Path
import pysepm
import mir_eval
import librosa


def compute_metrics(
        clean_samples, 
        noisy_samples,
        sr: int,
        save_path = None
    ):
    
    segSNR = pysepm.SNRseg(clean_samples, noisy_samples, sr)
    sdr = si_sdr(clean_samples, noisy_samples)
    lsd_score = lsd_robust(clean_samples, noisy_samples, sr)
    mcd_score = mcd(clean_samples, noisy_samples, sr)

    results_dict = {
        "segSNR": segSNR,
        "SI-SDR": sdr,
        "lsd": lsd_score,
        "mcd": mcd_score,
    }

    if save_path:
        save_path = Path(save_path)
        if save_path.suffix == ".npz":
            np.savez(save_path, **results_dict)
        else:
            np.save(save_path, results_dict)
    # else:
    #     print(f"segSNR: {segSNR:.2f}")
    #     print(f"SDR: {sdr:.2f}")
    #     print(f"LSD: {lsd_score:.2f}")
    #     print(f"MCD: {mcd_score:.2f}")  

    return results_dict


def lsd_robust(ref, est, sr, n_fft=2048, hop_length=512, silence_threshold_db=0):
    # Match lengths
    ref = ref.astype(float) / 32768.0
    est = est.astype(float) / 32768.0

    min_len = min(len(ref), len(est))
    ref, est = ref[:min_len], est[:min_len]

    S_ref = np.abs(librosa.stft(ref, n_fft=n_fft, hop_length=hop_length)) ** 2
    S_est = np.abs(librosa.stft(est, n_fft=n_fft, hop_length=hop_length)) ** 2

    log_ref = 10 * np.log10(S_ref + 1e-12)
    log_est = 10 * np.log10(S_est + 1e-12)

    lsd_per_frame = np.sqrt(np.mean((log_ref - log_est) ** 2, axis=0))

    return np.mean(lsd_per_frame)

def mcd(ref, est, sr, n_mfcc=13, n_fft=2048, hop_length=512):
    
    ref = ref.astype(float) / 32768.0
    est = est.astype(float) / 32768.0
    
    min_len = min(len(ref), len(est))
    ref, est = ref[:min_len], est[:min_len]

    # Compute MFCCs (skip coef 0 — it's just energy, not shape)
    mfcc_ref = librosa.feature.mfcc(y=ref, sr=sr, n_mfcc=n_mfcc,
                                     n_fft=n_fft, hop_length=hop_length)[1:]
    mfcc_est = librosa.feature.mfcc(y=est, sr=sr, n_mfcc=n_mfcc,
                                     n_fft=n_fft, hop_length=hop_length)[1:]

    # MCD per frame
    diff = mfcc_ref - mfcc_est                          # (n_mfcc-1, frames)
    mcd_per_frame = np.sqrt(np.sum(diff ** 2, axis=0))  # L2 across coefs
    return (10 / np.log(10)) * np.mean(mcd_per_frame)   # standard scaling

def si_sdr(reference, estimate):
    #Scale-Invariant Signal-to-Distortion Ratio (SI-SDR)
    reference = reference - np.mean(reference)
    estimate = estimate - np.mean(estimate)
    
    alpha = np.dot(estimate, reference) / np.dot(reference, reference)
    projection = alpha * reference
    noise = estimate - projection
    
    return 10 * np.log10(np.dot(projection, projection) / np.dot(noise, noise))
