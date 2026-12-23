
import numpy as np
import lightkurve as lk
import batman
import matplotlib.pyplot as plt
import os

from scipy.optimize import least_squares


def advanced_diagnostics():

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

    transit_numbers = np.round(
        (time - epoch) / period
    ).astype(int)

    events = []

    for number in np.unique(transit_numbers):

        centre = epoch + number * period

        mask = np.abs(time - centre) < 0.20

        if np.sum(mask) >= 20:

            events.append({
                "number": number,
                "centre": centre,
                "time": time[mask],
                "flux": flux[mask]
            })

    event_count = len(events)

    if event_count < 2:
        raise ValueError("Not enough transit events found.")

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

    initial = (
        [0.013704, 15.0, 88.0]
        + [0.0] * event_count
        + [0.0] * event_count
    )

    lower = (
        [0.001, 5.0, 80.0]
        + [-0.001] * event_count
        + [-0.01] * event_count
    )

    upper = (
        [0.05, 40.0, 90.0]
        + [0.001] * event_count
        + [0.01] * event_count
    )

    noise_scale = 130.76e-6

    def duration_from_parameters(p):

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
            period / np.pi *
            np.arcsin(argument) * 24
        )

    def calculate_models(p):

        params.rp = p[0]
        params.a = p[1]
        params.inc = p[2]

        offsets = p[3:3 + event_count]
        slopes = p[3 + event_count:]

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

        for event, model in zip(events, models):

            residuals.extend(
                (event["flux"] - model) / noise_scale
            )

        duration = duration_from_parameters(p)

        if not np.isfinite(duration):
            return np.ones(len(residuals) + 1) * 1e6

        residuals.append(
            (duration - 2.52) / 0.25
        )

        return np.array(residuals)

    print("Fitting five transit events...")

    result = least_squares(
        residual_function,
        initial,
        bounds=(lower, upper),
        loss="soft_l1",
        f_scale=1.0,
        max_nfev=1500
    )

    models = calculate_models(result.x)

    all_residuals = []

    event_residuals = []

    for event, model in zip(events, models):

        residual = event["flux"] - model

        event_residuals.append(residual)

        all_residuals.extend(residual)

    all_residuals = np.array(all_residuals)

    rms = np.sqrt(np.mean(all_residuals ** 2))

    print("\n--- ADVANCED RESIDUAL DIAGNOSTICS ---")

    print("Optimization successful:", result.success)

    print("Events analysed:", event_count)

    print("Total observations:", len(all_residuals))

    print("Overall RMS:", rms * 1e6, "ppm")

    print(
        "Mean residual:",
        np.mean(all_residuals) * 1e6,
        "ppm"
    )

    print("\nIndividual event RMS:")

    for event, residual in zip(events, event_residuals):

        event_rms = np.sqrt(np.mean(residual ** 2))

        print(
            "Transit", event["number"],
            ":", round(event_rms * 1e6, 2),
            "ppm"
        )

    # Create diagnostic plots
    fig, axes = plt.subplots(
        2, 2,
        figsize=(14, 10)
    )

    # 1. Residuals versus orbital phase
    for event, residual in zip(events, event_residuals):

        phase_hours = (
            event["time"] - event["centre"]
        ) * 24

        axes[0, 0].scatter(
            phase_hours,
            residual * 1e6,
            s=8,
            alpha=0.35,
            label=f"Transit {event['number']}"
        )

    axes[0, 0].axhline(0, color="black", linestyle="--")
    axes[0, 0].set_title("Residuals vs Transit Phase")
    axes[0, 0].set_xlabel("Time from transit centre (hours)")
    axes[0, 0].set_ylabel("Residuals (ppm)")
    axes[0, 0].legend(fontsize=8)
    axes[0, 0].grid(alpha=0.3)

    # 2. Residual histogram
    axes[0, 1].hist(
        all_residuals * 1e6,
        bins=35,
        edgecolor="black"
    )

    axes[0, 1].axvline(
        0,
        color="red",
        linestyle="--"
    )

    axes[0, 1].set_title("Residual Distribution")
    axes[0, 1].set_xlabel("Residuals (ppm)")
    axes[0, 1].set_ylabel("Frequency")
    axes[0, 1].grid(alpha=0.3)

    # 3. Residual autocorrelation per event
    for event, residual in zip(events, event_residuals):

        values = residual - np.mean(residual)

        if len(values) < 3:
            continue

        max_lag = min(40, len(values) - 1)

        denominator = np.sum(values ** 2)

        if denominator == 0:
            continue

        acf = []

        for lag in range(max_lag + 1):

            correlation = np.sum(
                values[:len(values) - lag or None]
                * values[lag:]
            ) / denominator

            acf.append(correlation)

        axes[1, 0].plot(
            range(max_lag + 1),
            acf,
            marker=".",
            markersize=3,
            alpha=0.7,
            label=f"Transit {event['number']}"
        )

    axes[1, 0].axhline(0, color="black", linestyle="--")
    axes[1, 0].set_title("Residual Autocorrelation")
    axes[1, 0].set_xlabel("Lag (observations)")
    axes[1, 0].set_ylabel("Autocorrelation")
    axes[1, 0].legend(fontsize=8)
    axes[1, 0].grid(alpha=0.3)

    # 4. Residuals versus observation index
    axes[1, 1].scatter(
        range(len(all_residuals)),
        all_residuals * 1e6,
        s=5,
        alpha=0.35
    )

    axes[1, 1].axhline(0, color="black", linestyle="--")
    axes[1, 1].set_title("Residuals vs Observation Index")
    axes[1, 1].set_xlabel("Observation Index")
    axes[1, 1].set_ylabel("Residuals (ppm)")
    axes[1, 1].grid(alpha=0.3)

    plt.suptitle(
        "COSMORA | Advanced Residual Diagnostics",
        fontsize=15
    )

    plt.tight_layout()

    os.makedirs("reports/figures", exist_ok=True)

    plt.savefig(
        "reports/figures/advanced_residual_diagnostics.png",
        dpi=300
    )

    plt.show()

    print("\nDiagnostic figure saved successfully!")


if __name__ == "__main__":
    advanced_diagnostics()
