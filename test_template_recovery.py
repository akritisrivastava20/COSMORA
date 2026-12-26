
import lightkurve as lk
import batman
import numpy as np

# Load original TESS observations
lc = lk.read(
    "data/raw/pi_mensae_tess.fits"
).remove_nans()

time = lc.time.value

# Experiment parameters
period = 4.137
radius_ratio = np.sqrt(200e-6)
semi_major_axis = 8.0

durations_hours = [1.5, 2.5, 4.0]
windows = [201, 401, 801]

epochs = [
    time.min() + 2.0,
    time.min() + 5.0,
    time.min() + 8.0,
    time.min() + 11.0
]


def calculate_duration(b):

    inclination = np.arccos(b / semi_major_axis)

    numerator = np.sqrt(
        (1 + radius_ratio) ** 2 - b ** 2
    )

    denominator = (
        semi_major_axis * np.sin(inclination)
    )

    angle = np.arcsin(numerator / denominator)

    return period * angle / np.pi * 24


def find_impact_parameter(target_hours):

    low = 0.0
    high = 1.0 + radius_ratio

    for _ in range(100):

        middle = (low + high) / 2

        if calculate_duration(middle) > target_hours:
            low = middle
        else:
            high = middle

    return (low + high) / 2


print("\nCOSMORA TRANSIT TEMPLATE RECOVERY")
print("=" * 90)

all_results = []

for duration_hours in durations_hours:

    # Calculate transit geometry
    impact_parameter = find_impact_parameter(
        duration_hours
    )

    inclination = np.degrees(
        np.arccos(
            impact_parameter / semi_major_axis
        )
    )

    for epoch in epochs:

        params = batman.TransitParams()

        params.t0 = epoch
        params.per = period
        params.rp = radius_ratio
        params.a = semi_major_axis
        params.inc = inclination
        params.ecc = 0.0
        params.w = 90.0

        params.limb_dark = "quadratic"
        params.u = [0.3, 0.2]

        # Generate injected transit model
        model = batman.TransitModel(
            params,
            time,
            supersample_factor=7,
            exp_time=2.0 / 1440
        )

        transit_model = model.light_curve(params)

        signal = 1.0 - transit_model

        # Inject into original light curve
        injected_lc = lc.copy()

        injected_lc.flux = (
            lc.flux * transit_model
        )

        print(
            "\nDuration:",
            duration_hours,
            "hours | Epoch:",
            round(epoch, 3)
        )

        for window in windows:

            original_flat = lc.flatten(
                window_length=window,
                polyorder=2,
                sigma=10
            ).normalize()

            injected_flat = injected_lc.flatten(
                window_length=window,
                polyorder=2,
                sigma=10
            ).normalize()

            # Differential recovered signal
            difference = (
                original_flat.flux.value
                - injected_flat.flux.value
            )

            # Fit amplitude of the original transit template
            valid = (
                np.isfinite(difference)
                & np.isfinite(signal)
                & (signal > 0)
            )

            template = signal[valid]
            recovered = difference[valid]

            if len(template) < 5:
                continue

            # Least-squares template amplitude
            template_centered = (
                template - np.mean(template)
            )

            recovered_centered = (
                recovered - np.mean(recovered)
            )

            denominator = np.sum(
                template_centered ** 2
            )

            if denominator == 0:
                continue

            amplitude = np.sum(
                template_centered * recovered_centered
            ) / denominator

            recovery = amplitude * 100

            # Correlation between recovered signal and template
            correlation = np.corrcoef(
                template,
                recovered
            )[0, 1]

            all_results.append({
                "duration": duration_hours,
                "epoch": epoch,
                "window": window,
                "recovery": recovery,
                "correlation": correlation
            })

            print(
                "Window:",
                window,
                "| Template recovery:",
                round(recovery, 2),
                "%",
                "| Correlation:",
                round(correlation, 4)
            )


# Summary across all epochs
print("\n")
print("=" * 90)
print("TEMPLATE RECOVERY SUMMARY")
print("=" * 90)

print(
    "Duration | Window | Mean recovery (%) | Mean correlation"
)

for duration in durations_hours:

    for window in windows:

        selected = [
            result
            for result in all_results
            if result["duration"] == duration
            and result["window"] == window
        ]

        if not selected:
            continue

        recoveries = [
            result["recovery"]
            for result in selected
        ]

        correlations = [
            result["correlation"]
            for result in selected
        ]

        print(
            f"{duration:8.1f} | "
            f"{window:6d} | "
            f"{np.mean(recoveries):17.2f} | "
            f"{np.nanmean(correlations):16.4f}"
        )

print("\nTEMPLATE RECOVERY COMPLETED!")
print("=" * 90)
