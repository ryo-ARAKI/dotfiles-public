# Statistical estimates

## Identify what was sampled

Trace the statistic to its population or process, sampling unit, observation interval, duration, independent realizations and weighting.
Check whether missing data, selected windows or exclusions preferentially remove extremes or one condition.
Separate the variability of observations (SD), uncertainty of an estimate (such as its standard error), bias against the intended target and RMSE against a specified reference.
Use an interval only for the quantity, conditions and uncertainty sources it covers.

For a stationary target, look for initial transients, drift, regime changes and sensitivity to the retained window.
Compare early and late portions or independent runs where evidence permits. Stable windows alone cannot rule out slower variation.
For a time-dependent target, preserve the time or phase of interest. Averaging a transient away can change the question.

## Judge precision at the right level

Inspect existing diagnostics first. The following choices guide explicitly requested re-estimation or a proposal for missing analysis.

- Identify dependence from time ordering, spatial clustering, overlapping windows, shared random inputs or repeated measurements.
  For a mean, use independent replicates, a justified correlation-based standard error or blocks long enough to capture the relevant dependence.
  Check sensitivity to block length and whether enough blocks remain. If the record cannot resolve the slow variation, report that limitation.
- Assess effective sample size for the statistic in question. For a nonlinear statistic, preserve dependence when resampling and repeat the relevant estimation steps within each replicate.
  Resampling individual correlated points as independent can conceal uncertainty.
- For a paired comparison, preserve pairs and assess the difference directly. With independent groups, justify independence.
  Separate intervals for the two means do not determine the uncertainty of a paired difference. A failure to resolve a difference leaves equivalence open.
- Check bias separately. Compare with a matched known target or controlled data when available. Vary sample length and estimator settings while tracking changes in the target itself.
  A narrow interval can coexist with substantial bias.

For DNS statistics, a refinement trend can be masked by sampling variation. See [Oliver et al.](https://arxiv.org/abs/1311.0828) for an example accounting for both contributions.

## Examples

**Duplicated records.** Suppose 100 independent draws with population SD 1 are each stored ten times.
The mean is unchanged and its standard error is 0.1. Treating all 1,000 rows as independent gives about 0.032 and would incorrectly pass a standard-error requirement of 0.05.
If only the mean and row count survive, they cannot establish either the dependence structure or the standard error.
Look for original records or independent run summaries before proposing more sampling.

**Shell model.** A stable second moment gives little information about a sixth moment dominated by intermittent bursts.
For example, replacing one of 10,000 unit amplitudes with a burst of amplitude 5 changes the second raw moment from 1 to 1.0024 and the sixth from 1 to 2.5624.
Compare contributions to the sixth moment across independent records or blocks and examine whether a few bursts control the estimate.
Keep genuine extremes in the primary estimate. If the available records contain too few independent bursts, state which lower-order findings survive and what additional duration or realizations would test the tail.

**Information flow.** Match direction, conditioning, units and lag. A finite-lag quantity and its derivative limit can differ even for an exact calculation.
At fixed target and matched observations, compare sensitivity to estimator settings with the effect of interest.
For a signed net flow, a change from +0.02 to −0.01 across settings leaves the direction sensitive to that choice.
A known-answer control at matched sample sizes can help distinguish finite-sample bias from variation across records.

**Ornstein–Uhlenbeck process.** For `dX = −X dt + √2 dW` starting at zero, the variance at time `t` is `1 − exp(−2t)`.
At `t = 1` the target is about 0.865. Comparing with the stationary variance 1 would attribute a transient to error.
For independent paths, compare the uncertainty of the estimated variance at that time with the discrepancy.
To isolate time discretization, compare the exact variance of the discrete update, if available, with the continuous target. Otherwise compare matched step sizes at the same final time, allowing for sampling uncertainty.
