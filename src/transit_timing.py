
import numpy as np
import lightkurve as lk
import matplotlib.pyplot as plt
import os
from astropy.timeseries import BoxLeastSquares


def analyze_transit_timing():

    print("Loading COSMORA observations...")

    lc = lk.read("data/processed/pi_mensae_clean.fits")

    time = lc.time.value
    flux = lc.flux.value

    valid = np.isfinite(time) & np.isfinite(flux)
    time = time[valid]
    flux = flux[valid]

    order = np.argsort(time)
    time = time[order]
    flux = flux[order]

    # Global BLS period and epoch
    model = BoxLeastSquares(time, flux)

    periods = np.linspace(0.5, 15, 10000)
    durations = np.array([0.05, 0.1, 0.15, 0.2, 0.3])

    results = model.power(periods, durations)
    best = np.argmax(results.power)

    period = float(results.period[best])
    duration = float(results.duration[best])
    epoch = float(results.transit_time[best])

    print("\n--- COSMORA TRANSIT TIMING ANALYSIS ---")
    print(f"Global period: {period:.5f} days")
    print(f"Global duration: {duration:.5f} days")

    numbers = np.round((time - epoch) / period).astype(int)

    observed_times = []
    calculated_times = []
    event_numbers = []

    offsets = np.arange(-0.10, 0.1001, 0.002)

    for number in np.unique(numbers):

        predicted = epoch + number * period

        window = np.abs(time - predicted) < 0.20

        local_time = time[window]
        local_flux = flux[window]

        if len(local_time) < 30:
            continue

        best_rss = np.inf
        best_centre = None
        best_depth = None

        relative_time = local_time - predicted

        for offset in offsets:

            centre = predicted + offset

            in_transit = (
                np.abs(local_time - centre) < duration / 2
            ).astype(float)

            design = np.column_stack((
                np.ones(len(local_time)),
                relative_time,
                in_transit
            ))

            coefficients, _, _, _ = np.linalg.lstsq(
                design, local_flux, rcond=None
            )

            residuals = local_flux - design @ coefficients
            rss = np.sum(residuals ** 2)

            if rss < best_rss:
                best_rss = rss
                best_centre = centre
                best_depth = coefficients[2]

        # A transit is a downward dip, so its fitted coefficient is negative.
        if best_centre is None or best_depth >= 0:
            continue

        observed_times.append(best_centre)
        calculated_times.append(predicted)
        event_numbers.append(number)

        oc = (best_centre - predicted) * 1440

        print(
            f"Transit {number}: "
            f"Predicted = {predicted:.5f} BTJD | "
            f"Observed = {best_centre:.5f} BTJD | "
            f"O-C = {oc:.2f} minutes"
        )

    if len(observed_times) < 2:
        print("Not enough events for timing analysis.")
        return

    observed_times = np.array(observed_times)
    calculated_times = np.array(calculated_times)
    event_numbers = np.array(event_numbers)

    oc_minutes = (
        observed_times - calculated_times
    ) * 1440

    print("\n--- O-C SUMMARY ---")
    print("Events analysed:", len(oc_minutes))
    print("Mean O-C:", round(np.mean(oc_minutes), 2), "minutes")
    print(
        "O-C standard deviation:",
        round(np.std(oc_minutes), 2),
        "minutes"
    )

    os.makedirs("reports/figures", exist_ok=True)

    plt.figure(figsize=(10, 5))

    plt.axhline(0, linestyle="--", alpha=0.7)

    plt.errorbar(
        event_numbers,
        oc_minutes,
        fmt="o",
        capsize=4
    )

    plt.xlabel("Transit Number")
    plt.ylabel("O-C Timing Difference (minutes)")
    plt.title("COSMORA | Transit Timing Variation Analysis")
    plt.grid(alpha=0.3)
    plt.tight_layout()

    plt.savefig(
        "reports/figures/transit_timing_oc.png",
        dpi=300
    )

    plt.show()

    print("\nO-C diagram saved successfully!")


if __name__ == "__main__":
    analyze_transit_timing()
