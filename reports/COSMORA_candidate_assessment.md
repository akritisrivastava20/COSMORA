# COSMORA
## Final Exoplanet Candidate Assessment

**Project:** COSMORA â€” Discovering Worlds Beyond Our Own
**Mission:** NASA TESS
**Target:** Pi Mensae
**TIC ID:** 261136679
**Sector:** 1
**Assessment date:** 2026-12-30

---

## 1. Executive Summary

COSMORA analysed NASA TESS photometric observations of Pi Mensae to investigate a recurring transit-like signal.

The analysis identified a periodic signal near 6.27 days. Five transit events were investigated using Box Least Squares (BLS) detection, physical transit modelling, timing analysis, bootstrap uncertainty estimation, detrending comparisons and synthetic transit injection-recovery experiments.

A multi-transit BATMAN model was successfully optimized. Additional diagnostics revealed sensitivity to detrending choices and noticeable event-to-event depth variation.

The 401-point flattening window demonstrated a favourable balance between transit recovery, profile shape preservation and residual behaviour in synthetic injection experiments.

The signal remains a candidate requiring further validation. Photometric analysis alone does not establish a confirmed exoplanet.

## 2. Observation and Data Quality

| Parameter | Result |
|---|---:|
| Total observations | 18,257 |
| Valid observations | 18,257 |
| Observation duration | 27.88 days |
| Median cadence | 1.99997 minutes |
| Raw flux median | 1.4646024 Ã— 10â¶ |
| Raw flux standard deviation | 195.93414 |
| Relative flux scatter | 133.78 ppm |
| Mission | TESS |
| Sector | 1 |
| Camera | 4 |
| CCD | 2 |

All observations passed the initial validity filtering.

Zero invalid observations do not imply that the data are free from instrumental systematics, stellar variability or correlated noise.

## 3. Transit Detection and Period Analysis

The Box Least Squares algorithm identified a recurring transit-like signal.

The earlier refined transit ephemeris was:

| Parameter | Result |
|---|---:|
| Period | 6.27018701 days |
| Epoch | 1325.498960 BTJD |
| Earlier BLS duration | 2.52 hours |
| Earlier BLS depth | 187.80 ppm |

A subsequent weighted BLS analysis was performed using the photometric uncertainties (`flux_err`) associated with the observations. The analysis was conducted using a 401-point detrending window and the signal-to-noise ratio (SNR) objective.

The weighted BLS analysis produced the following results:

| Parameter | Result |
|---|---:|
| Detection period | 6.26842537 days |
| Transit depth | 186.535 ppm |
| Transit depth uncertainty | 4.600 ppm |
| Detection SNR | 40.555 |
| Transit duration | 2.60 hours |

The weighted BLS analysis was also repeated using the processed light curve. It reproduced the same period, transit depth, SNR and duration, supporting the reproducibility of the result.

The weighted BLS detection period differs from the earlier timing-refined linear ephemeris period of 6.27018701 days. The difference is approximately 0.001762 days (2.54 minutes per orbital cycle).

These values represent results from two distinct procedures: the weighted BLS periodogram identifies the strongest periodic signal by maximizing SNR, whereas the timing-refined ephemeris is obtained by fitting a linear relation to five individually measured transit centres.

The difference indicates sensitivity to the adopted detection and timing procedures. Further analysis is required to reconcile the two estimates and establish a final orbital ephemeris with a reliable uncertainty.

Therefore, COSMORA retains both estimates as method-specific results rather than treating either value as a definitively established orbital period.

### Weighted BLS comparison

| Flattening window | Period (days) | Depth (ppm) | Depth error (ppm) | Formal SNR |
|---|---:|---:|---:|---:|
| 201 | 6.268425 | 105.74 | 4.60 | 22.99 |
| 401 | 6.268425 | 186.54 | 4.60 | 40.56 |
| 801 | 6.268428 | 239.94 | 4.60 | 52.17 |

The weighted analysis used the photometric uncertainty array, producing more meaningful formal depth uncertainties than the earlier unweighted calculation.

The BLS period remains close to 6.27 days across all three windows. However, the recovered depth changes substantially with detrending window length.

