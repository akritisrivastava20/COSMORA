
import numpy as np
import lightkurve as lk
import batman
import matplotlib.pyplot as plt
import os

from scipy.optimize import least_squares


PERIOD = 6.27018701
EPOCH = 1325.498960
NOISE_SCALE = 130.76e-6
DURATION_REFERENCE = 2.52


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

    transit_numbers = np.round(
        (time - EPOCH) / PERIOD
    ).astype(int)

    events = []

    for number in np.unique(transit_numbers):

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


def fit_events(events, masks=None):

    count = len(events)

    params = batman.TransitParams()

    params.t0 = EPOCH
    params.per = PERIOD
    params.rp = 0.013704
    params.a = 15.0
    params.inc = 88.0
    params.ecc = 0.0
    params.w = 90.0

    params.limb_dark = "quadratic"
    params.u = [0.3, 0.2]

    initial = (
        [0.013704, 15.0, 88.0]
        + [0.0] * count
        + [0.0] * count
    )

    lower = (
        [0.001, 5.0, 80.0]
        + [-0.001] * count
        + [-0.01] * count
    )

    upper = (
        [0.05, 40.0, 90.0]
        + [0.001] * count
        + [0.01] * count
    )

    def duration_hours(p):

        rp, a, inc = p[:3]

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

    def calculate_models(p):

        params.rp = p[0]
        params.a = p[1]
        params.inc = p[2]

        offsets = p[3:3 + count]
        slopes = p[3 + count:]

        models = []

        for i, event in enumerate(events):

            model = batman.TransitModel(
                params,
                event["time"]
            )

            theoretical = model.light_curve(params)

            local_time = event["time"] - event["centre"]

            corrected = (
                theoretical
                + offsets[i]
                + slopes[i] * local_time
            )

            models.append(corrected)

        return models

    def residual_function(p):

        models = calculate_models(p)

        residuals = []

        for i, (event, model) in enumerate(zip(events, models)):

            residual = event["flux"] - model

            if masks is not None:
                residual = residual[masks[i]]

            residuals.extend(residual / NOISE_SCALE)

        duration = duration_hours(p)

        if not np.isfinite(duration):
            return np.ones(len(residuals) + 1) * 1e6

        residuals.append(
            (duration - DURATION_REFERENCE) / 0.25
        )

        return np.array(residuals)

    result = least_squares(
        residual_function,
        initial,
        bounds=(lower, upper),
        loss="soft_l1",
        f_scale=1.0,
        max_nfev=1500
    )

    models = calculate_models(result.x)

    return result, models, duration_hours(result.x)


def get_rms(events, models, masks=None):

    residuals = []

    for i, (event, model) in enumerate(zip(events, models)):

        current = event["flux"] - model

        if masks is not None:
            current = current[masks[i]]

        residuals.extend(current)

    residuals = np.array(residuals)

    return np.sqrt(np.mean(residuals ** 2)), residuals


