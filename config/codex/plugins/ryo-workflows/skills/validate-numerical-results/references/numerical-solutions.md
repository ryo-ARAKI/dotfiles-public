# Numerical solutions

## Localize the error

Check the quantity used in the decision. A converged integral can hide local errors, and a converged mean can coexist with an unresolved tail.
For a field, choose the relevant region, times, components and norm. For chaotic trajectories beyond a useful tracking time, compare the requested statistics if that is the scientific target.

| Suspected contribution | Discriminating evidence |
| --- | --- |
| Spatial or temporal discretization | Compare matched refinements, varying one spacing at a time where possible. Distinguish the integration step from the output interval. |
| Iterative or roundoff error | Compare the target quantity under tighter solver tolerances or higher precision at fixed discretization. A small solver residual alone says little about error in an ill-conditioned problem. |
| Domain, boundary or initial data | Check that the reference solves the same problem. Identify sensitivity to domain size, boundary treatment or initialization separately from grid refinement. |
| Conservation or cancellation | Inspect individual terms, signs, flux directions, time windows and normalization before reduction. Check local balances if global cancellation could hide the discrepancy. |

Use existing comparisons first. If a contrast is missing, describe the proposed calculation separately.
For floating-point checks and independent code comparisons, see [Numerical checks](../../verify-mathematical-derivations/references/numerical-checks.md).

## Interpret refinement

Match the physical problem, units, output definition and sampling protocol across levels.
For example, when refining a lattice Boltzmann calculation, check the conversion from lattice to physical units and whether the intended dimensionless parameters are preserved.
If both space and time steps change, report sensitivity along that refinement path. Separate contributions require additional evidence.

Report signed changes and their scale relative to the target. A difference between two grids is an observed sensitivity, not an upper bound on the remaining error.
Before inferring an order or extrapolating, check that the levels support a common leading error law in the asymptotic regime.
Distinguish an assumed order from one estimated from the data. Investigate reversals, plateaus and changes comparable to sampling or solver uncertainty before fitting.
See [NASA's grid convergence tutorial](https://www.grc.nasa.gov/WWW/wind/valid/tutorial/spatconv.html) for the assumptions behind Richardson extrapolation.

### Example: two uses of a DNS flux

Suppose positive flux denotes forward transfer at a fixed physical cutoff. The saved time averages in common units are

| Grid | A | B | B − A |
| --- | ---: | ---: | ---: |
| 128³ | 1.120 | 1.080 | −0.040 |
| 256³ | 1.040 | 1.030 | −0.010 |
| 512³ | 1.000 | 1.020 | +0.020 |

All six saved averages are positive. On the finest grid B exceeds A by 2% relative to A.
The saved results refute a claim that B is larger on every tested grid. The sign of the continuum difference and a 2% effect in the population means remain undetermined.
First look for uncertainty in the contrast at each resolution, accounting for any shared sampling.
If the reversal persists after accounting for sampling, propose a finer grid at matched conditions.
A stable positive difference across the finer levels with uncertainty small relative to the effect would support the ordering over those levels. Another reversal would leave the ordering sensitive to resolution.
If sampling masks the contrast, longer records or additional independent runs may be more informative.

## Check a benchmark or balance

Against an exact reference of 1.000, a deterministic value of 1.003 has absolute error 0.003.
It meets a requirement of 0.005 and fails one of 0.001 for this benchmark. For an uncertain reference or rounded output, account for its precision before deciding a close case.

For energy in a control volume, suppose the only terms are input, net outward flux and dissipation, all averaged over the same interval.
With rates 10, 3 and 5, the predicted storage rate is 2. Compare with the independently saved energy change divided by elapsed time.
If that rate is 2 the budget closes at the displayed precision. If storage is unavailable, the gap of 2 alone cannot establish a conservation error.
Check whether the implementation enforces closure algebraically before treating agreement as independent evidence of accuracy.
