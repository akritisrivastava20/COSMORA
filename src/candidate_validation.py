
import numpy as np
import lightkurve as lk
import matplotlib.pyplot as plt
import os


def candidate_validation():

    print("Loading COSMORA observations...")

    lc = lk.read("data/processed/pi_mensae_clean.fits")

    time = lc.time.value
    flux = lc.flux.value

    valid = np.isfinite(time) & np.isfinite(flux)
    time = time[valid]
    flux = flux[valid]

    order = np.argsort(time)
    time = time[order]
    flux = flux[order]

    # Previously estimated ephemeris
    period = 6.27018701
    epoch = 1325.498960
    duration = 0.105

    half_width = duration / (2 * period)

    # Calculate orbital phase
    phase = ((time - epoch + period / 2) % period) / period
    phase = phase - 0.5

    # Primary transit mask
    primary_mask = np.abs(phase) < half_width

    # Secondary eclipse mask: phase approximately +/- 0.5
    secondary_mask = (
        np.abs(np.abs(phase) - 0.5) < half_width
    )

    baseline_mask = ~(primary_mask | secondary_mask)

    baseline = np.median(flux[baseline_mask])

    primary_flux = np.median(flux[primary_mask])
    secondary_flux = np.median(flux[secondary_mask])

    primary_depth = (
        (baseline - primary_flux) / baseline * 1e6
    )

    secondary_depth = (
        (baseline - secondary_flux) / baseline * 1e6
    )

    # Odd-even transit comparison
    transit_numbers = np.round(
        (time - epoch) / period
    ).astype(int)

    odd_depths = []
    even_depths = []

    for number in np.unique(transit_numbers):

        centre = epoch + number * period

        in_mask = np.abs(time - centre) < duration / 2

        out_mask = (
            (np.abs(time - centre) > duration)
            & (np.abs(time - centre) < 0.20)
        )

        if np.sum(in_mask) < 5 or np.sum(out_mask) < 10:
            continue

        local_baseline = np.median(flux[out_mask])
        local_transit = np.median(flux[in_mask])

        depth = (
            (local_baseline - local_transit)
            / local_baseline * 1e6
        )

        if number % 2 == 0:
            even_depths.append(depth)
        else:
            odd_depths.append(depth)

    odd_mean = (
        np.mean(odd_depths) if odd_depths else np.nan
    )

    even_mean = (
        np.mean(even_depths) if even_depths else np.nan
    )

    # Out-of-transit variability
    oot_flux = flux[baseline_mask]

    oot_rms = np.std(oot_flux) * 1e6

    oot_median = np.median(oot_flux)

    oot_mad = (
        1.4826
        * np.median(np.abs(oot_flux - oot_median))
        * 1e6
    )

    print("\n--- COSMORA CANDIDATE VALIDATION ---")

    print("Orbital period:", period, "days")
    print("Primary transit depth:", primary_depth, "ppm")
    print("Secondary eclipse depth:", secondary_depth, "ppm")

    print("\nOdd-even comparison:")
    print("Odd transit count:", len(odd_depths))
    print("Even transit count:", len(even_depths))
    print("Odd mean depth:", odd_mean, "ppm")
    print("Even mean depth:", even_mean, "ppm")

    if np.isfinite(odd_mean) and np.isfinite(even_mean):
        print(
            "Odd-even depth difference:",
            abs(odd_mean - even_mean),
            "ppm"
        )

    print("\nOut-of-transit diagnostics:")
    print("Out-of-transit RMS:", oot_rms, "ppm")
    print("Robust scatter (MAD):", oot_mad, "ppm")

    # Plot folded light curve
    plt.figure(figsize=(12, 6))

    plt.scatter(
        phase,
        (flux / baseline) - 1,
        s=3,
        alpha=0.15,
        label="TESS observations"
    )

    bins = np.linspace(-0.5, 0.5, 101)
    centres = (bins[:-1] + bins[1:]) / 2

    binned = []

    for i in range(len(bins) - 1):

        selected = (
            (phase >= bins[i])
            & (phase < bins[i + 1])
        )

        if np.any(selected):
            binned.append(
                np.median((flux[selected] / baseline) - 1)
            )
        else:
            binned.append(np.nan)

    plt.plot(
        centres,
        binned,
        "o-",
        markersize=3,
        linewidth=1.5,
        label="Median phase bins"
    )

    plt.axvline(0, color="red", linestyle="--",
                label="Primary transit")

    plt.axvline(0.5, color="green", linestyle=":",
                label="Secondary phase")

    plt.axvline(-0.5, color="green", linestyle=":")

    plt.xlabel("Orbital Phase")
    plt.ylabel("Relative Flux")
    plt.title("COSMORA | Candidate Validation")
    plt.grid(alpha=0.3)
    plt.legend()
    plt.tight_layout()

    os.makedirs("reports/figures", exist_ok=True)

    plt.savefig(
        "reports/figures/candidate_validation.png",
        dpi=300
    )

    plt.show()

    print("\nValidation analysis completed!")
    print("Figure saved: reports/figures/candidate_validation.png")

    print(
        "\nNote: Photometric tests alone cannot confirm "
        "or rule out a planetary candidate."
    )


if __name__ == "__main__":
    candidate_validation()