def main():

    print("Loading five transit events...")

    events = load_events()

    if len(events) < 3:
        raise ValueError("Not enough transit events found.")

    print("Events found:", len(events))

    # ------------------------------------------------
    # 1. Full-data fit
    # ------------------------------------------------

    print("\nRunning full-data fit...")

    full_result, full_models, full_duration = fit_events(events)

    full_rms, full_residuals = get_rms(
        events,
        full_models
    )

    print("\n--- FULL DATA FIT ---")

    print("Optimization successful:", full_result.success)

    print("Radius ratio:", full_result.x[0])
    print("a/Rstar:", full_result.x[1])
    print("Inclination:", full_result.x[2])

    print("Duration (hours):", full_duration)
    print("RMS (ppm):", full_rms * 1e6)

    # ------------------------------------------------
    # 2. Conservative outlier sensitivity test
    # ------------------------------------------------

    print("\nIdentifying extreme residuals...")

    masks = []

    total_removed = 0

    for event, model in zip(events, full_models):

        residual = event["flux"] - model

        median = np.median(residual)

        mad = np.median(
            np.abs(residual - median)
        )

        robust_sigma = 1.4826 * mad

        if robust_sigma == 0:
            keep = np.ones(len(residual), dtype=bool)

        else:
            keep = (
                np.abs(residual - median)
                <= 4.5 * robust_sigma
            )

        masks.append(keep)

        removed = np.sum(~keep)

        total_removed += removed

        print(
            "Transit", event["number"],
            "| Removed:", removed,
            "| Total:", len(residual)
        )

    print("\nTotal observations removed:", total_removed)

    clipped_result, clipped_models, clipped_duration = fit_events(
        events,
        masks
    )

    clipped_rms, clipped_residuals = get_rms(
        events,
        clipped_models,
        masks
    )

    print("\n--- CLIPPED DATA SENSITIVITY TEST ---")

    print("Optimization successful:", clipped_result.success)

    print("Radius ratio:", clipped_result.x[0])
    print("a/Rstar:", clipped_result.x[1])
    print("Inclination:", clipped_result.x[2])

    print("Duration (hours):", clipped_duration)
    print("RMS (ppm):", clipped_rms * 1e6)

    # ------------------------------------------------
    # 3. Leave-one-transit-out analysis
    # ------------------------------------------------

    print("\nRunning leave-one-transit-out analysis...")

    loo_results = []

    for excluded in range(len(events)):

        subset = [
            event for i, event in enumerate(events)
            if i != excluded
        ]

        result, models, duration = fit_events(subset)

        loo_results.append(result.x[:3])

        print(
            "Excluded transit:", events[excluded]["number"],
            "| Radius ratio:", round(result.x[0], 7),
            "| a/Rstar:", round(result.x[1], 4),
            "| Inclination:", round(result.x[2], 4),
            "| Success:", result.success
        )

    loo_results = np.array(loo_results)

    # ------------------------------------------------
    # 4. Summary
    # ------------------------------------------------

    print("\n--- COSMORA ROBUSTNESS SUMMARY ---")

    print("Full-data radius ratio:", full_result.x[0])
    print("Clipped radius ratio:", clipped_result.x[0])

    print(
        "Radius ratio difference (%):",
        abs(
            clipped_result.x[0] - full_result.x[0]
        ) / full_result.x[0] * 100
    )

    print(
        "Leave-one-out radius ratio range:",
        np.min(loo_results[:, 0]),
        "to",
        np.max(loo_results[:, 0])
    )

    print(
        "Leave-one-out a/Rstar range:",
        np.min(loo_results[:, 1]),
        "to",
        np.max(loo_results[:, 1])
    )

    print(
        "Leave-one-out inclination range:",
        np.min(loo_results[:, 2]),
        "to",
        np.max(loo_results[:, 2])
    )

    # ------------------------------------------------
    # 5. Plot parameter stability
    # ------------------------------------------------

    labels = [
        f"Without T{i}"
        for i in range(len(events))
    ]

    fig, axes = plt.subplots(
        1, 3,
        figsize=(15, 5)
    )

    parameter_names = [
        "Radius ratio",
        "a/Rstar",
        "Inclination (degrees)"
    ]

    full_values = full_result.x[:3]
    clipped_values = clipped_result.x[:3]

    for j, ax in enumerate(axes):

        ax.plot(
            labels,
            loo_results[:, j],
            "o-",
            label="Leave-one-out"
        )

        ax.axhline(
            full_values[j],
            color="black",
            linestyle="--",
            label="Full-data fit"
        )

        ax.axhline(
            clipped_values[j],
            color="red",
            linestyle=":",
            label="Clipped fit"
        )

        ax.set_title(parameter_names[j])
        ax.tick_params(axis="x", rotation=45)
        ax.grid(alpha=0.3)

        if j == 0:
            ax.legend(fontsize=8)

    plt.suptitle(
        "COSMORA | Parameter Robustness Analysis"
    )

    plt.tight_layout()

    os.makedirs("reports/figures", exist_ok=True)

    plt.savefig(
        "reports/figures/parameter_robustness.png",
        dpi=300
    )

    plt.show()

    print("\nRobustness analysis completed!")
    print("Figure saved: reports/figures/parameter_robustness.png")


if __name__ == "__main__":
    main()
