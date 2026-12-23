
import numpy as np
import lightkurve as lk
from astropy.timeseries import BoxLeastSquares
import matplotlib.pyplot as plt
import os


def analyze_uncertainty():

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
    best = np.argmax(results.power)

    period = float(results.period[best])
    duration = float(results.duration[best])
    epoch = float(results.transit_time[best])

    numbers = np.round((time - epoch) / period).astype(int)

    rng = np.random.default_rng(42)

    event_depths = []
    event_errors = []

    print("\n--- COSMORA TRANSIT UNCERTAINTY REPORT ---")

    for number in np.unique(numbers):

        centre = epoch + number * period
        difference = time - centre

        inside = np.abs(difference) < duration / 2

        outside = (
            (np.abs(difference) > duration) &
            (np.abs(difference) < 0.20)
        )

        transit_flux = flux[inside]
        baseline_flux = flux[outside]

        if len(transit_flux) < 10 or len(baseline_flux) < 10:
            continue

        def calculate_depth(a, b):
            baseline = np.median(b)
            return (baseline - np.median(a)) / baseline * 1e6

        depth = calculate_depth(transit_flux, baseline_flux)

        bootstrap = []

        for _ in range(2000):

            sample_inside = rng.choice(
                transit_flux,
                size=len(transit_flux),
                replace=True
            )

            sample_outside = rng.choice(
                baseline_flux,
                size=len(baseline_flux),
                replace=True
            )

            bootstrap.append(
                calculate_depth(sample_inside, sample_outside)
            )

        uncertainty = np.std(bootstrap)

        event_depths.append(depth)
        event_errors.append(uncertainty)

        print(
            f"Event {number}: "
            f"{depth:.2f} +/- {uncertainty:.2f} ppm"
        )

    if event_depths:

        print("\nMean depth:",
              round(np.mean(event_depths), 2), "ppm")

        print("Mean measurement uncertainty:",
              round(np.mean(event_errors), 2), "ppm")

        os.makedirs("reports/figures", exist_ok=True)

        plt.figure(figsize=(10, 5))

        plt.errorbar(
            range(1, len(event_depths) + 1),
            event_depths,
            yerr=event_errors,
            fmt="o",
            capsize=5
        )

        plt.axhline(
            np.mean(event_depths),
            linestyle="--",
            label="Mean depth"
        )

        plt.xlabel("Transit Event")
        plt.ylabel("Transit Depth (ppm)")
        plt.title("COSMORA | Transit Depth with Uncertainty")
        plt.legend()
        plt.grid(alpha=0.3)
        plt.tight_layout()

        plt.savefig(
            "reports/figures/transit_uncertainty.png",
            dpi=300
        )

        plt.show()


if __name__ == "__main__":
    analyze_uncertainty()
