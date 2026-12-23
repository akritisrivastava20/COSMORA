
import numpy as np
import lightkurve as lk
import batman
import matplotlib.pyplot as plt
import os

from scipy.optimize import least_squares


PERIOD = 6.27018701
EPOCH = 1325.498960
NOISE_SCALE = 130.76e-6

# Duration constraint used in our previous physical model.
DURATION_REFERENCE = 2.52
DURATION_UNCERTAINTY = 0.25


def load_events():

    lc = lk.read("data/processed/pi_mensae_clean.fits")

    time = lc.time.value
    flux = lc.flux.value

    valid = np.isfinite(time) & np.isfinite(flux)

    time = time[valid]
    flux = flux[valid]

    order = np.argsort(time)

    time = time[order]
    flux = flux[order]

    numbers = np.round(
        (time - EPOCH) / PERIOD
    ).astype(int)

    events = []

    for number in np.unique(numbers):

        centre = EPOCH + number * PERIOD

        mask = np.abs(time - centre) < 0.20

        if np.sum(mask) >= 20:

            events.append({
                "number": number,
                "centre": centre,
                "time": time[mask],
                "flux": flux[mask]
            })

    return events


def duration_hours(rp, a, inc):

    angle = np.radians(inc)

    impact = a * np.cos(angle)

    inside = (1 + rp) ** 2 - impact ** 2

    if inside <= 0:
        return np.nan

    argument = (
        np.sqrt(inside) /
        (a * np.sin(angle))
    )

    if argument < 0 or argument > 1:
        return np.nan

    return (
        PERIOD / np.pi *
        np.arcsin(argument) * 24
    )


def main():

    print("Loading transit observations...")

    events = load_events()

    count = len(events)

    print("Events:", count)

    if count < 3:
        raise ValueError("Insufficient transit events.")

    params = batman.TransitParams()

    params.t0 = EPOCH
    params.per = PERIOD
    params.rp = 0.0170292
    params.a = 7.66886
    params.inc = 83.3083
    params.ecc = 0.0
    params.w = 90.0

    params.limb_dark = "quadratic"
    params.u = [0.3, 0.2]

    # Grid of orbital geometry parameters.
    a_values = np.linspace(5.5, 18.0, 31)

    inc_values = np.linspace(80.0, 89.9, 31)

    chi_grid = np.full(
        (len(inc_values), len(a_values)),
        np.nan
    )

    radius_grid = np.full_like(chi_grid, np.nan)

    print("Calculating parameter landscape...")

    for i, inc in enumerate(inc_values):

        for j, a in enumerate(a_values):

            duration = duration_hours(
                0.017,
                a,
                inc
            )

            if not np.isfinite(duration):
                continue

            def residual_function(p):

                rp = p[0]

                offsets = p[1:1 + count]
                slopes = p[1 + count:]

                params.rp = rp
                params.a = a
                params.inc = inc

                residuals = []

                for k, event in enumerate(events):

                    model = batman.TransitModel(
                        params,
                        event["time"]
                    )

                    theoretical = model.light_curve(params)

                    local_time = (
                        event["time"] - event["centre"]
                    )

                    corrected = (
                        theoretical
                        + offsets[k]
                        + slopes[k] * local_time
                    )

                    residuals.extend(
                        (
                            event["flux"] - corrected
                        ) / NOISE_SCALE
                    )

                # Keep the same duration constraint
                # used in the previous physical fit.
                residuals.append(
                    (
                        duration_hours(rp, a, inc)
                        - DURATION_REFERENCE
                    ) / DURATION_UNCERTAINTY
                )

                return np.array(residuals)

            initial = (
                [0.017]
                + [0.0] * count
                + [0.0] * count
            )

            lower = (
                [0.001]
                + [-0.001] * count
                + [-0.01] * count
            )

            upper = (
                [0.05]
                + [0.001] * count
                + [0.01] * count
            )

            try:

                result = least_squares(
                    residual_function,
                    initial,
                    bounds=(lower, upper),
                    max_nfev=300,
                    method="trf"
                )

                chi_square = np.sum(
                    residual_function(result.x) ** 2
                )

                chi_grid[i, j] = chi_square
                radius_grid[i, j] = result.x[0]

            except Exception:

                continue

        if (i + 1) % 5 == 0:
            print(
                "Completed inclination rows:",
                i + 1,
                "/",
                len(inc_values)
            )

    # Find minimum chi-square.
    if not np.any(np.isfinite(chi_grid)):
        raise RuntimeError("No valid parameter solutions found.")

    best_index = np.unravel_index(
        np.nanargmin(chi_grid),
        chi_grid.shape
    )

    best_inc = inc_values[best_index[0]]
    best_a = a_values[best_index[1]]

    best_rp = radius_grid[best_index]

    minimum = chi_grid[best_index]

    delta_chi = chi_grid - minimum

    print("\n--- COSMORA PARAMETER UNCERTAINTY REPORT ---")

    print("Best radius ratio:", best_rp)
    print("Best a/Rstar:", best_a)
    print("Best inclination:", best_inc)

    print(
        "Predicted duration:",
        duration_hours(best_rp, best_a, best_inc),
        "hours"
    )

    print("Minimum objective:", minimum)

    # Approximate two-parameter confidence contours.
    fig, axes = plt.subplots(
        1, 2,
        figsize=(14, 6)
    )

    A, INC = np.meshgrid(
        a_values,
        inc_values
    )

    contour = axes[0].contourf(
        A,
        INC,
        delta_chi,
        levels=30
    )

    axes[0].contour(
        A,
        INC,
        delta_chi,
        levels=[2.30, 6.17, 11.8],
        colors=["white", "yellow", "red"]
    )

    axes[0].plot(
        best_a,
        best_inc,
        "kx",
        markersize=12,
        markeredgewidth=3
    )

    axes[0].set_xlabel("a/Rstar")
    axes[0].set_ylabel("Inclination (degrees)")
    axes[0].set_title("Orbital Geometry Confidence Landscape")

    fig.colorbar(
        contour,
        ax=axes[0],
        label="Delta objective"
    )

    # Radius ratio across the same parameter grid.
    radius_plot = axes[1].contourf(
        A,
        INC,
        radius_grid,
        levels=25
    )

    axes[1].plot(
        best_a,
        best_inc,
        "kx",
        markersize=12,
        markeredgewidth=3
    )

    axes[1].set_xlabel("a/Rstar")
    axes[1].set_ylabel("Inclination (degrees)")
    axes[1].set_title("Radius Ratio Across Parameter Space")

    fig.colorbar(
        radius_plot,
        ax=axes[1],
        label="Radius ratio"
    )

    plt.suptitle(
        "COSMORA | Parameter Uncertainty Analysis"
    )

    plt.tight_layout()

    os.makedirs("reports/figures", exist_ok=True)

    plt.savefig(
        "reports/figures/parameter_uncertainty.png",
        dpi=300
    )

    plt.show()

    print("\nAnalysis completed!")
    print(
        "Figure saved:",
        "reports/figures/parameter_uncertainty.png"
    )

    print(
        "\nNote: Contours are approximate and conditional "
        "on the adopted noise scale, limb-darkening "
        "coefficients and duration constraint."
    )


if __name__ == "__main__":
    main()
