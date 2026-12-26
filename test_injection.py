
import lightkurve as lk
import numpy as np

lc = lk.read(
    "data/raw/pi_mensae_tess.fits"
).remove_nans()

period = 4.137
duration = 0.105
time = lc.time.value
epoch = time.min() + 1.0

phase = (
    (time - epoch + period / 2) % period
) - period / 2

inside = np.abs(phase) <= duration / 2

outside = (
    (np.abs(phase) >= 0.12) &
    (np.abs(phase) <= 0.20)
)

print("\nUNMASKED INJECTION RECOVERY")
print("=" * 65)

for depth_ppm in [100, 200, 500]:

    injected_lc = lc.copy()

    injected_lc.flux = (
        lc.flux * (1 - depth_ppm * 1e-6 * inside)
    )

    print(f"\nInjected depth: {depth_ppm} ppm")
    print("Window | Recovered (ppm) | Recovery (%)")

    for window in [201, 401, 801]:

        original_flat = lc.flatten(
            window_length=window,
            polyorder=2,
            sigma=10
        ).normalize()

        injected_flat = injected_lc.flatten(
            window_length=window,
            polyorder=2,
            sigma=10
        ).normalize()

        difference = (
            original_flat.flux.value
            - injected_flat.flux.value
        )

        recovered = (
            np.nanmedian(difference[inside])
            - np.nanmedian(difference[outside])
        ) * 1e6

        recovery = recovered / depth_ppm * 100

        print(
            window,
            "|", round(recovered, 2),
            "|", round(recovery, 2)
        )
