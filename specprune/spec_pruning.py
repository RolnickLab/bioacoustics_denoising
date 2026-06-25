import numpy as np
from scipy.ndimage import label, median_filter, gaussian_filter
from scipy.signal import fftconvolve
from specprune.utils import _smoothing_filter

def compute_noise_reduce_mask(
        spec: np.ndarray,
        z_score_value: float = 1.5  
):
    
    mu = spec.mean(1)
    sigma = spec.std(1)
    mask = np.ones_like(spec)
    mask[spec < (mu + z_score_value*sigma)[:, None]] = 0 

    return mask

def compute_specprune_mask(
        spec: np.ndarray,
        z_score_value: float = 1,
        n_min: int = 20,
        pruning_or_median: str = 'gaussian_filter'
):
    
    mu = spec.mean(1)
    sigma = spec.std(1)
    Z_score_array = (spec - mu[:, None]) / sigma[:, None]

    if pruning_or_median == 'median_filter':
        Z_score_array = median_filter(Z_score_array, size=(10, 1))
        mask = Z_score_array > z_score_value

    elif pruning_or_median == 'gaussian_filter':
        gaussian_mean = gaussian_filter(spec, (5, 0.25)) 
        mask = gaussian_mean > (mu + z_score_value*sigma)[:, None]

    else:
        mask = np.ones_like(spec)
        mask[Z_score_array < z_score_value] = 0

        labeled = label(mask)[0]

        shp = labeled.shape
        _, size_comp = np.unique(labeled, return_counts=True)
        idx = size_comp[labeled] < n_min
        labeled[idx] = 0
        _, labeled = np.unique(labeled, return_inverse=True)
        labeled = labeled.reshape(shp)

        mask = labeled > 0

    return mask

def apply_mask_to_spec(
        spec: np.ndarray,
        mask: np.ndarray
):
    smoothing_filter = _smoothing_filter()
    mask = fftconvolve(mask, smoothing_filter, mode="same")
    return spec * mask





