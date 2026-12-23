
import numpy as np
import lightkurve as lk
from astropy.timeseries import BoxLeastSquares


def analyze_transit_depths():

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

    print("\n--- COSMORA INDIVIDUAL TRANSIT DEPTHS ---")
    print(f"Period: {period:.5f} days")
    print(f"Duration: {duration:.5f} days")

    transit_numbers = np.round((time - epoch) / period).astype(int)
    unique_numbers = np.unique(transit_numbers)

    depths = []

    for number in unique_numbers:

        centre = epoch + number * period
        difference = time - centre

        in_transit = np.abs(difference) < duration / 2

        out_of_transit = (
            (np.abs(difference) > duration) &
            (np.abs(difference) < 0.20)
        )

        if np.sum(in_transit) < 3 or np.sum(out_of_transit) < 5:
            continue

        baseline = np.median(flux[out_of_transit])
        transit_flux = np.median(flux[in_transit])

        depth_ppm = (baseline - transit_flux) / baseline * 1e6

        depths.append(depth_ppm)

        print(
            f"Transit {number}: "
            f"Depth = {depth_ppm:.2f} ppm | "
            f"In-transit points = {np.sum(in_transit)}"
        )

    if depths:
        print("\n--- SUMMARY ---")
        print("Events measured:", len(depths))
        print("Mean depth:", round(np.mean(depths), 2), "ppm")
        print("Depth standard deviation:",
              round(np.std(depths), 2), "ppm")

    else:
        print("Not enough observations to measure transit depths.")


if __name__ == "__main__":
    analyze_transit_depths()
