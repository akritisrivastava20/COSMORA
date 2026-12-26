
import lightkurve as lk
import batman
import numpy as np

# --------------------------------------------------
# 1. LOAD RAW PI MENSAE DATA
# --------------------------------------------------

lc = lk.read(
    "data/raw/pi_mensae_tess.fits"
).remove_nans()

time = lc.time.value

# --------------------------------------------------
# 2. ORIGINAL COSMORA CANDIDATE MODEL
# --------------------------------------------------

candidate_period = 6.27018701
candidate_t0 = 1325.49696
candidate_rp = 0.0170292
candidate_a = 7.6688647
candidate_inc = 83.3082575

candidate_params = batman.TransitParams()

candidate_params.t0 = candidate_t0
candidate_params.per = candidate_period
candidate_params.rp = candidate_rp
candidate_params.a = candidate_a
candidate_params.inc = candidate_inc
candidate_params.ecc = 0.0
candidate_params.w = 90.0
candidate_params.limb_dark = "quadratic"
candidate_params.u = [0.3, 0.2]

candidate_model = batman.TransitModel(
    candidate_params,
    time,
    supersample_factor=7,
    exp_time=2.0 / 1440
)

original_transit = candidate_model.light_curve(
    candidate_params
)

# Remove the fitted original transit
corrected_lc = lc.copy()

corrected_lc.flux = (
    lc.flux / original_transit
)

print("\nORIGINAL CANDIDATE REMOVED")
print("Candidate period:", candidate_period)
print("Candidate epoch:", candidate_t0)

# --------------------------------------------------
# 3. SYNTHETIC INJECTION PARAMETERS
# --------------------------------------------------

period = candidate_period
radius_ratio = candidate_rp
semi_major_axis = candidate_a

durations_hours = [2.5, 3.05, 3.5]
windows = [201, 401, 801]

# Different orbital phases relative to the real candidate
epochs = [
    candidate_t0 + 0.7,
    candidate_t0 + 1.7,
    candidate_t0 + 2.7,
    candidate_t0 + 3.7
]


# --------------------------------------------------
# 4. TRANSIT GEOMETRY
# --------------------------------------------------

def calculate_duration(b):

    inclination = np.arccos(
        b / semi_major_axis
    )

    numerator = np.sqrt(
        (1 + radius_ratio) ** 2 - b ** 2
    )

    denominator = (
        semi_major_axis * np.sin(inclination)
    )

    angle = np.arcsin(
        numerator / denominator
    )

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


# --------------------------------------------------
# 5. INJECTION AND RECOVERY
# --------------------------------------------------

results = []

print("\nCOSMORA CLEAN CANDIDATE INJECTION TEST")
print("=" * 105)

for duration in durations_hours:

    impact_parameter = find_impact_parameter(
        duration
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

        injected_lc = corrected_lc.copy()

        injected_lc.flux = (
            corrected_lc.flux * transit_model
        )

        inside = signal > 0

        for window in windows:

            original_flat = corrected_lc.flatten(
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


# --------------------------------------------------
# 6. DETAILED RESULTS
# --------------------------------------------------

print("\nDETAILED RESULTS")
print("=" * 105)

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


# --------------------------------------------------
# 7. AVERAGE RESULTS
# --------------------------------------------------

print("\nAVERAGE RESULTS")
print("=" * 105)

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


print("\nCLEAN CANDIDATE INJECTION TEST COMPLETED!")
print("=" * 105)
