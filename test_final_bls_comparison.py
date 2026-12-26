
import lightkurve as lk
import numpy as np
from astropy.timeseries import BoxLeastSquares

# --------------------------------------------------
# 1. LOAD RAW TESS DATA
# --------------------------------------------------

lc = lk.read(
    "data/raw/pi_mensae_tess.fits"
)

lc = lc.remove_nans()
lc = lc.remove_outliers()

time = lc.time.value

# --------------------------------------------------
# 2. COMMON BLS SEARCH SETTINGS
# --------------------------------------------------

periods = np.linspace(6.1, 6.4, 10000)

durations = np.array([
    1.5,
    2.0,
    2.5,
    3.0,
    3.05,
    3.5,
    4.0
]) / 24.0

windows = [201, 401, 801]

results = []

print("\nCOSMORA FINAL BLS WINDOW COMPARISON")
print("=" * 90)

# --------------------------------------------------
# 3. DETREND AND RUN BLS
# --------------------------------------------------

for window in windows:

    print(f"\nTesting window: {window}")

    flattened = lc.flatten(
        window_length=window,
        polyorder=2
    ).normalize()

    clean_time = flattened.time.value
    clean_flux = flattened.flux.value

    valid = (
        np.isfinite(clean_time)
        & np.isfinite(clean_flux)
    )

    clean_time = clean_time[valid]
    clean_flux = clean_flux[valid]

    # Build BLS model
    bls = BoxLeastSquares(
        clean_time,
        clean_flux
    )

    # Same period and duration grid for every window
    power = bls.power(
        periods,
        durations,
        objective="snr"
    )

    best_index = np.argmax(power.power)

    best_period = power.period[best_index]
    best_depth = power.depth[best_index]
    best_duration = power.duration[best_index]
    best_epoch = power.transit_time[best_index]
    best_snr = power.depth_snr[best_index]

    result = {
        "window": window,
        "period": best_period,
        "depth": best_depth * 1e6,
        "duration": best_duration * 24,
        "epoch": best_epoch,
        "snr": best_snr
    }

    results.append(result)

    print("Best period:", best_period, "days")
    print("Transit depth:", best_depth * 1e6, "ppm")
    print("Transit duration:", best_duration * 24, "hours")
    print("Transit epoch:", best_epoch)
    print("Depth SNR:", best_snr)

# --------------------------------------------------
# 4. FINAL COMPARISON
# --------------------------------------------------

print("\n\nFINAL COMPARISON")
print("=" * 90)

print(
    "Window | Period (days) | Depth (ppm) "
    "| Duration (hours) | Depth SNR"
)

for r in results:

    print(
        f"{r['window']:6d} | "
        f"{r['period']:13.7f} | "
        f"{r['depth']:10.2f} | "
        f"{r['duration']:16.3f} | "
        f"{r['snr']:9.3f}"
    )

# --------------------------------------------------
# 5. PERIOD DIFFERENCE
# --------------------------------------------------

reference_period = results[1]["period"]

print("\nPERIOD DIFFERENCE FROM 401-POINT RESULT")
print("=" * 90)

for r in results:

    difference = (
        abs(r["period"] - reference_period)
        / reference_period
    ) * 100

    print(
        f"Window {r['window']}: "
        f"{difference:.6f}%"
    )

print("\nCOSMORA BLS COMPARISON COMPLETED!")
print("=" * 90)
