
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

    argument = np.sqrt(inside) / (a * np.sin(angle))

    if argument < 0 or argument > 1:
        return np.nan

    return period / np.pi * np.arcsin(argument) * 24


def moving_block_sample(residuals, block_length, rng):

    n = len(residuals)
    sampled = []

    while len(sampled) < n:

        start = rng.integers(0, n)

        indices = (
            start + np.arange(block_length)
        ) % n

        sampled.extend(residuals[indices])

    return np.array(sampled[:n])


def parameter_bootstrap():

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

    print("Events selected:", event_count)

    if event_count < 2:
        raise ValueError("Not enough transit events.")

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

    def residual_function(p, observed_flux):

        models = calculate_models(p)

        residuals = []

        for observed, model in zip(observed_flux, models):

            residuals.extend(
                (observed - model) / noise_scale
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

    print("Fitting original observations...")

    original_fit = least_squares(
        lambda p: residual_function(
            p,
            [event["flux"] for event in events]
        ),
        initial,
        bounds=(lower, upper),
        loss="soft_l1",
        f_scale=1.0,
        max_nfev=1500
    )

    if not original_fit.success:
        raise RuntimeError("Original model optimization failed.")

    best_parameters = original_fit.x

    best_models = calculate_models(best_parameters)

    event_residuals = []

    for event, model in zip(events, best_models):

        residual = event["flux"] - model

        residual = residual - np.mean(residual)

        event_residuals.append(residual)

    print("\nOriginal best-fit parameters:")
    print("Radius ratio:", best_parameters[0])
    print("a/Rstar:", best_parameters[1])
    print("Inclination:", best_parameters[2])

    # Bootstrap settings
    bootstrap_iterations = 200
    block_length = 5

    rng = np.random.default_rng(42)

    bootstrap_results = []

    print("\nStarting moving-block bootstrap...")

    for iteration in range(bootstrap_iterations):

        synthetic_flux = []

        for model, residual in zip(
            best_models,
            event_residuals
        ):

            sampled_residuals = moving_block_sample(
                residual,
                block_length,
                rng
            )

            synthetic_flux.append(
                model + sampled_residuals
            )

        fit = least_squares(
            lambda p: residual_function(
                p,
                synthetic_flux
            ),
            best_parameters,
            bounds=(lower, upper),
            loss="soft_l1",
            f_scale=1.0,
            max_nfev=800
        )

        if fit.success and np.all(np.isfinite(fit.x)):

            rp, a, inc = fit.x[:3]

            duration = calculate_duration(
                period,
                rp,
                a,
                inc
            )

            if np.isfinite(duration):

                bootstrap_results.append(
                    [rp, a, inc, duration]
                )

        if (iteration + 1) % 20 == 0:

            print(
                "Completed:",
                iteration + 1,
                "/",
                bootstrap_iterations
            )

    results = np.array(bootstrap_results)

    if len(results) < 50:
        raise RuntimeError(
            "Too few successful bootstrap fits. "
            "Inspect the model and fitting constraints."
        )

    names = [
        "Radius ratio",
        "a/Rstar",
        "Inclination (degrees)",
        "Duration (hours)"
    ]

    best_values = [
        best_parameters[0],
        best_parameters[1],
        best_parameters[2],
        calculate_duration(
            period,
            best_parameters[0],
            best_parameters[1],
            best_parameters[2]
        )
    ]

    print("\n--- COSMORA BOOTSTRAP UNCERTAINTY REPORT ---")

    print("Successful bootstrap fits:", len(results))
    print("Requested iterations:", bootstrap_iterations)
    print("Block length:", block_length)

    for i, name in enumerate(names):

        values = results[:, i]

        lower_68, upper_68 = np.percentile(
            values, [16, 84]
        )

        lower_95, upper_95 = np.percentile(
            values, [2.5, 97.5]
        )

        print("\n", name)

        print("Best fit:", best_values[i])

        print(
            "68% interval:",
            lower_68,
            "to",
            upper_68
        )

        print(
            "95% interval:",
            lower_95,
            "to",
            upper_95
        )

        print(
            "Bootstrap standard deviation:",
            np.std(values, ddof=1)
        )

    # Plot parameter distributions
    fig, axes = plt.subplots(2, 2, figsize=(12, 9))

    for i, ax in enumerate(axes.flat):

        ax.hist(
            results[:, i],
            bins=25,
            edgecolor="black",
            alpha=0.8
        )

        ax.axvline(
            best_values[i],
            color="red",
            linestyle="--",
            label="Original best fit"
        )

        ax.set_title(names[i])
        ax.set_ylabel("Frequency")
        ax.legend()
        ax.grid(alpha=0.2)

    plt.suptitle(
        "COSMORA | Bootstrap Parameter Uncertainty"
    )

    plt.tight_layout()

    os.makedirs("reports/figures", exist_ok=True)

    plt.savefig(
        "reports/figures/parameter_bootstrap.png",
        dpi=300
    )

    plt.show()

    np.savetxt(
        "reports/parameter_bootstrap_results.csv",
        results,
        delimiter=",",
        header="radius_ratio,a_over_rstar,inclination,duration_hours",
        comments=""
    )

    print("\nBootstrap analysis completed!")
    print(
        "Figure saved: reports/figures/parameter_bootstrap.png"
    )
    print(
        "Data saved: reports/parameter_bootstrap_results.csv"
    )


if __name__ == "__main__":
    parameter_bootstrap()
