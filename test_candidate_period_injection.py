
import lightkurve as lk
import batman
import numpy as np

# Load raw Pi Mensae observations
lc = lk.read(
    "data/raw/pi_mensae_tess.fits"
).remove_nans()

time = lc.time.value

# Actual COSMORA candidate parameters
period = 6.27018701
radius_ratio = 0.0170292
semi_major_axis = 7.6688647

durations_hours = [2.5, 3.05, 3.5]
windows = [201, 401, 801]

# Shift injection epochs away from the observed candidate transits.
epoch_offsets = [1.3, 2.3, 3.3, 4.3]

epochs = [
    time.min() + offset
    for offset in epoch_offsets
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


results = []

print("\nCOSMORA CANDIDATE-PERIOD INJECTION TEST")
print("=" * 100)

for duration in durations_hours:

    impact_parameter = find_impact_parameter(duration)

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

            design_matrix = np.column_stack(
                [template, np.ones(len(template))]
            )

            coefficients, _, _, _ = np.linalg.lstsq(
                design_matrix,
                recovered,
                rcond=None
            )

            amplitude = coefficients[0]
            intercept = coefficients[1]

            fitted = (
                amplitude * template + intercept
            )

            residuals = recovered - fitted

            residual_rms = (
                np.sqrt(np.mean(residuals ** 2))
                * 1e6
            )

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

            results.append({
                "duration": duration,
                "epoch": epoch,
                "window": window,
                "recovery": amplitude * 100,
                "residual": residual_rms,
                "relative": relative_residual,
                "correlation": correlation
            })


print("\nDETAILED RESULTS")
print("=" * 100)

print(
    "Duration | Window | Recovery (%) | Residual RMS (ppm) "
    "| Relative RMS (%) | Correlation"
)

for r in results:

    print(
        f"{r['duration']:8.2f} | "
        f"{r['window']:6d} | "
        f"{r['recovery']:12.2f} | "
        f"{r['residual']:17.3f} | "
        f"{r['relative']:16.2f} | "
        f"{r['correlation']:11.4f}"
    )


print("\nAVERAGE RESULTS")
print("=" * 100)

print(
    "Duration | Window | Recovery (%) | Residual RMS (ppm) "
    "| Relative RMS (%) | Correlation"
)

for duration in durations_hours:

    for window in windows:

        selected = [
            r for r in results
            if r["duration"] == duration
            and r["window"] == window
        ]

        if not selected:
            continue

        print(
            f"{duration:8.2f} | "
            f"{window:6d} | "
            f"{np.mean([r['recovery'] for r in selected]):12.2f} | "
            f"{np.mean([r['residual'] for r in selected]):17.3f} | "
            f"{np.mean([r['relative'] for r in selected]):16.2f} | "
            f"{np.mean([r['correlation'] for r in selected]):11.4f}"
        )


print("\nCANDIDATE-PERIOD INJECTION TEST COMPLETED!")
print("=" * 100)
