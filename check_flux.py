
import lightkurve as lk
import numpy as np

lc = lk.read(
    "data/raw/pi_mensae_tess.fits"
).remove_nans()

clean_lc = lc.flatten(
    window_length=401,
    polyorder=2
).normalize()

time = clean_lc.time.value
flux = clean_lc.flux.value

print("\nGLOBAL FLUX STATISTICS")
print("Median:", np.nanmedian(flux))
print("Minimum:", np.nanmin(flux))
print("Maximum:", np.nanmax(flux))

period = 6.270187
epoch = 1325.49696

print("\nINDIVIDUAL TRANSIT FLUX STATISTICS")

for n in range(5):

    center = epoch + n * period
    mask = np.abs(time - center) <= 0.20

    values = flux[mask]

    print(f"\nTransit {n + 1}")
    print("Points:", len(values))
    print("Median:", np.nanmedian(values))
    print("Minimum:", np.nanmin(values))
    print("Maximum:", np.nanmax(values))

