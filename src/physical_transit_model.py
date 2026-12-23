
import numpy as np
import lightkurve as lk
import batman
import matplotlib.pyplot as plt
from scipy.optimize import least_squares
import os


def fit_physical_transit():

    print("Loading COSMORA TESS data...")

    lc = lk.read("data/processed/pi_mensae_clean.fits")

    time = lc.time.value
    flux = lc.flux.value

    valid = np.isfinite(time) & np.isfinite(flux)
    time = time[valid]
    flux = flux[valid]

    order = np.argsort(time)
    time = time[order]
    flux = flux[order]

    period = 6.27018701
    epoch = 1325.498960

    transit_numbers = np.round(
        (time - epoch) / period
    ).astype(int)

    mask = np.zeros(len(time), dtype=bool)

    for number in np.unique(transit_numbers):
        centre = epoch + number * period
        mask |= np.abs(time - centre) < 0.20

    fit_time = time[mask]
    fit_flux = flux[mask]

    params = batman.TransitParams()
    params.t0 = epoch
    params.per = period
    params.rp = 0.013704
    params.a = 15.0
    params.inc = 88.0
    params.ecc = 0.0
    params.w = 90.0
    params.limb_dark = "quadratic"
    params.u = [0.3, 0.2]

    def model_function(parameters):

        rp, a, inc = parameters

        params.rp = rp
        params.a = a
        params.inc = inc

        model = batman.TransitModel(params, fit_time)
        return model.light_curve(params)

    def residual_function(parameters):
        return model_function(parameters) - fit_flux

    print("Optimizing physical parameters...")

    initial = [0.013704, 15.0, 88.0]

    result = least_squares(
        residual_function,
        initial,
        bounds=(
            [0.001, 5.0, 80.0],
            [0.05, 40.0, 90.0]
        ),
        max_nfev=500
    )

    best_rp, best_a, best_inc = result.x

    best_model = model_function(result.x)

    residuals = fit_flux - best_model
    rms = np.sqrt(np.mean(residuals ** 2))

    print("\n--- COSMORA OPTIMIZED TRANSIT REPORT ---")
    print(f"Radius ratio: {best_rp:.6f}")
    print(f"Semi-major axis (a/Rstar): {best_a:.4f}")
    print(f"Inclination: {best_inc:.4f} degrees")
    print(f"RMS residual: {rms:.8f}")
    print("Optimization successful:", result.success)

    phase_hours = (
        (fit_time - epoch + period / 2) % period
        - period / 2
    ) * 24

    order = np.argsort(phase_hours)

    plt.figure(figsize=(12, 6))

    plt.scatter(
        phase_hours,
        fit_flux,
        s=4,
        alpha=0.25,
        label="TESS observations"
    )

    plt.plot(
        phase_hours[order],
        best_model[order],
        linewidth=2,
        label="Optimized BATMAN model"
    )

    plt.xlabel("Orbital Phase (hours)")
    plt.ylabel("Normalized Flux")
    plt.title("COSMORA | Optimized Physical Transit Model")
    plt.grid(alpha=0.3)
    plt.legend()
    plt.tight_layout()

    os.makedirs("reports/figures", exist_ok=True)

    plt.savefig(
        "reports/figures/optimized_transit_model.png",
        dpi=300
    )

    plt.show()


if __name__ == "__main__":
    fit_physical_transit()