**Period reconciliation:** The earlier refined ephemeris and the later weighted BLS period are outputs of different analysis stages. Their small difference should be investigated before adopting one final ephemeris throughout the pipeline.

The formal BLS uncertainties are conditional on the adopted measurement-error model and do not account for all correlated noise or detrending systematics.

## 4. Detrending Window Comparison

Three flattening window lengths were investigated:

| Window | Approximate timescale | Flux scatter |
|---|---:|---:|
| 201 points | 6.7 hours | 122.86 ppm |
| 401 points | 13.37 hours | 125.59 ppm |
| 801 points | 26.7 hours | 127.63 ppm |

The recovered BLS transit depth increased with window length.

The 201-point window produced a shallower signal, suggesting that shorter-timescale detrending may suppress part of the transit profile.

The 801-point window recovered a deeper signal but did not perform as well as the 401-point window in all profile-shape and residual comparisons.

### Synthetic injection-recovery validation

Synthetic BATMAN transit signals were injected and recovered to investigate how detrending affects transit recovery.

For candidate-like transit durations, the clean-candidate injection experiments produced the following results:

| Duration | Window | Depth recovery | Relative residual |
|---|---:|---:|---:|
| 2.5 h | 201 | 86.61% | 5.83% |
| 2.5 h | 401 | 98.65% | 3.80% |
| 2.5 h | 801 | 99.71% | 6.25% |
| 3.05 h | 201 | 73.37% | 8.30% |
| 3.05 h | 401 | 97.55% | 5.60% |
| 3.05 h | 801 | 99.76% | 7.76% |

The 801-point window showed slightly higher amplitude recovery in these experiments. However, the 401-point window provided lower relative residuals and stronger profile-shape agreement.

For the 3.05-hour case, the 401-point window achieved a template correlation of approximately 0.973.

These experiments support the 401-point window as a practical compromise for the present analysis.

The injection experiments are synthetic tests, not independent confirmation of the astrophysical signal. Their conclusions are conditional on the adopted transit models, injection epochs and detrending procedure.

Based on the synthetic injection-recovery experiments, the 401-point flattening window was selected as the provisional preprocessing configuration for subsequent COSMORA analyses.

## 5. Physical Transit Modelling

A multi-transit BATMAN model was optimized using five selected transit events.

| Parameter | Best estimate |
|---|---:|
| Planet-star radius ratio | 0.017029 |
| Scaled semi-major axis (a/Rstar) | 7.6689 |
| Inclination | 83.3083 degrees |
| Model transit duration | 3.056 hours |
| RMS residual | 119.06 ppm |
| Mean residual | 0.25 ppm |
The fitted planet-to-star radius ratio represents the relative size of the transiting object compared with its host star. The inferred parameters describe a transit-like geometry and should not be treated as independently confirmed planetary properties.

The physical model depends on adopted limb-darkening coefficients, stellar parameters, noise assumptions and the transit model.

The fitted geometry should be interpreted cautiously because the available observations provide limited constraints on some orbital parameters. Parameter uncertainties, stellar-property uncertainties and possible correlated photometric noise may affect the inferred physical values.
## 6. Bootstrap Parameter Uncertainty

A total of 200 successful bootstrap fits were obtained to investigate the uncertainty and stability of the fitted transit parameters.

| Parameter | Best fit | 68% interval | 95% interval |
|---|---:|---:|---:|
| Radius ratio | 0.01703 | 0.01602–0.01730 | 0.01502–0.01785 |
| a/Rstar | 7.6689 | 7.1024–10.6843 | 6.0602–16.6203 |
| Inclination | 83.308° | 82.652–85.846° | 81.144–89.434° |
| Duration (hours) | 3.056 | 2.926–3.111 | 2.876–3.184 |

The bootstrap intervals represent the spread of fitted parameters across the successful resampled fits. These intervals are conditional on the adopted bootstrap procedure and transit model assumptions.

The comparatively broad intervals for the scaled semi-major axis and orbital inclination indicate that these parameters are not tightly constrained by the available observations.

The radius ratio and transit duration show comparatively narrower intervals, suggesting greater stability within the adopted fitting framework.

