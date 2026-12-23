
import numpy as np
import lightkurve as lk
from astropy.timeseries import BoxLeastSquares


def block_sample(values, block_size, rng):
    values = np.asarray(values)
    sampled = []

    while len(sampled) < len(values):
        start = rng.integers(
            0, max(1, len(values) - block_size + 1)
        )
        block = values[start:start + block_size]
        sampled.extend(block)

    return np.array(sampled[:len(values)])


def calculate_depth(inside, outside):
    baseline = np.median(outside)
    return (baseline - np.median(inside)) / baseline * 1e6


def analyze_blocks():

    lc = lk.read("data/processed/pi_mensae_clean.fits")

    time = lc.time.value
    flux = lc.flux.value

    valid = np.isfinite(time) & np.isfinite(flux)
    time = time[valid]
    flux = flux[valid]

    order = np.argsort(time)
    time = time[order]
    flux = flux[order]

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

    print("\n--- COSMORA BLOCK BOOTSTRAP ---")
    print("Period:", round(period, 5), "days")

    for number in np.unique(numbers):

        centre = epoch + number * period
        difference = time - centre

        inside_mask = np.abs(difference) < duration / 2

        outside_mask = (
            (np.abs(difference) > duration) &
            (np.abs(difference) < 0.20)
        )

        inside = flux[inside_mask]
        outside = flux[outside_mask]

        if len(inside) < 20 or len(outside) < 20:
            continue

        print(f"\nTransit {number}")

        for block_size in [5, 10, 20]:

            estimates = []

            for _ in range(1000):

                sampled_inside = block_sample(
                    inside, block_size, rng
                )

                sampled_outside = block_sample(
                    outside, block_size, rng
                )

                estimates.append(
                    calculate_depth(
                        sampled_inside,
                        sampled_outside
                    )
                )

            uncertainty = np.std(estimates)

            print(
                f"Block size {block_size}: "
                f"Uncertainty = {uncertainty:.2f} ppm"
            )


if __name__ == "__main__":
    analyze_blocks()
