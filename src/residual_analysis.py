
import numpy as np
import lightkurve as lk
import batman
import matplotlib.pyplot as plt
from scipy.optimize import least_squares
import os


def baseline_corrected_model():

    print("Loading COSMORA data...")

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

    def model_function(p):

        rp, a, inc, offset = p

        params.rp = rp
        params.a = a
        params.inc = inc

        model = batman.TransitModel(params, fit_time)

        return model.light_curve(params) + offset

    def residual_function(p):
        return model_function(p) - fit_flux

    print("Optimizing baseline-corrected model...")

    initial = [0.013704, 15.0, 88.0, 0.0]

    result = least_squares(
        residual_function,
        initial,
        bounds=(
            [0.001, 5.0, 80.0, -0.001],
            [0.05, 40.0, 90.0, 0.001]
        ),
        max_nfev=1000
    )

    best_model = model_function(result.x)

    old_residuals = (
        fit_flux - model_function([0.013987, 11.0866, 85.9904, 0])
    )

    new_residuals = fit_flux - best_model

    old_rms = np.sqrt(np.mean(old_residuals ** 2))
    new_rms = np.sqrt(np.mean(new_residuals ** 2))

    print("\n--- COSMORA BASELINE CORRECTION REPORT ---")
    print("Radius ratio:", result.x[0])
    print("Semi-major axis:", result.x[1])
    print("Inclination:", result.x[2])
    print("Baseline offset:", result.x[3])
    print("Baseline offset (ppm):", result.x[3] * 1e6)
    print("Previous RMS (ppm):", old_rms * 1e6)
    print("Corrected RMS (ppm):", new_rms * 1e6)
    print("Mean residual (ppm):", np.mean(new_residuals) * 1e6)
    print("Optimization successful:", result.success)

    phase_hours = (
        (fit_time - epoch + period / 2) % period
        - period / 2
    ) * 24

    order = np.argsort(phase_hours)

    fig, axes = plt.subplots(2, 1, figsize=(12, 9))

    axes[0].scatter(
        phase_hours,
        fit_flux,
        s=4,
        alpha=0.25,
        label="TESS observations"
    )

    axes[0].plot(
        phase_hours[order],
        best_model[order],
        linewidth=2,
        label="Baseline-corrected BATMAN model"
    )

    axes[0].set_title("COSMORA | Improved Physical Transit Model")
    axes[0].set_xlabel("Orbital Phase (hours)")
    axes[0].set_ylabel("Normalized Flux")
    axes[0].legend()
    axes[0].grid(alpha=0.3)

    axes[1].scatter(
        phase_hours,
        new_residuals * 1e6,
        s=4,
        alpha=0.3
    )

    axes[1].axhline(0, color="black", linestyle="--")
    axes[1].set_title("Corrected Model Residuals")
    axes[1].set_xlabel("Orbital Phase (hours)")
    axes[1].set_ylabel("Residuals (ppm)")
    axes[1].grid(alpha=0.3)

    plt.tight_layout()

    os.makedirs("reports/figures", exist_ok=True)

    plt.savefig(
        "reports/figures/baseline_corrected_model.png",
        dpi=300
    )

    plt.show()


if __name__ == "__main__":
    baseline_corrected_model()