However, the bootstrap intervals do not account for all possible systematic uncertainties, including uncertainties in stellar parameters, limb-darkening assumptions, detrending choices and correlated photometric noise.

Therefore, the reported intervals should be interpreted as conditional parameter uncertainties rather than complete estimates of the physical uncertainty in the candidate system.

## 7. Transit Timing Analysis

Five transit events were analysed using the refined linear ephemeris.

- Epoch: 1325.498960 BTJD
- Period: 6.27018701 days
- O-C residual standard deviation: approximately 7.83 minutes

The O-C residuals show the deviations of the measured transit centres from the predicted transit times based on the fitted linear ephemeris.

Only five transit events are available, and the timing analysis relies on an approximate transit-centre estimation method. These limitations restrict the precision and statistical strength of the timing assessment.

Therefore, the present analysis does not establish the presence of transit timing variations (TTVs). Additional transit observations and more precise transit-centre measurements would be required for a stronger assessment.

## 8. Transit Depth Consistency

Individual transit depths were re-examined using the 401-point detrending analysis and local baseline estimation.

| Event | Depth |
|---|---:|
| 0 | 253.21 ppm |
| 1 | 116.73 ppm |
| 2 | 208.00 ppm |
| 3 | 216.64 ppm |
| 4 | 202.79 ppm |

| Statistic | Result |
|---|---:|
| Mean depth | 199.47 ppm |
| Standard deviation | 50.28 ppm |
| Minimum depth | 116.73 ppm |
| Maximum depth | 253.21 ppm |

The event depths exhibit noticeable variation, particularly for Event 1.

A bootstrap resampling analysis using 10,000 event-level resamples produced:

| Statistic | Result |
|---|---:|
| Bootstrap mean | 199.60 ppm |
| Bootstrap standard deviation | 20.08 ppm |
| 95% percentile interval | 153.92â€“234.08 ppm |

The bootstrap interval describes the resampling distribution of the five measured event depths. It should not be interpreted as a complete uncertainty interval incorporating all instrumental and modelling systematics.

The observed variation between events may arise from photometric noise, local stellar variability, instrumental effects or limitations in the local baseline and transit modelling. No event was excluded solely on the basis of its measured depth. The available five-event sample is insufficient to determine whether the observed variation represents intrinsic transit-depth variability.

## 9. Correlated Noise Audit

A dedicated noise audit was conducted on the 401-point detrended light curve to investigate the residual noise characteristics.

The out-of-transit RMS was approximately:

**122.88 ppm**

The residual scatter was further investigated using time-binned measurements.

| Bin size (points) | Measured RMS (ppm) | Expected white-noise RMS (ppm) |
|---|---:|---:|
| 2 | 89.78 | 86.89 |
| 5 | 60.03 | 54.95 |
| 10 | 44.92 | 38.86 |
| 20 | 32.64 | 27.48 |
| 50 | 22.65 | 17.38 |

The measured RMS remains above the corresponding white-noise expectation across all tested bin sizes.

At 50-point binning, the measured RMS is approximately 30.3% higher than the white-noise expectation.

This excess scatter suggests the possible presence of correlated noise or residual instrumental and detrending systematics. However, this comparison alone does not establish the amplitude or origin of correlated noise.

Consequently, the formal BLS depth uncertainty of approximately 4.60 ppm should not be interpreted as the complete uncertainty of the detected transit signal. Additional systematic and correlated-noise contributions may affect the actual uncertainty.
## 10. Candidate Validation Tests

### 10.1 Odd-even comparison

The odd-even event comparison produced the following mean transit depths:

- Odd-event mean depth: 207.77 ppm
- Even-event mean depth: 263.10 ppm
- Difference: 55.33 ppm

The comparison is based on only five observed transit events. Therefore, the available sample is insufficient to establish or exclude an eclipsing binary scenario based on odd-even depth differences alone.

### 10.2 Out-of-transit diagnostics

The earlier validation analysis produced the following measurements:

- Out-of-transit RMS: 122.82 ppm
- Robust scatter (MAD): 116.38 ppm

