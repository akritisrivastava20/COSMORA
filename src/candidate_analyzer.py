
import numpy as np
import lightkurve as lk
import matplotlib.pyplot as plt
from astropy.timeseries import BoxLeastSquares


def analyze_candidate(
    input_file="data/processed/pi_mensae_clean.fits"
):
    lc = lk.read(input_file)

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
    best_index = np.argmax(results.power)

    best_period = float(results.period[best_index])
    best_duration = float(results.duration[best_index])
    best_depth = float(results.depth[best_index])
    radius_ratio = np.sqrt(abs(best_depth))
    stellar_radius_solar = 1.10
    solar_to_earth = 109.1

    planet_radius_earth = (
        radius_ratio * stellar_radius_solar * solar_to_earth
    )

    print("\n--- COSMORA CANDIDATE ANALYSIS ---")
    print(f"Radius ratio: {radius_ratio:.6f}")
    print(f"Radius ratio (%): {radius_ratio * 100:.3f}%")
    print(f"Orbital period: {best_period:.5f} days")
    print(f"Transit duration: {best_duration:.5f} days")
    print(f"BLS depth: {best_depth:.8f}")
    print(f"BLS depth: {best_depth * 1e6:.2f} ppm")
    print(f"Estimated planet radius: {planet_radius_earth:.3f} Earth radii")

    folded = lc.fold(
        period=best_period,
        epoch_time=results.transit_time[best_index]
    )

    phase = folded.phase.value
    folded_flux = folded.flux.value

    valid = np.isfinite(phase) & np.isfinite(folded_flux)
    phase = phase[valid]
    folded_flux = folded_flux[valid]

    # Keep the central transit region
    mask = (phase >= -0.3) & (phase <= 0.3)
    phase = phase[mask]
    folded_flux = folded_flux[mask]

    # Calculate median brightness in phase bins
    bin_edges = np.arange(-0.3, 0.31, 0.01)
    bin_centres = (bin_edges[:-1] + bin_edges[1:]) / 2

    median_flux = []

    for i in range(len(bin_edges) - 1):
        points = folded_flux[
            (phase >= bin_edges[i]) &
            (phase < bin_edges[i + 1])
        ]

        if len(points) > 0:
            median_flux.append(np.median(points))
        else:
            median_flux.append(np.nan)

    plt.figure(figsize=(11, 5))

    plt.scatter(
        phase,
        folded_flux,
        s=3,
        alpha=0.12,
        label="Individual observations"
    )

    plt.plot(
        bin_centres,
        median_flux,
        "o-",
        markersize=4,
        label="Median phase bins"
    )

    plt.xlabel("Orbital Phase (days)")
    plt.ylabel("Normalized Flux")
    plt.title("COSMORA | Binned Transit Light Curve")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()

    plt.savefig(
        "reports/figures/binned_transit.png",
        dpi=300
    )

    plt.show()


if __name__ == "__main__":
    analyze_candidate()
