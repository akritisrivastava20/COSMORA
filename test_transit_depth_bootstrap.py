
import lightkurve as lk
import numpy as np

# --------------------------------------------------
# COSMORA: TRANSIT DEPTH BOOTSTRAP
# --------------------------------------------------

INPUT_FILE = "data/raw/pi_mensae_tess.fits"

PERIOD = 6.2684253685
EPOCH = 1325.50112716
DURATION_HOURS = 2.6
WINDOW = 401

BOOTSTRAP_ITERATIONS = 10000

rng = np.random.default_rng(42)

print("\nCOSMORA | TRANSIT DEPTH BOOTSTRAP")
print("=" * 75)

# Load raw light curve
lc = (
    lk.read(INPUT_FILE)
    .remove_nans()
    .remove_outliers()
)

# Detrend using 401-point window
flat = lc.flatten(
    window_length=WINDOW,
    polyorder=2
).normalize()

time = flat.time.value
flux = flat.flux.value

valid = np.isfinite(time) & np.isfinite(flux)

time = time[valid]
flux = flux[valid]

duration = DURATION_HOURS / 24

event_depths = []

# --------------------------------------------------
# STEP 1: MEASURE INDIVIDUAL TRANSIT DEPTHS
# --------------------------------------------------

print("\n1. INDIVIDUAL TRANSIT DEPTHS")
print("-" * 75)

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
        f"{depth:.2f} ppm"
    )

event_depths = np.array(event_depths)

if len(event_depths) < 2:
    raise ValueError("Not enough transit events for bootstrap.")

# --------------------------------------------------
# STEP 2: ORIGINAL DEPTH STATISTICS
# --------------------------------------------------

mean_depth = np.mean(event_depths)
std_depth = np.std(event_depths, ddof=1)
sem_depth = std_depth / np.sqrt(len(event_depths))

print("\n2. ORIGINAL STATISTICS")
print("-" * 75)

print("Number of events:", len(event_depths))
print("Mean depth:", mean_depth, "ppm")
print("Standard deviation:", std_depth, "ppm")
print("Standard error of mean:", sem_depth, "ppm")

# --------------------------------------------------
# STEP 3: EVENT-LEVEL BOOTSTRAP
# --------------------------------------------------

bootstrap_means = np.empty(BOOTSTRAP_ITERATIONS)

for i in range(BOOTSTRAP_ITERATIONS):

    sampled = rng.choice(
        event_depths,
        size=len(event_depths),
        replace=True
    )

    bootstrap_means[i] = np.mean(sampled)

ci_lower, ci_upper = np.percentile(
    bootstrap_means,
    [2.5, 97.5]
)

bootstrap_std = np.std(
    bootstrap_means,
    ddof=1
)

print("\n3. BOOTSTRAP RESULTS")
print("-" * 75)

print("Bootstrap iterations:", BOOTSTRAP_ITERATIONS)
print("Bootstrap mean:", np.mean(bootstrap_means), "ppm")
print("Bootstrap standard deviation:", bootstrap_std, "ppm")

print("95% percentile interval:")
print("Lower:", ci_lower, "ppm")
print("Upper:", ci_upper, "ppm")

# --------------------------------------------------
# STEP 4: LEAVE-ONE-OUT SENSITIVITY
# --------------------------------------------------

print("\n4. LEAVE-ONE-OUT ANALYSIS")
print("-" * 75)

for i in range(len(event_depths)):

    remaining = np.delete(event_depths, i)

    print(
        f"Without event {i}: "
        f"Mean depth = {np.mean(remaining):.2f} ppm"
    )

# --------------------------------------------------
# STEP 5: COMPARISON
# --------------------------------------------------

print("\n5. COMPARISON WITH BLS")
print("-" * 75)

print("BLS depth: 186.54 ppm")
print("Event mean depth:", round(mean_depth, 2), "ppm")
print("Difference:", round(mean_depth - 186.54, 2), "ppm")

print("\nCOSMORA BOOTSTRAP COMPLETED")
print("=" * 75)
