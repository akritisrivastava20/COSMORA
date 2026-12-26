
import lightkurve as lk
import numpy as np
import matplotlib.pyplot as plt

lc = lk.read(
    "data/raw/pi_mensae_tess.fits"
).remove_nans()

period = 6.270187
epoch = 1325.49696
duration = 0.105

fig, axes = plt.subplots(
    5, 1,
    figsize=(12, 14),
    sharex=True
)

clean_lc = lc.flatten(
    window_length=401,
    polyorder=2
).normalize()

time = clean_lc.time.value
flux = clean_lc.flux.value

for n, ax in enumerate(axes):

    center = epoch + n * period
    dt = time - center

    mask = np.abs(dt) <= 0.20

    ax.scatter(
        dt[mask] * 24,
        flux[mask],
        s=8,
        alpha=0.6
    )

    ax.axvline(-duration * 12, linestyle="--")
    ax.axvline(duration * 12, linestyle="--")
    ax.axhline(1.0, linestyle=":", color="black")

    ax.set_ylabel("Flux")
    ax.set_title(f"Transit Event {n + 1}")

axes[-1].set_xlabel("Time from transit centre (hours)")

plt.tight_layout()

plt.savefig(
    "reports/figures/individual_transits.png",
    dpi=300
)

plt.show()
