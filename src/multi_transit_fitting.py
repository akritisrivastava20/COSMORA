
import numpy as np
import lightkurve as lk
import batman
import matplotlib.pyplot as plt
import os

from scipy.optimize import least_squares


def calculate_duration(period, rp, a, inc):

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


def multi_transit_fitting():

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

    # Identify individual transit events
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

    print("Transit events selected:", len(events))

    if len(events) < 2:
        raise ValueError("Not enough transit events found.")

    # BATMAN parameters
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

    # Fit parameters:
    # rp, a, inclination,
    # one baseline offset per event,
    # one baseline slope per event

    event_count = len(events)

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

    # Scale observational residuals
    noise_scale = 130.76e-6

    # BLS duration as a soft prior
    target_duration = 2.52
    duration_uncertainty = 0.25

    def calculate_models(p):

        rp, a, inc = p[:3]

        offsets = p[3:3 + event_count]
        slopes = p[3 + event_count:]

        params.rp = rp
        params.a = a
        params.inc = inc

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

        duration = calculate_duration(
            period,
            p[0],
            p[1],
            p[2]
        )

        if not np.isfinite(duration):
            return np.ones(len(residuals) + 1) * 1e6

        duration_prior = (
            (duration - target_duration)
            / duration_uncertainty
        )

        residuals.append(duration_prior)

        return np.array(residuals)

    print("Optimizing all transit events...")

    result = least_squares(
        residual_function,
        initial,
        bounds=(lower, upper),
        loss="soft_l1",
        f_scale=1.0,
        max_nfev=1500
    )

    best_parameters = result.x

    best_rp = best_parameters[0]
    best_a = best_parameters[1]
    best_inc = best_parameters[2]

    duration = calculate_duration(
        period,
        best_rp,
        best_a,
        best_inc
    )

    models = calculate_models(best_parameters)

    all_observed = []
    all_model = []

    for event, model in zip(events, models):

        all_observed.extend(event["flux"])
        all_model.extend(model)

    all_observed = np.array(all_observed)
    all_model = np.array(all_model)

    residuals = all_observed - all_model

    rms = np.sqrt(np.mean(residuals ** 2))

    print("\n--- COSMORA MULTI-TRANSIT FIT REPORT ---")

    print("Events fitted:", event_count)
    print("Radius ratio:", best_rp)
    print("a/Rstar:", best_a)
    print("Inclination:", best_inc)

    print("Predicted transit duration:", duration, "hours")
    print("BLS duration reference:", target_duration, "hours")

    print("RMS residual:", rms * 1e6, "ppm")
    print("Mean residual:", np.mean(residuals) * 1e6, "ppm")

    print("Optimization successful:", result.success)

    for i, event in enumerate(events):

        print(
            "Transit", event["number"],
            "| Baseline offset:",
            best_parameters[3 + i] * 1e6,
            "ppm"
        )

    # Plot all events on a common phase scale
    plt.figure(figsize=(12, 6))

    for event, model in zip(events, models):

        phase_hours = (
            event["time"] - event["centre"]
        ) * 24

        plt.scatter(
            phase_hours,
            event["flux"],
            s=5,
            alpha=0.18
        )

        order = np.argsort(phase_hours)

        plt.plot(
            phase_hours[order],
            model[order],
            linewidth=1.5
        )

    plt.xlabel("Time from Individual Transit Centre (hours)")
    plt.ylabel("Normalized Flux")
    plt.title("COSMORA | Multi-Transit Physical Model")
    plt.grid(alpha=0.3)

    plt.tight_layout()

    os.makedirs("reports/figures", exist_ok=True)

    plt.savefig(
        "reports/figures/multi_transit_model.png",
        dpi=300
    )

    plt.show()

    # Residual plot
    plt.figure(figsize=(12, 5))

    plt.scatter(
        range(len(residuals)),
        residuals * 1e6,
        s=5,
        alpha=0.3
    )

    plt.axhline(0, color="black", linestyle="--")

    plt.xlabel("Observation Index")
    plt.ylabel("Residual (ppm)")
    plt.title("COSMORA | Multi-Transit Residuals")
    plt.grid(alpha=0.3)

    plt.tight_layout()

    plt.savefig(
        "reports/figures/multi_transit_residuals.png",
        dpi=300
    )

    plt.show()


if __name__ == "__main__":
    multi_transit_fitting()
