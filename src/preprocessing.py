
import lightkurve as lk
import matplotlib.pyplot as plt


def preprocess_lightcurve(
    input_file="data/raw/pi_mensae_tess.fits"
):
    print("Loading raw TESS data...")

    lightcurve = lk.read(input_file)

    # Remove invalid observations
    lightcurve = lightcurve.remove_nans()
    lightcurve = lightcurve.remove_outliers()

    print("Removing long-term stellar trends...")

    # Detrend the light curve
    flattened, trend = lightcurve.flatten(
        window_length=401,
        polyorder=2,
        return_trend=True
    )

    # Normalize stellar brightness
    flattened = flattened.normalize()

    flattened.to_fits(
        "data/processed/pi_mensae_clean.fits",
        overwrite=True
    )

    print("Preprocessing completed!")
    return flattened, trend


if __name__ == "__main__":
    clean_lc, trend = preprocess_lightcurve()

    ax = clean_lc.plot(
        color="royalblue",
        linewidth=0.8
    )

    ax.set_title("COSMORA | Cleaned TESS Light Curve")
    ax.set_xlabel("Time (BTJD)")
    ax.set_ylabel("Normalized Flux")

    plt.tight_layout()
    plt.savefig(
        "reports/figures/cleaned_lightcurve.png",
        dpi=300
    )
    plt.show()
