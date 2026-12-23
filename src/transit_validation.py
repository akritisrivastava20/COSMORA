
import numpy as np
import lightkurve as lk
import matplotlib.pyplot as plt
from astropy.timeseries import BoxLeastSquares


def validate_transits():

    print("Loading cleaned TESS data...")

    lc = lk.read("data/processed/pi_mensae_clean.fits")

    time = lc.time.value
    flux = lc.flux.value

    valid = np.isfinite(time) & np.isfinite(flux)
    time = time[valid]
    flux = flux[valid]

    model = BoxLeastSquares(time, flux)

    periods = np.linspace(0.5, 15, 10000)
    durations = np.array([0.05, 0.1, 0.15, 0.2, 0.3])

    results = model.power(periods, durations)

    best_index = np.argmax(results.power)

    period = float(results.period[best_index])
    epoch = float(results.transit_time[best_index])

    duration = float(results.duration[best_index])

    print("\n--- COSMORA TRANSIT VALIDATION ---")
    print(f"Detected period: {period:.5f} days")
    print(f"Transit duration: {duration:.5f} days")
    print(f"Reference epoch: {epoch:.5f} BTJD")

    transit_number = np.round((time - epoch) / period)
    transit_centres = epoch + transit_number * period

    plt.figure(figsize=(12, 6))

    count = 0

    for number, centre in enumerate(
        np.unique(transit_centres)
    ):

        mask = np.abs(time - centre) < 0.20

        if np.sum(mask) < 5:
            continue

        relative_time = (time[mask] - centre) * 24

        plt.scatter(
            relative_time,
            flux[mask],
            s=8,
            alpha=0.6,
            label=f"Transit {number + 1}"
        )

        count += 1

    plt.axvline(0, linestyle="--", alpha=0.6)

    plt.xlabel("Time from Predicted Transit Centre (hours)")
    plt.ylabel("Normalized Flux")

    plt.title(
        "COSMORA | Individual Transit Event Verification"
    )

    plt.grid(alpha=0.3)
    plt.legend()
    plt.tight_layout()

    plt.savefig(
        "reports/figures/transit_validation.png",
        dpi=300
    )

    plt.show()

    print("\nTransit windows plotted:", count)
    print("Validation plot saved successfully!")


if __name__ == "__main__":
    validate_transits()
