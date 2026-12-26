
import lightkurve as lk
import numpy as np

# --------------------------------------------------
# COSMORA: 401-POINT DETRENDING NOISE AUDIT
# --------------------------------------------------

INPUT_FILE = "data/raw/pi_mensae_tess.fits"

PERIOD = 6.2684253685
EPOCH = 1325.50112716
DURATION_HOURS = 2.6

WINDOW = 401

print("\nCOSMORA | 401-POINT NOISE AUDIT")
print("=" * 75)

# Load and preprocess
lc = (
    lk.read(INPUT_FILE)
    .remove_nans()
    .remove_outliers()
)

flat = lc.flatten(
    window_length=WINDOW,
    polyorder=2
).normalize()

time = flat.time.value
flux = flat.flux.value
flux_err = flat.flux_err.value

valid = (
    np.isfinite(time)
    & np.isfinite(flux)
    & np.isfinite(flux_err)
    & (flux_err > 0)
)

time = time[valid]
flux = flux[valid]
flux_err = flux_err[valid]

duration = DURATION_HOURS / 24

# Calculate phase relative to candidate ephemeris
phase = (
    (time - EPOCH + PERIOD / 2) % PERIOD
) - PERIOD / 2

in_transit = np.abs(phase) <= duration / 2

print("\n1. TRANSIT DEPTH STABILITY")
print("-" * 75)

event_depths = []

# Identify the five observed transit events
first_event = int(np.ceil((time.min() - EPOCH) / PERIOD))
last_event = int(np.floor((time.max() - EPOCH) / PERIOD))

for k in range(first_event, last_event + 1):

    center = EPOCH + k * PERIOD

    local = np.abs(time - center) <= 0.5

    inside = (
        local
        & (np.abs(time - center) <= duration / 2)
    )

    outside = (
        local
        & (np.abs(time - center) >= duration)
    )

    if np.sum(inside) < 5 or np.sum(outside) < 10:
        continue

    # Fit a linear local baseline using out-of-transit data
    coefficients = np.polyfit(
        time[outside] - center,
        flux[outside],
        1
    )

    baseline = np.polyval(
        coefficients,
        time[inside] - center
    )

    depth = np.median(
        baseline - flux[inside]
    ) * 1e6

    event_depths.append(depth)

    print(
        f"Event {k}: "
        f"Depth = {depth:.2f} ppm | "
        f"Transit points = {np.sum(inside)}"
    )

if event_depths:

    event_depths = np.array(event_depths)

    print("\nIndividual transit statistics:")
    print("Number of events:", len(event_depths))
    print("Mean depth (ppm):", np.mean(event_depths))
    print("Standard deviation (ppm):", np.std(event_depths, ddof=1))
    print("Minimum depth (ppm):", np.min(event_depths))
    print("Maximum depth (ppm):", np.max(event_depths))

# --------------------------------------------------
# 2. TIME-CORRELATED NOISE TEST
# --------------------------------------------------

print("\n\n2. TIME-CORRELATED NOISE TEST")
print("-" * 75)

# Exclude transit observations
oot_flux = flux[~in_transit]
oot_time = time[~in_transit]

# Residuals around normalized baseline
residuals = (oot_flux - 1.0) * 1e6

scatter = np.std(residuals, ddof=1)

cadence_days = np.median(np.diff(time))
cadence_minutes = cadence_days * 24 * 60

print("Out-of-transit observations:", len(residuals))
print("Cadence (minutes):", cadence_minutes)
print("Unbinned RMS (ppm):", scatter)

bin_sizes = [1, 2, 5, 10, 20, 50]

print("\nBin size | Actual RMS | White-noise expectation")
print("-" * 75)

for size in bin_sizes:

    # Use contiguous groups of observations
    usable = (len(residuals) // size) * size

    if usable < size:
        continue

    grouped = residuals[:usable].reshape(-1, size)

    binned = np.mean(grouped, axis=1)

    actual_rms = np.std(binned, ddof=1)
    expected_rms = scatter / np.sqrt(size)

    print(
        f"{size:8d} | "
        f"{actual_rms:10.2f} ppm | "
        f"{expected_rms:10.2f} ppm"
    )

# --------------------------------------------------
# 3. SUMMARY
# --------------------------------------------------

print("\n\n3. AUDIT SUMMARY")
print("=" * 75)

print("Detrending window:", WINDOW)
print("Candidate period:", PERIOD, "days")
print("Candidate duration:", DURATION_HOURS, "hours")
print("BLS reference depth: approximately 186.54 ppm")

if len(event_depths) >= 2:
    print("Individual-event depth scatter:",
          round(np.std(event_depths, ddof=1), 2), "ppm")
else:
    print("Insufficient events for depth-scatter estimate.")

print("\nCOSMORA NOISE AUDIT COMPLETED")
print("=" * 75)
