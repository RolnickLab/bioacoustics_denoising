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


def plot_spec_comparison(
    spec_clean: np.ndarray,
    spec_noisy: np.ndarray,
    spec_denoised: np.ndarray,
    max_len: int = 861,
    figsize=(20, 12),
    titles=None,
    save_path=None,
    cmap="afmhot",
):
    """Plot clean, noisy, and denoised spectrograms in a stacked figure."""
    if titles is None:
        titles = [
            "Clean spectrogram",
            "Noisy spectrogram",
            "Denoised spectrogram",
        ]

    fig, axs = plt.subplots(3, 1, figsize=figsize, constrained_layout=True)

    vmin = -1 * max(
        np.max(np.abs(spec_clean)),
        np.max(np.abs(spec_noisy)),
        np.max(np.abs(spec_denoised)),
    )
    vmax = max(
        np.max(np.abs(spec_clean)),
        np.max(np.abs(spec_noisy)),
        np.max(np.abs(spec_denoised)),
    )

    for ax, spec, title in zip(
        axs,
        [spec_clean, spec_noisy, spec_denoised],
        titles,
    ):
        print(f"plotting {title} with vmin={vmin:.2f} and vmax={vmax:.2f}")
        print(spec[:, :max_len].shape)
        cax = ax.matshow(
            spec[:, :max_len],
            origin="lower",
            aspect="auto",
            cmap=cmap,
            vmin=vmin,
            vmax=vmax,
        )
        ax.set_title(title)
        fig.colorbar(cax, ax=ax, orientation="vertical")

    if save_path:
        print("SAVING FIGURE TO", save_path)
        plt.savefig(save_path)
    else:
        print("NOT SAVING FIGURE")
        plt.show()
    plt.close()

