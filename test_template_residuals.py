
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


all_results = []

print("\nCOSMORA TEMPLATE RESIDUAL ANALYSIS")
print("=" * 95)

for duration_hours in durations_hours:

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

        model = batman.TransitModel(
            params,
            time,
            supersample_factor=7,
            exp_time=2.0 / 1440
        )

        transit_model = model.light_curve(params)

        signal = 1.0 - transit_model

        injected_lc = lc.copy()

        injected_lc.flux = (
            lc.flux * transit_model
        )

        # Restrict analysis to transit regions
        inside = signal > 0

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

            difference = (
                original_flat.flux.value
                - injected_flat.flux.value
            )

            valid = (
                inside
                & np.isfinite(difference)
                & np.isfinite(signal)
            )

            template = signal[valid]
            recovered = difference[valid]

            if len(template) < 5:
                continue

            # Fit template amplitude with intercept
            design_matrix = np.column_stack(
                [
                    template,
                    np.ones(len(template))
                ]
            )

            coefficients, _, _, _ = np.linalg.lstsq(
                design_matrix,
                recovered,
                rcond=None
            )

            amplitude = coefficients[0]
            intercept = coefficients[1]

            fitted = (
                amplitude * template
                + intercept
            )

            residuals = recovered - fitted

            # Residual RMS
            residual_rms = (
                np.sqrt(np.mean(residuals ** 2))
                * 1e6
            )

            # Relative residual RMS
            signal_rms = (
                np.sqrt(np.mean(template ** 2))
                * 1e6
            )

            relative_residual = (
                residual_rms / signal_rms
            ) * 100

            correlation = np.corrcoef(
                template,
                recovered
            )[0, 1]

            all_results.append({
                "duration": duration_hours,
                "epoch": epoch,
                "window": window,
                "amplitude": amplitude * 100,
                "residual_rms": residual_rms,
                "relative_residual": relative_residual,
                "correlation": correlation
            })


print("\nDETAILED RESULTS")
print("=" * 95)

print(
    "Duration | Window | Recovery (%) | Residual RMS (ppm) | Relative RMS (%)"
)

for result in all_results:

    print(
        f"{result['duration']:8.1f} | "
        f"{result['window']:6d} | "
        f"{result['amplitude']:12.2f} | "
        f"{result['residual_rms']:18.3f} | "
        f"{result['relative_residual']:16.2f}"
    )


print("\n")
print("=" * 95)
print("AVERAGE RESIDUAL SUMMARY")
print("=" * 95)

print(
    "Duration | Window | Mean Recovery | Mean Residual RMS | Mean Relative RMS"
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

        print(
            f"{duration:8.1f} | "
            f"{window:6d} | "
            f"{np.mean([r['amplitude'] for r in selected]):13.2f} | "
            f"{np.mean([r['residual_rms'] for r in selected]):17.3f} | "
            f"{np.mean([r['relative_residual'] for r in selected]):17.2f}"
        )


print("\nTEMPLATE RESIDUAL ANALYSIS COMPLETED!")
print("=" * 95)
