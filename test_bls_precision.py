
import lightkurve as lk
import numpy as np
from astropy.timeseries import BoxLeastSquares

lc = lk.read(
    "data/raw/pi_mensae_tess.fits"
).remove_nans().remove_outliers()

periods = np.linspace(
    6.20,
    6.32,
    50000
)

durations = np.array([
    2.0, 2.5, 3.0, 3.5, 4.0
]) / 24

print("\nCOSMORA REFINED BLS ANALYSIS")
print("=" * 85)

for window in [201, 401, 801]:

    flattened = lc.flatten(
        window_length=window,
        polyorder=2
    ).normalize()

    time = flattened.time.value
    flux = flattened.flux.value

    valid = np.isfinite(time) & np.isfinite(flux)

    time = time[valid]
    flux = flux[valid]

    bls = BoxLeastSquares(time, flux)

    result = bls.power(
        periods,
        durations,
        objective="snr"
    )

    index = np.argmax(result.power)

    print(f"\nWINDOW: {window}")
    print("-" * 85)

    print("Best period:", result.period[index])
    print("BLS power:", result.power[index])
    print("Transit depth:", result.depth[index] * 1e6, "ppm")
    print("Depth uncertainty:", result.depth_err[index] * 1e6, "ppm")
    print("Depth SNR:", result.depth_snr[index])
    print("Transit duration:", result.duration[index] * 24, "hours")
    print("Transit epoch:", result.transit_time[index])

print("\nREFINED BLS ANALYSIS COMPLETED")
print("=" * 85)
