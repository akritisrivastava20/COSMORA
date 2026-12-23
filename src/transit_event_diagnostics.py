
import numpy as np
import lightkurve as lk
import matplotlib.pyplot as plt
import os
from astropy.timeseries import BoxLeastSquares


def plot_transit_events():

    print("Loading cleaned TESS observations...")

    lc = lk.read("data/processed/pi_mensae_clean.fits")

    time = lc.time.value
    flux = lc.flux.value

    valid = np.isfinite(time) & np.isfinite(flux)
    time = time[valid]
    flux = flux[valid]

    order = np.argsort(time)
    time = time[order]
    flux = flux[order]

    # Detect the strongest periodic signal
    model = BoxLeastSquares(time, flux)

    periods = np.linspace(0.5, 15, 10000)
    durations = np.array([0.05, 0.1, 0.15, 0.2, 0.3])

    results = model.power(periods, durations)

    best = np.argmax(results.power)

    period = float(results.period[best])
    duration = float(results.duration[best])
    epoch = float(results.transit_time[best])

    print("\n--- COSMORA EVENT DIAGNOSTICS ---")
    print("Period:", round(period, 5), "days")
    print("Duration:", round(duration, 5), "days")

    transit_numbers = np.round(
        (time - epoch) / period
    ).astype(int)

    events = []

    for number in np.unique(transit_numbers):

        centre = epoch + number * period
        difference = time - centre

        window = np.abs(difference) < 0.20

        inside = (
            window &
            (np.abs(difference) < duration / 2)
        )

        outside = (
            window &
            (np.abs(difference) >= duration) &
            (np.abs(difference) < 0.20)
        )

        if np.sum(inside) < 10 or np.sum(outside) < 10:
            continue

        baseline = np.median(flux[outside])

        depth = (
            (baseline - np.median(flux[inside]))
            / baseline * 1e6
        )

        relative_flux = (
            flux[window] / baseline - 1
        ) * 1e6

        events.append({
            "number": number,
            "hours": difference[window] * 24,
            "flux": relative_flux,
            "inside": inside[window],
            "depth": depth,
            "baseline": baseline,
            "count": np.sum(inside)
        })

    if not events:
        print("No suitable transit events found.")
        return

    fig, axes = plt.subplots(
        len(events), 1,
        figsize=(11, 3 * len(events)),
        sharex=True
    )

    if len(events) == 1:
        axes = [axes]

    half_duration_hours = duration * 12

    for ax, event in zip(axes, events):

        outside = ~event["inside"]

        ax.scatter(
            event["hours"][outside],
            event["flux"][outside],
            s=9,
            alpha=0.5,
            label="Outside transit"
        )

        ax.scatter(
            event["hours"][event["inside"]],
            event["flux"][event["inside"]],
            s=12,
            alpha=0.7,
            label="Inside transit"
        )

        ax.axhline(0, linestyle="--", alpha=0.6)

        ax.axvspan(
            -half_duration_hours,
            half_duration_hours,
            alpha=0.12
        )

        ax.axvline(0, linestyle=":", alpha=0.7)

        ax.set_ylabel("Relative Flux (ppm)")

        ax.set_title(
            f"Transit {event['number']} | "
            f"Depth: {event['depth']:.2f} ppm"
        )

        ax.grid(alpha=0.3)
        ax.legend(loc="best")

        print(
            f"Transit {event['number']}: "
            f"Depth = {event['depth']:.2f} ppm | "
            f"In-transit points = {event['count']}"
        )

    axes[-1].set_xlabel(
        "Time from Predicted Transit Centre (hours)"
    )

    fig.suptitle(
        "COSMORA | Individual Transit Event Diagnostics",
        fontsize=15
    )

    plt.tight_layout()

    os.makedirs("reports/figures", exist_ok=True)

    plt.savefig(
        "reports/figures/individual_transit_diagnostics.png",
        dpi=300
    )

    plt.show()

    print("\nDiagnostic figure saved successfully!")


if __name__ == "__main__":
    plot_transit_events()
