import matplotlib.pyplot as plt
import numpy as np


def plot_spec(
    spec: np.ndarray,
    max_len: int = 861,
    figsize = (20, 4),
    title = "",
    save_path = None,
    cmap = "afmhot" # plt.cm.afmhot
):
    
    fig, ax = plt.subplots(figsize=figsize)
    cax = ax.matshow(
        spec[:, :max_len],
        origin="lower",
        aspect="auto",
        cmap=cmap,
        vmin=-1 * np.max(np.abs(spec)),
        vmax=np.max(np.abs(spec)),
    )
    fig.colorbar(cax)
    ax.set_title(title)
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path)
    else:
        plt.show()
    plt.close()


def plot_mask(
        mask,
        max_len: int = 861,
        aspect = 0.2,
        title = "noise reduce mask",
        save_path = None,
        cmap = "magma"
):
    plt.imshow(mask[::-1, :max_len], aspect=aspect, cmap = cmap)
    plt.title(title)
    if save_path:
        plt.savefig(save_path)
    else:
        plt.show()
    plt.close()

