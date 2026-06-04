import numpy as np
from scipy.ndimage import label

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
        n_min: int = 20
):
    
    mu = spec.mean(1)
    sigma = spec.std(1)
    mask = np.ones_like(spec)
    mask[spec < (mu + z_score_value*sigma)[:, None]] = 0 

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
    return spec * mask





