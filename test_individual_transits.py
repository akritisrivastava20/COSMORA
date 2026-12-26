
import lightkurve as lk
import numpy as np

lc = lk.read(
    "data/raw/pi_mensae_tess.fits"
).remove_nans()

period = 6.270187
epoch = 1325.49696
duration = 0.105

windows = [201, 401, 801]

for window in windows:

    clean_lc = lc.flatten(
        window_length=window,
        polyorder=2
    ).normalize()

    time = clean_lc.time.value
    flux = clean_lc.flux.value

    depths = []

    print(f"\nFLATTENING WINDOW: {window}")
    print("-" * 55)
    print("Transit | Depth (ppm)")

    for n in range(5):

        center = epoch + n * period
        dt = time - center

        local = np.abs(dt) <= 0.20
        inside = np.abs(dt) <= duration / 2

        outside = (
            (np.abs(dt) > duration / 2) &
            (np.abs(dt) <= 0.20)
        )

        if np.sum(inside) < 5 or np.sum(outside) < 10:
            print(n + 1, "| Insufficient data")
            continue

        slope, intercept = np.polyfit(
            dt[outside],
            flux[outside],
            1
        )

        baseline = slope * dt[inside] + intercept

        normalized_flux = flux[inside] / baseline

        depth = (
            1 - np.nanmedian(normalized_flux)
        ) * 1e6

        depths.append(depth)

        print(
            n + 1,
            "|",
            round(depth, 2)
        )

    if depths:
        print("Mean depth:", round(np.mean(depths), 2), "ppm")
        print("Depth scatter:", round(np.std(depths, ddof=1), 2), "ppm")
