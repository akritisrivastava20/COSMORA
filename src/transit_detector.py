

import numpy as np
import lightkurve as lk
import matplotlib.pyplot as plt
from astropy.timeseries import BoxLeastSquares


def detect_transits(
    input_file="data/processed/pi_mensae_clean.fits"
):
    print("Loading cleaned TESS light curve...")

    lc = lk.read(input_file)

    time = lc.time.value
    flux = lc.flux.value

    valid = np.isfinite(time) & np.isfinite(flux)
    time = time[valid]
    flux = flux[valid]

    order = np.argsort(time)
    time = time[order]
    flux = flux[order]

    print("Running Box Least Squares...")

    model = BoxLeastSquares(time, flux)

    periods = np.linspace(0.5, 15, 10000)
    durations = np.array([0.05, 0.1, 0.15, 0.2, 0.3])

    results = model.power(periods, durations)

    best_index = np.argmax(results.power)

    best_period = float(results.period[best_index])
    best_duration = float(results.duration[best_index])
    best_depth = float(results.depth[best_index])
    best_power = float(results.power[best_index])

    print("\n--- COSMORA: BLS RESULTS ---")
    print(f"Best period: {best_period:.4f} days")
    print(f"Transit duration: {best_duration:.4f} days")
    print(f"Transit depth: {best_depth:.6f}")
    print(f"BLS power: {best_power:.6f}")

    plt.figure(figsize=(12, 5))
    plt.plot(results.period, results.power)

    plt.xlabel("Orbital Period (days)")
    plt.ylabel("BLS Power")
    plt.title("COSMORA | Transit Detection Periodogram")
    plt.grid(alpha=0.3)

    plt.tight_layout()

    plt.savefig(
        "reports/figures/bls_periodogram.png",
        dpi=300
    )

    plt.show()

    return results


if __name__ == "__main__":
    detect_transits()
