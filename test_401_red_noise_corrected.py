
import lightkurve as lk
import numpy as np

INPUT_FILE = "data/raw/pi_mensae_tess.fits"

PERIOD = 6.2684253685
EPOCH = 1325.50112716
DURATION_HOURS = 2.6
WINDOW = 401

print("\nCOSMORA | CORRECTED RED-NOISE AUDIT")
print("=" * 75)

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

valid = np.isfinite(time) & np.isfinite(flux)
time = time[valid]
flux = flux[valid]

cadence = np.median(np.diff(time))
cadence_minutes = cadence * 24 * 60

phase = (
    (time - EPOCH + PERIOD / 2) % PERIOD
) - PERIOD / 2

in_transit = (
    np.abs(phase) <= (DURATION_HOURS / 24) / 2
)

oot = ~in_transit
residuals = (flux - 1.0) * 1e6

scatter = np.std(residuals[oot], ddof=1)

# Identify genuinely contiguous observations.
# A gap greater than 1.5 cadences starts a new segment.
breaks = np.where(np.diff(time) > 1.5 * cadence)[0] + 1

segments = np.split(np.arange(len(time)), breaks)

print("Cadence (minutes):", cadence_minutes)
print("Out-of-transit RMS (ppm):", scatter)
print("\nBin size | Actual RMS | White-noise expectation | Blocks")

for size in [2, 5, 10, 20, 50]:

    block_means = []

    for segment in segments:

        # Only complete, uninterrupted blocks
        usable = (len(segment) // size) * size

        if usable == 0:
            continue

        blocks = segment[:usable].reshape(-1, size)

        for block in blocks:

            # Retain only blocks entirely outside transit
            if not np.all(oot[block]):
                continue

            block_means.append(
                np.mean(residuals[block])
            )

    block_means = np.array(block_means)

    if len(block_means) < 2:
        print(size, "| Insufficient blocks")
        continue

    actual_rms = np.std(block_means, ddof=1)
    expected_rms = scatter / np.sqrt(size)

    print(
        f"{size:8d} | "
        f"{actual_rms:10.2f} | "
        f"{expected_rms:24.2f} | "
        f"{len(block_means):6d}"
    )

print("\nCORRECTED NOISE AUDIT COMPLETED")
print("=" * 75)
