
import batman
import numpy as np

# Experiment parameters
period = 4.137
radius_ratio = np.sqrt(200e-6)
semi_major_axis = 8.0

durations_hours = [1.5, 2.5, 4.0]


def calculate_duration(b):

    inclination = np.arccos(b / semi_major_axis)

    numerator = np.sqrt(
        (1 + radius_ratio) ** 2 - b ** 2
    )

    denominator = (
        semi_major_axis * np.sin(inclination)
    )

    angle = np.arcsin(numerator / denominator)

    duration_days = period * angle / np.pi

    return duration_days * 24


def find_impact_parameter(target_hours):

    low = 0.0
    high = 1.0 + radius_ratio

    for _ in range(100):

        middle = (low + high) / 2

        duration = calculate_duration(middle)

        if duration > target_hours:
            low = middle
        else:
            high = middle

    return (low + high) / 2


print("\nCOSMORA CORRECTED TRANSIT VERIFICATION")
print("=" * 80)

print(
    "Target (hours) | Geometric (hours) | BATMAN (hours) | Difference"
)

print("-" * 80)

for target in durations_hours:

    # Solve for the required impact parameter
    impact_parameter = find_impact_parameter(target)

    inclination = np.degrees(
        np.arccos(
            impact_parameter / semi_major_axis
        )
    )

    # Configure BATMAN
    params = batman.TransitParams()

    params.t0 = 0.0
    params.per = period
    params.rp = radius_ratio
    params.a = semi_major_axis
    params.inc = inclination
    params.ecc = 0.0
    params.w = 90.0

    params.limb_dark = "quadratic"
    params.u = [0.3, 0.2]

    # High-resolution time array
    time = np.linspace(
        -0.2,
        0.2,
        100001
    )

    model = batman.TransitModel(
        params,
        time,
        supersample_factor=1
    )

    flux = model.light_curve(params)

    # Detect transit contacts
    transit_mask = flux < (1 - 1e-10)

    if np.any(transit_mask):

        first_contact = time[
            np.where(transit_mask)[0][0]
        ]

        fourth_contact = time[
            np.where(transit_mask)[0][-1]
        ]

        batman_duration = (
            fourth_contact - first_contact
        ) * 24

        geometric_duration = calculate_duration(
            impact_parameter
        )

        difference = (
            batman_duration - target
        )

        print(
            f"{target:14.2f} | "
            f"{geometric_duration:17.3f} | "
            f"{batman_duration:14.3f} | "
            f"{difference:10.3f}"
        )

    print(
        "Impact parameter:",
        round(impact_parameter, 4),
        "| Inclination:",
        round(inclination, 4)
    )

print("\nVERIFICATION COMPLETED!")
print("=" * 80)
