
import lightkurve as lk


def search_target_data(target="Pi Mensae"):
    print(f"Searching NASA TESS data for {target}...")

    search_result = lk.search_lightcurve(
        target,
        mission="TESS"
    )

    if len(search_result) == 0:
        raise ValueError("No TESS observations found.")

    print(search_result)

    return search_result



def download_lightcurve(target="Pi Mensae"):
    search_result = search_target_data(target)

    print("Available observations:", len(search_result))
    print("Downloading first observation...")

    lightcurve = search_result[0].download()

    if lightcurve is None:
        raise RuntimeError("Download failed. No light curve received.")

    lightcurve = lightcurve.remove_nans()
    lightcurve = lightcurve.remove_outliers()

    lightcurve.to_fits(
        "data/raw/pi_mensae_tess.fits",
        overwrite=True
    )

    print("TESS light curve downloaded successfully!")

    return lightcurve
