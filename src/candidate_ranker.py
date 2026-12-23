
def validate_candidate():
    # COSMORA estimated values
    detected_period = 6.27013
    estimated_radius = 1.645

    # Reference values for Pi Mensae c
    reference_period = 6.27
    reference_radius = 2.11

    period_error = (
        abs(detected_period - reference_period)
        / reference_period
    ) * 100

    radius_error = (
        abs(estimated_radius - reference_radius)
        / reference_radius
    ) * 100

    print("\n--- COSMORA VALIDATION REPORT ---")

    print(f"Detected period: {detected_period} days")
    print(f"Reference period: {reference_period} days")
    print(f"Period error: {period_error:.3f}%")

    print(f"\nEstimated radius: {estimated_radius} Earth radii")
    print(f"Reference radius: {reference_radius} Earth radii")
    print(f"Radius error: {radius_error:.2f}%")


if __name__ == "__main__":
    validate_candidate()

