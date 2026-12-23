
import numpy as np
import lightkurve as lk
import matplotlib.pyplot as plt
import os
from astropy.timeseries import BoxLeastSquares


def refine_ephemeris():

    print("Loading COSMORA data...")

    lc = lk.read("data/processed/pi_mensae_clean.fits")

    time = lc.time.value
    flux = lc.flux.value

    valid = np.isfinite(time) & np.isfinite(flux)
    time = time[valid]
    flux = flux[valid]

    order = np.argsort(time)
    time = time[order]
    flux = flux[order]

    # Global BLS detection
    model = BoxLeastSquares(time, flux)

    periods = np.linspace(0.5, 15, 10000)
    durations = np.array([0.05, 0.1, 0.15, 0.2, 0.3])

    results = model.power(periods, durations)
    best = np.argmax(results.power)

    period = float(results.period[best])
    duration = float(results.duration[best])
    epoch = float(results.transit_time[best])

    numbers = np.round((time - epoch) / period).astype(int)

    observed_times = []
    event_numbers = []

    # Finer timing search: approximately 0.288-minute steps
    offsets = np.arange(-0.10, 0.10001, 0.0002)

    print("\n--- REFINING INDIVIDUAL TRANSIT TIMES ---")

    for number in np.unique(numbers):

        predicted = epoch + number * period

        window = np.abs(time - predicted) < 0.20

        local_time = time[window]
        local_flux = flux[window]

        if len(local_time) < 30:
            continue

        relative_time = local_time - predicted

        best_rss = np.inf
        best_centre = None
        best_depth = None

        for offset in offsets:

            centre = predicted + offset

            inside = (
                np.abs(local_time - centre) < duration / 2
            ).astype(float)

            design = np.column_stack((
                np.ones(len(local_time)),
                relative_time,
                inside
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

        if best_centre is None or best_depth >= 0:
            continue

        observed_times.append(best_centre)
        event_numbers.append(number)

        print(
            f"Transit {number}: "
            f"Observed time = {best_centre:.6f} BTJD"
        )

    if len(observed_times) < 3:
        print("Not enough events for ephemeris refinement.")
        return

    event_numbers = np.array(event_numbers, dtype=float)
    observed_times = np.array(observed_times)

    # Fit a linear ephemeris: time = epoch + period * transit number
    refined_period, refined_epoch = np.polyfit(
        event_numbers,
        observed_times,
        1
    )

    predicted_times = (
        refined_epoch + refined_period * event_numbers
    )

    residuals_minutes = (
        observed_times - predicted_times
    ) * 1440

    print("\n--- COSMORA REFINED EPHEMERIS ---")
    print(f"Original period: {period:.8f} days")
    print(f"Refined period: {refined_period:.8f} days")
    print(f"Refined epoch: {refined_epoch:.6f} BTJD")

    print("\n--- REFINED O-C RESIDUALS ---")

    for number, residual in zip(
        event_numbers, residuals_minutes
    ):
        print(
            f"Transit {int(number)}: "
            f"O-C = {residual:.3f} minutes"
        )

    print(
        "\nResidual standard deviation:",
        round(np.std(residuals_minutes), 3),
        "minutes"
    )

    os.makedirs("reports/figures", exist_ok=True)

    plt.figure(figsize=(10, 5))

    plt.axhline(0, linestyle="--", alpha=0.7)

    plt.scatter(
        event_numbers,
        residuals_minutes,
        s=70,
        label="Transit timing residuals"
    )

    plt.plot(
        event_numbers,
        residuals_minutes,
        alpha=0.5
    )

    plt.xlabel("Transit Number")
    plt.ylabel("O-C Residual (minutes)")
    plt.title("COSMORA | Refined Orbital Ephemeris")
    plt.grid(alpha=0.3)
    plt.legend()
    plt.tight_layout()

    plt.savefig(
        "reports/figures/refined_ephemeris.png",
        dpi=300
    )

    plt.show()

    print("\nRefined ephemeris plot saved successfully!")


if __name__ == "__main__":
    refine_ephemeris()
