
import lightkurve as lk
import matplotlib.pyplot as plt


def plot_lightcurve(
    file_path="data/raw/pi_mensae_tess.fits"
):
    lightcurve = lk.read(file_path)

    ax = lightcurve.plot(
        color="royalblue",
        linewidth=0.8
    )

    ax.set_title("COSMORA | Pi Mensae — TESS Light Curve")
    ax.set_xlabel("Time (BTJD)")
    ax.set_ylabel("Normalized Flux")

    plt.tight_layout()
    plt.savefig(
        "reports/figures/pi_mensae_lightcurve.png",
        dpi=300
    )

    plt.show()

    print("Light curve plot saved successfully!")


if __name__ == "__main__":
    plot_lightcurve()

