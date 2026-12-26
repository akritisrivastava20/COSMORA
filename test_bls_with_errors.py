
import lightkurve as lk
import numpy as np
from astropy.timeseries import BoxLeastSquares

lc = lk.read(
    "data/raw/pi_mensae_tess.fits"
).remove_nans().remove_outliers()

periods = np.linspace(6.20, 6.32, 50000)
durations = np.array([2.0, 2.5, 3.0, 3.5, 4.0]) / 24

print("\nCOSMORA BLS WITH PHOTOMETRIC ERRORS")
print("=" * 75)

for window in [201, 401, 801]:

    flat = lc.flatten(
        window_length=window,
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

    print(f"\nWINDOW: {window}")
    print("-" * 75)
    print("Valid observations:", len(time))
    print("Median flux error (ppm):",
          np.median(flux_err) * 1e6)

    bls = BoxLeastSquares(
        time,
        flux,
        dy=flux_err
    )

    result = bls.power(
        periods,
        durations,
        objective="snr"
    )

    i = np.argmax(result.power)

    print("Best period:", result.period[i])
    print("Transit depth (ppm):",
          result.depth[i] * 1e6)
    print("Depth uncertainty (ppm):",
          result.depth_err[i] * 1e6)
    print("Depth SNR:", result.depth_snr[i])
    print("BLS power:", result.power[i])
    print("Duration (hours):",
          result.duration[i] * 24)

print("\nBLS ERROR-WEIGHTED ANALYSIS COMPLETED")
print("=" * 75)
