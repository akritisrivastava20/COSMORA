
import lightkurve as lk
import numpy as np

lc = lk.read(
    "data/raw/pi_mensae_tess.fits"
).remove_nans()

period = 6.270187
epoch = 1325.49696
duration = 0.105

print("\nTRANSIT DEPTH COMPARISON")
print("-" * 65)
print("Window | In-transit flux | Outside flux | Depth (ppm)")

for window in [201, 401, 801]:

    clean_lc = lc.flatten(
        window_length=window,
        polyorder=2
    ).normalize()

    folded = clean_lc.fold(
        period=period,
        epoch_time=epoch
    )

    phase = folded.time.value
    flux = folded.flux.value

    in_transit = np.abs(phase) <= duration / 2
    out_transit = (
        (np.abs(phase) >= 0.08) &
        (np.abs(phase) <= 0.15)
    )

    transit_flux = np.nanmedian(flux[in_transit])
    outside_flux = np.nanmedian(flux[out_transit])

    depth = (outside_flux - transit_flux) * 1e6

    print(
        window,
        "|", round(transit_flux, 7),
        "|", round(outside_flux, 7),
        "|", round(depth, 2)
    )
