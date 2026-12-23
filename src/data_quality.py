
import os
import numpy as np
import lightkurve as lk
import matplotlib.pyplot as plt


def inspect_data():
    file_path = "data/raw/pi_mensae_tess.fits"
    lc = lk.read(file_path)

    time = lc.time.value
    flux = lc.flux.value

    valid = np.isfinite(time) & np.isfinite(flux)
    time = time[valid]
    flux = flux[valid]

    median_flux = np.median(flux)
    relative_flux_ppm = (flux / median_flux - 1) * 1e6

    print("\n--- COSMORA DATA QUALITY REPORT ---")
    print("Total valid observations:", len(time))
    print("Observation duration:",
          round(np.max(time) - np.min(time), 3), "days")
    print("Median flux:", median_flux)
    print("Flux standard deviation:", np.std(flux))
    print("Relative standard deviation:",
          round(np.std(relative_flux_ppm), 2), "ppm")

    os.makedirs("reports/figures", exist_ok=True)

    # Plot 1: TESS light curve
    plt.figure(figsize=(12, 5))
    plt.scatter(time, flux, s=2)
    plt.xlabel("Time (BTJD)")
    plt.ylabel("Flux")
    plt.title("COSMORA | TESS Raw Light Curve")
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(
        "reports/figures/raw_quality_plot.png",
        dpi=300
    )
    plt.show()

    # Plot 2: Flux distribution
    plt.figure(figsize=(10, 5))
    plt.hist(relative_flux_ppm, bins=60)
    plt.xlabel("Relative Flux Deviation (ppm)")
    plt.ylabel("Number of Observations")
    plt.title("COSMORA | TESS Flux Distribution")
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(
        "reports/figures/flux_distribution.png",
        dpi=300
    )
    plt.show()

    print("\nDiagnostic plots saved successfully!")


if __name__ == "__main__":
    inspect_data()
