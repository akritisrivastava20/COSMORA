
import numpy as np
import lightkurve as lk
import batman
import matplotlib.pyplot as plt
from astropy.timeseries import BoxLeastSquares
import os


def validate_duration():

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

    period = 6.27018701
    epoch = 1325.498960

    # Fine BLS duration search
    print("Running fine-duration BLS analysis...")

    bls = BoxLeastSquares(time, flux)

    durations = np.arange(0.05, 0.151, 0.005)

    bls_powers = []

    for duration in durations:

        result = bls.power(
            np.array([period]),
            duration
        )

        bls_powers.append(float(result.power[0]))

    best_index = np.argmax(bls_powers)

    bls_duration = durations[best_index]

    # BATMAN physical model
    rp = 0.01733557635
    a = 6.69906353
    inc = 82.119339

    params = batman.TransitParams()

    params.t0 = epoch
    params.per = period
    params.rp = rp
    params.a = a
    params.inc = inc
    params.ecc = 0.0
    params.w = 90.0
    params.limb_dark = "quadratic"
    params.u = [0.3, 0.2]

    inclination = np.radians(inc)

    impact = a * np.cos(inclination)

    def calculate_duration(radius):

        inside = (1 + radius) ** 2 - impact ** 2

        if inside <= 0:
            return np.nan

        argument = (
            np.sqrt(inside) /
            (a * np.sin(inclination))
        )

        if argument > 1:
            return np.nan

        return (
            period / np.pi *
            np.arcsin(argument) * 24
        )

    model_duration = calculate_duration(rp)

    # Phase-folded observational data
    phase_days = (
        (time - epoch + period / 2) % period
        - period / 2
    )

    phase_hours = phase_days * 24

    selected = np.abs(phase_days) < 0.20

    phase = phase_days[selected]
    observed_flux = flux[selected]

    bin_width = 0.005

    edges = np.arange(-0.20, 0.2001, bin_width)

    centres = (edges[:-1] + edges[1:]) / 2

    median_flux = []

    for i in range(len(edges) - 1):

        points = observed_flux[
            (phase >= edges[i]) &
            (phase < edges[i + 1])
        ]

        if len(points) >= 3:
            median_flux.append(np.median(points))
        else:
            median_flux.append(np.nan)

    median_flux = np.array(median_flux)

    # Estimate observed duration using half-depth crossings
    baseline_mask = (
        (np.abs(centres) > 0.12) &
        (np.abs(centres) < 0.19) &
        np.isfinite(median_flux)
    )

    baseline = np.median(median_flux[baseline_mask])

    transit_mask = (
        (np.abs(centres) < 0.10) &
        np.isfinite(median_flux)
    )

    observed_minimum = np.min(median_flux[transit_mask])

    observed_depth = baseline - observed_minimum

    threshold = baseline - 0.5 * observed_depth

    central_index = np.argmin(
        np.abs(centres)
    )

    left_index = central_index
    right_index = central_index

    while (
        left_index > 0
        and np.isfinite(median_flux[left_index - 1])
        and median_flux[left_index - 1] < threshold
    ):
        left_index -= 1

    while (
        right_index < len(median_flux) - 1
        and np.isfinite(median_flux[right_index + 1])
        and median_flux[right_index + 1] < threshold
    ):
        right_index += 1

    observed_duration = (
        centres[right_index] -
        centres[left_index]
    ) * 24

    # Generate smooth BATMAN model
    model_time = epoch + np.linspace(-0.20, 0.20, 1000)

    model = batman.TransitModel(params, model_time)

    model_flux = model.light_curve(params) + 0.0000638828

    model_phase = (model_time - epoch) * 24

    # Report
    print("\n--- COSMORA TRANSIT DURATION VALIDATION ---")

    print("Original BLS duration: 0.100 days (2.40 hours)")

    print("Fine-grid BLS duration:", bls_duration, "days")
    print("Fine-grid BLS duration:", bls_duration * 24, "hours")

    print("BATMAN theoretical duration:", model_duration, "hours")

    print("Observed half-depth duration:", observed_duration, "hours")

    print("Observed transit depth:", observed_depth * 1e6, "ppm")

    # Plot
    plt.figure(figsize=(12, 6))

    plt.scatter(
        phase_hours[selected],
        observed_flux,
        s=4,
        alpha=0.15,
        label="TESS observations"
    )

    plt.plot(
        centres * 24,
        median_flux,
        "o",
        markersize=3,
        label="Binned TESS observations"
    )

    plt.plot(
        model_phase,
        model_flux,
        linewidth=2,
        label="BATMAN physical model"
    )

    plt.axhline(
        threshold,
        linestyle="--",
        color="red",
        label="Observed half-depth threshold"
    )

    plt.xlabel("Time from Transit Centre (hours)")
    plt.ylabel("Normalized Flux")
    plt.title("COSMORA | Transit Duration Validation")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()

    os.makedirs("reports/figures", exist_ok=True)

    plt.savefig(
        "reports/figures/transit_duration_validation.png",
        dpi=300
    )

    plt.show()


if __name__ == "__main__":
    validate_duration()
