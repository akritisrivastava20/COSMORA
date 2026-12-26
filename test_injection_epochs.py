
import lightkurve as lk
import numpy as np

lc = lk.read(
    "data/raw/pi_mensae_tess.fits"
).remove_nans()

time = lc.time.value

period = 4.137
duration = 0.105
depth_ppm = 200

windows = [201, 401, 801]

# Different injection starting epochs
epochs = [
    time.min() + 1.0,
    time.min() + 2.0,
    time.min() + 3.0,
    time.min() + 4.0
]

print("\nINJECTION EPOCH SENSITIVITY")
print("=" * 65)

for epoch in epochs:

    phase = (
        (time - epoch + period / 2) % period
    ) - period / 2

    inside = np.abs(phase) <= duration / 2

    outside = (
        (np.abs(phase) >= 0.12) &
        (np.abs(phase) <= 0.20)
    )

    injected_lc = lc.copy()

    injected_lc.flux = (
        lc.flux * (1 - depth_ppm * 1e-6 * inside)
    )

    print(f"\nInjection epoch: {epoch:.5f}")
    print("Window | Recovered (ppm) | Recovery (%)")

    for window in windows:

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
            "|",
            round(recovered, 2),
            "|",
            round(recovery, 2)
        )
