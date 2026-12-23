
import numpy as np
import lightkurve as lk
import matplotlib.pyplot as plt
import os


def secondary_eclipse_search():

    print("Loading COSMORA observations...")

    lc = lk.read("data/processed/pi_mensae_clean.fits")

    time = lc.time.value
    flux = lc.flux.value

    valid = np.isfinite(time) & np.isfinite(flux)
    time = time[valid]
    flux = flux[valid]

    period = 6.27018701
    epoch = 1325.498960
    duration = 0.105

    phase = ((time - epoch + period / 2) % period) / period
    phase = phase - 0.5

    # Exclude primary transit
    primary_mask = np.abs(phase) < duration / (2 * period)

    baseline_mask = ~primary_mask
    baseline = np.median(flux[baseline_mask])

    # Scan possible secondary eclipse centres
    trial_phases = np.linspace(0.05, 0.45, 150)

    half_width = duration / (2 * period)

    depths = []
    uncertainties = []
    counts = []

    for centre in trial_phases:

        distance = np.abs(phase - centre)

        # Account for circular phase wrapping
        distance = np.minimum(distance, 1 - distance)

        eclipse_mask = distance < half_width

        if np.sum(eclipse_mask) < 5:
            depths.append(np.nan)
            uncertainties.append(np.nan)
            counts.append(np.sum(eclipse_mask))
            continue

        eclipse_flux = flux[eclipse_mask]

        depth = (
            (baseline - np.median(eclipse_flux))
            / baseline * 1e6
        )

        # Approximate uncertainty from robust scatter
        scatter = (
            1.4826
            * np.median(
                np.abs(eclipse_flux - np.median(eclipse_flux))
            )
        )

        uncertainty = (
            scatter / np.sqrt(len(eclipse_flux))
            / baseline * 1e6
        )

        depths.append(depth)
        uncertainties.append(uncertainty)
        counts.append(len(eclipse_flux))

    depths = np.array(depths)
    uncertainties = np.array(uncertainties)

    valid_trials = np.isfinite(depths)

    if not np.any(valid_trials):
        raise ValueError("Not enough observations for phase scan.")

    best_index = np.nanargmax(depths)

    print("\n--- COSMORA SECONDARY ECLIPSE SEARCH ---")

    print("Best trial phase:", trial_phases[best_index])
    print("Estimated depth:", depths[best_index], "ppm")
    print("Approximate uncertainty:", uncertainties[best_index], "ppm")
    print("Observations in window:", counts[best_index])

    if uncertainties[best_index] > 0:
        significance = (
            depths[best_index] / uncertainties[best_index]
        )
        print("Approximate depth / uncertainty:", significance)
    else:
        print("Significance could not be estimated.")

    print("\nImportant: This is an exploratory phase scan.")
    print("The reported uncertainty is approximate, not a formal")
    print("detection significance or false-alarm probability.")

    plt.figure(figsize=(12, 5))

    plt.plot(
        trial_phases,
        depths,
        linewidth=1.5,
        label="Estimated eclipse depth"
    )

    plt.axhline(0, color="black", linestyle="--")

    plt.axvline(
        trial_phases[best_index],
        color="red",
        linestyle=":",
        label="Largest positive depth"
    )

    plt.xlabel("Orbital Phase")
    plt.ylabel("Estimated Dip Depth (ppm)")
    plt.title("COSMORA | Secondary Eclipse Phase Search")
    plt.grid(alpha=0.3)
    plt.legend()
    plt.tight_layout()

    os.makedirs("reports/figures", exist_ok=True)

    plt.savefig(
        "reports/figures/secondary_eclipse_search.png",
        dpi=300
    )

    plt.show()

    print("\nSecondary eclipse search completed!")


if __name__ == "__main__":
    secondary_eclipse_search()