A subsequent correlated-noise audit of the 401-point detrended light curve obtained an out-of-transit RMS of approximately 122.88 ppm.

The close agreement between these RMS measurements provides consistency between the two analyses of the same underlying observations.

### 10.3 Secondary eclipse search

An exploratory secondary eclipse search produced the following results:

- Strongest trial phase: 0.2862
- Estimated depth: 18.42 ppm
- Approximate uncertainty: 6.23 ppm
- Approximate depth-to-uncertainty ratio: 2.96

The strongest trial phase is not near phase 0.5, where a secondary eclipse would generally be expected for a circular orbit.

The observed signal therefore does not provide convincing evidence of a secondary eclipse. Furthermore, this exploratory scan does not constitute a formal detection or false-alarm probability calculation.

No secondary eclipse detection is claimed.

## 11. Robustness Assessment

Earlier leave-one-transit-out analyses showed substantial variation in the fitted orbital geometry parameters, indicating that some physical parameters are sensitive to the selection of transit events.

The individual transit-depth analysis also revealed noticeable event-to-event variation, particularly in the measured depth of Event 1.

Synthetic injection-recovery experiments demonstrated that the choice of detrending window can influence the recovered transit depth and transit profile shape. Although the 401-point window provided a practical compromise across the tested recovery and residual metrics, some sensitivity to preprocessing choices remains.

These findings indicate that the candidate's physical interpretation is still sensitive to analysis assumptions, detrending configuration and the limited number of observed transit events.

Consequently, the fitted physical parameters should be treated as provisional rather than independently confirmed properties of a planetary system.

## 12. Scientific Limitations

Several limitations remain in the present analysis:

1. Only five transit events were available for detailed analysis, limiting the statistical strength of the conclusions.
2. Individual transit depths show noticeable event-to-event variation.
3. The estimated orbital geometry parameters are sensitive to event selection.
4. The recovered transit depth and transit profile depend on the adopted detrending window.
5. Residual noise diagnostics suggest departures from ideal white-noise behaviour, potentially indicating correlated noise or systematic effects.
6. The secondary eclipse search is exploratory and does not establish a statistically significant detection.
7. Period estimates obtained from different analysis stages show a discrepancy that requires further investigation and reconciliation.
8. Photometric data alone cannot rule out astrophysical and instrumental false-positive scenarios, including eclipsing binaries, source contamination and instrumental effects.
9. Synthetic injection-recovery experiments assess the performance of the analysis pipeline under controlled conditions but do not independently establish the astrophysical origin of the observed signal.

These limitations mean that the detected signal should remain classified as a transit-like exoplanet candidate requiring further validation.

## 13. Scientific Conclusion

COSMORA identified a recurring transit-like photometric signal in TESS observations of Pi Mensae, with a detected period near 6.27 days.

A multi-event physical transit model was successfully optimized, and additional investigations were performed involving bootstrap parameter uncertainty, individual transit depths, transit timing, secondary eclipse searches, correlated-noise diagnostics and synthetic injection-recovery experiments.

The 401-point flattening window provided a favourable balance between transit-depth recovery and preservation of transit profile shape in the synthetic injection-recovery experiments.

However, the available observations show noticeable event-to-event depth variation and residual noise behaviour consistent with possible correlated noise or systematic effects. Furthermore, period estimates from different analysis stages require further reconciliation.

The fitted physical parameters and astrophysical interpretation therefore remain provisional and subject to additional validation.

**Final classification: TRANSIT-LIKE EXOPLANET CANDIDATE REQUIRING FURTHER VALIDATION.**

This analysis does not constitute confirmation of a planet.

## 14. Recommended Further Work

1. Reconcile the final BLS period and refined transit ephemeris using the selected preprocessing configuration.
2. Compare the signal with independent TESS sectors.
3. Inspect pixel-level data and nearby contaminating sources.
4. Investigate stellar variability and instrumental systematics.
5. Refine transit modelling using justified stellar parameters and limb-darkening constraints.
6. Obtain independent follow-up observations where possible.
7. Investigate the event-to-event depth variation using additional observations.

---

**COSMORA | Discovering Worlds Beyond Our Own**
