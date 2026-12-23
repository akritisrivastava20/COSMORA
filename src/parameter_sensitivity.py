
import numpy as np
import lightkurve as lk
import batman
import matplotlib.pyplot as plt
import os
from scipy.optimize import least_squares


def parameter_sensitivity():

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

    period = 6.27018701
    epoch = 1325.498960

    numbers = np.round((time - epoch) / period).astype(int)

    mask = np.zeros(len(time), dtype=bool)

    for number in np.unique(numbers):
        centre = epoch + number * period
        mask |= np.abs(time - centre) < 0.20

    fit_time = time[mask]
    fit_flux = flux[mask]

    params = batman.TransitParams()
    params.t0 = epoch
    params.per = period
    params.rp = 0.013704
    params.a = 15.0
    params.inc = 88.0
    params.ecc = 0.0
    params.w = 90.0
    params.limb_dark = "quadratic"
    params.u = [0.3, 0.2]

    def transit_model(rp, a, inc):

        params.rp = rp
        params.a = a
        params.inc = inc

        model = batman.TransitModel(params, fit_time)

        return model.light_curve(params)

    def residual_function(p):

        rp, a, inc, offset = p

        return transit_model(rp, a, inc) + offset - fit_flux

    print("Finding best-fit parameters...")

    result = least_squares(
        residual_function,
        [0.013704, 15.0, 88.0, 0.0],
        bounds=(
            [0.001, 5.0, 80.0, -0.001],
            [0.05, 40.0, 90.0, 0.001]
        ),
        max_nfev=1000
    )

    best_rp, best_a, best_inc, best_offset = result.x

    best_model = (
        transit_model(best_rp, best_a, best_inc)
        + best_offset
    )

    best_rms = np.sqrt(
        np.mean((fit_flux - best_model) ** 2)
    )

    def transit_duration(rp, a, inc):

        inclination = np.radians(inc)
        impact_parameter = a * np.cos(inclination)

        inside = (1 + rp) ** 2 - impact_parameter ** 2

        if inside <= 0:
            return np.nan

        denominator = a * np.sin(inclination)

        argument = np.sqrt(inside) / denominator

        if argument < 0 or argument > 1:
            return np.nan

        duration = (
            period / np.pi
        ) * np.arcsin(argument)

        return duration * 24

    duration = transit_duration(
        best_rp, best_a, best_inc
    )

    print("\n--- BEST FIT PARAMETERS ---")
    print("Radius ratio:", best_rp)
    print("a/Rstar:", best_a)
    print("Inclination:", best_inc)
    print("Baseline offset (ppm):", best_offset * 1e6)
    print("RMS (ppm):", best_rms * 1e6)
    print("Estimated transit duration (hours):", duration)

    # Profile 1: radius ratio versus a/Rstar
    rp_values = np.linspace(0.012, 0.022, 35)
    a_values = np.linspace(5.5, 8.0, 35)

    grid_rp_a = np.zeros((len(a_values), len(rp_values)))

    print("\nCalculating radius ratio and a/Rstar sensitivity...")

    for i, a in enumerate(a_values):

        for j, rp in enumerate(rp_values):

            model = transit_model(rp, a, best_inc)

            offset = np.mean(fit_flux - model)

            residuals = fit_flux - (model + offset)

            grid_rp_a[i, j] = (
                np.sqrt(np.mean(residuals ** 2)) * 1e6
            )

    # Profile 2: radius ratio versus inclination
    inc_values = np.linspace(80.5, 84.0, 35)

    grid_rp_inc = np.zeros(
        (len(inc_values), len(rp_values))
    )

    print("Calculating radius ratio and inclination sensitivity...")

    for i, inc in enumerate(inc_values):

        for j, rp in enumerate(rp_values):

            model = transit_model(rp, best_a, inc)

            offset = np.mean(fit_flux - model)

            residuals = fit_flux - (model + offset)

            grid_rp_inc[i, j] = (
                np.sqrt(np.mean(residuals ** 2)) * 1e6
            )

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    first = axes[0].contourf(
        rp_values,
        a_values,
        grid_rp_a,
        levels=25
    )

    axes[0].scatter(
        [best_rp],
        [best_a],
        color="red",
        marker="x",
        s=100,
        label="Best fit"
    )

    axes[0].set_xlabel("Radius Ratio")
    axes[0].set_ylabel("a/Rstar")
    axes[0].set_title("Radius Ratio vs a/Rstar")
    axes[0].legend()
    fig.colorbar(first, ax=axes[0], label="RMS (ppm)")

    second = axes[1].contourf(
        rp_values,
        inc_values,
        grid_rp_inc,
        levels=25
    )

    axes[1].scatter(
        [best_rp],
        [best_inc],
        color="red",
        marker="x",
        s=100,
        label="Best fit"
    )

    axes[1].set_xlabel("Radius Ratio")
    axes[1].set_ylabel("Inclination (degrees)")
    axes[1].set_title("Radius Ratio vs Inclination")
    axes[1].legend()
    fig.colorbar(second, ax=axes[1], label="RMS (ppm)")

    plt.suptitle("COSMORA | Physical Parameter Sensitivity")

    plt.tight_layout()

    os.makedirs("reports/figures", exist_ok=True)

    plt.savefig(
        "reports/figures/parameter_sensitivity.png",
        dpi=300
    )

    plt.show()

    print("\nSensitivity analysis completed!")
    print("Figure saved: reports/figures/parameter_sensitivity.png")


if __name__ == "__main__":
    parameter_sensitivity()
