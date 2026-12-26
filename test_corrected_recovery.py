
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

# Choose an epoch near the middle of observations
epoch = (time.min() + time.max()) / 2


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


print("\nCOSMORA CORRECTED RECOVERY EXPERIMENT")
print("=" * 85)

print("Orbital period:", period, "days")
print("Planet radius ratio:", radius_ratio)
print("Detrending windows:", windows)

for target_duration in durations_hours:

    # Calculate correct transit geometry
    impact_parameter = find_impact_parameter(
        target_duration
    )

    inclination = np.degrees(
        np.arccos(
            impact_parameter / semi_major_axis
        )
    )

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

    # Generate realistic transit model
    model = batman.TransitModel(
        params,
        time,
        supersample_factor=7,
        exp_time=2.0 / 1440
    )

    transit_model = model.light_curve(params)

    inside = transit_model < 0.999999
    outside = transit_model > 0.999999

    # Inject transit
    injected_lc = lc.copy()

    injected_lc.flux = (
        lc.flux * transit_model
    )

    injected_depth = (
        1 - np.min(transit_model)
    ) * 1e6

    print("\n")
    print("-" * 85)
    print("TARGET DURATION:", target_duration, "hours")
    print(
        "Geometric duration:",
        round(calculate_duration(impact_parameter), 4),
        "hours"
    )
    print("Impact parameter:", round(impact_parameter, 4))
    print("Inclination:", round(inclination, 4))
    print("Injected model depth:", round(injected_depth, 2), "ppm")
    print("Transit observations:", np.sum(inside))

    print("\nWindow | Recovered (ppm) | Recovery (%)")
    print("-" * 50)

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

        # Differential injection recovery
        difference = (
            original_flat.flux.value
            - injected_flat.flux.value
        )

        recovered_depth = (
            np.nanmedian(difference[inside])
            - np.nanmedian(difference[outside])
        ) * 1e6

        recovery = (
            recovered_depth / injected_depth
        ) * 100

        print(
            window,
            "|",
            round(recovered_depth, 2),
            "|",
            round(recovery, 2)
        )

print("\nCORRECTED RECOVERY EXPERIMENT COMPLETED!")
print("=" * 85)
