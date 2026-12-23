
import os
from datetime import date


def generate_final_report():

    os.makedirs("reports", exist_ok=True)

    report = """
# COSMORA
## Final Exoplanet Candidate Assessment

**Project:** COSMORA — Discovering Worlds Beyond Our Own
**Mission:** NASA TESS
**Target:** Pi Mensae
**Sector:** 1
**Assessment date:** {assessment_date}

---

## 1. Executive Summary

COSMORA analysed TESS photometric observations to investigate
a recurring transit-like signal.

The analysis identified a periodic signal near 6.27 days.
A physical transit model was optimized across five observed
transit events.

The signal is a candidate for further investigation.
Photometric analysis alone does not establish that it is
a confirmed exoplanet.

## 2. Observation and Data Quality

| Parameter | Result |
|---|---:|
| Total observations | 18,257 |
| Valid observations | 18,257 |
| Missing/invalid observations | 0 |
| Observation duration | 27.88 days |
| Relative flux scatter | 133.78 ppm |
| Mission | TESS |
| Sector | 1 |

Zero invalid observations does not mean the data are free
from instrumental systematics or correlated noise.

## 3. Transit Detection

| Parameter | Result |
|---|---:|
| Orbital period | 6.27018701 days |
| BLS transit duration | 2.52 hours |
| BLS transit depth | 187.80 ppm |
| Transit events analysed | 5 |

The Box Least Squares analysis identified a recurring
transit-like signal.

## 4. Physical Transit Modelling

A multi-transit BATMAN model was optimized using all
five selected events.

| Parameter | Best estimate |
|---|---:|
| Planet-star radius ratio | 0.017029 |
| Scaled semi-major axis (a/Rstar) | 7.6689 |
| Inclination | 83.3083 degrees |
| Model transit duration | 3.056 hours |
| RMS residual | 119.06 ppm |
| Mean residual | 0.25 ppm |

The physical model depends on adopted limb-darkening
coefficients, noise assumptions and the transit model.

## 5. Bootstrap Parameter Uncertainty

200 successful bootstrap fits were obtained.

| Parameter | Best fit | 68% interval | 95% interval |
|---|---:|---:|---:|
| Radius ratio | 0.01703 | 0.01602–0.01730 | 0.01502–0.01785 |
| a/Rstar | 7.6689 | 7.1024–10.6843 | 6.0602–16.6203 |
| Inclination | 83.308° | 82.652–85.846° | 81.144–89.434° |
| Duration (hours) | 3.056 | 2.926–3.111 | 2.876–3.184 |

These intervals are conditional on the adopted bootstrap
procedure and model assumptions.

## 6. Transit Timing Analysis

Five transit events were analysed.

The refined ephemeris was:

- Epoch: 1325.498960 BTJD
- Period: 6.27018701 days
- O-C residual standard deviation: approximately 7.83 minutes

Only five events are available, and the timing analysis
uses an approximate transit-centre method. Therefore,
transit timing variations are not established.

## 7. Transit Depth Consistency

Individual measured transit depths:

| Event | Depth |
|---|---:|
| 0 | 284.06 ppm |
| 1 | 140.30 ppm |
| 2 | 243.83 ppm |
| 3 | 274.22 ppm |
| 4 | 274.99 ppm |

Mean depth: 243.48 ppm.

The variation between individual events deserves further
investigation. It may arise from noise, local stellar
variability, instrumental effects or modelling limitations.

## 8. Candidate Validation Tests

### Odd-even comparison

- Odd-event mean depth: 207.77 ppm
- Even-event mean depth: 263.10 ppm
- Difference: 55.33 ppm

This comparison is based on only five events and is
not sufficient to establish or exclude an eclipsing binary.

### Out-of-transit diagnostics

- Out-of-transit RMS: 122.82 ppm
- Robust scatter (MAD): 116.38 ppm

### Secondary eclipse search

- Strongest trial phase: 0.2862
- Estimated depth: 18.42 ppm
- Approximate uncertainty: 6.23 ppm
- Approximate depth/uncertainty: 2.96

The strongest trial phase is not near 0.5, as expected
for a secondary eclipse in a circular orbit.
This exploratory scan is not a formal detection or
false-alarm probability calculation.

## 9. Robustness Assessment

Removing one extreme residual changed the fitted
radius ratio by approximately 0.157%.

However, leave-one-transit-out fits showed substantial
variation in orbital geometry parameters.

This indicates that some fitted parameters are sensitive
to which transit events are included.

The physical interpretation should therefore remain cautious.

## 10. Scientific Conclusion

COSMORA identified a recurring transit-like photometric
signal with an orbital period near 6.27 days.

A multi-event physical transit model was successfully
optimized, and bootstrap, residual, timing and validation
diagnostics were performed.

However, several limitations remain:

1. Only five transit events were analysed.
2. Individual transit depths show noticeable variation.
3. Orbital geometry estimates are sensitive to event selection.
4. The secondary eclipse search is exploratory.
5. Photometric data alone cannot rule out false-positive
   scenarios such as eclipsing binaries or instrumental effects.

**Final classification: TRANSIT-LIKE EXOPLANET CANDIDATE
REQUIRING FURTHER VALIDATION.**

This analysis does not constitute confirmation of a planet.

## 11. Recommended Further Work

1. Compare the signal with independent TESS sectors.
2. Inspect pixel-level data and nearby contaminating sources.
3. Investigate stellar variability and instrumental systematics.
4. Refine transit modelling with justified stellar parameters
   and limb-darkening constraints.
5. Obtain independent follow-up observations where possible.

---

**COSMORA | Discovering Worlds Beyond Our Own**
""".format(assessment_date=date.today().isoformat())

    output_file = "reports/COSMORA_candidate_assessment.md"

    with open(output_file, "w", encoding="utf-8") as file:
        file.write(report)

    print("\n--- COSMORA FINAL ASSESSMENT ---")
    print("Report generated successfully!")
    print("Saved to:", output_file)
    print("Classification: Transit-like exoplanet candidate")
    print("Status: Further validation required")


if __name__ == "__main__":
    generate_final_report()
