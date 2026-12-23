# Numerical Checks

## Choose independent paths

Identify the disputed operation before implementing either side.
For a decomposition, compute the total from the unsplit definition and the terms through a separate path.
For code review, map indices, shapes, units, normalization and boundary treatment to the formula. Compare the actual implementation with a small direct calculation that bypasses the helper under test.
If execution is unavailable or would change research data, state what static inspection establishes and leave runtime behavior open.

For example, test a proposed split of real kinetic energy using exact integer inputs.
Run the following in the Julia REPL to compare twice the kinetic energy per unit mass of the combined velocity with the proposed terms.

```julia
u, v = [1, 2], [3, -1]
total = sum(abs2, u + v)
separate = sum(abs2, u) + sum(abs2, v)
cross = 2 * sum(u .* v)
@show total separate cross total - (separate + cross)
```

The total is 17, the separate terms sum to 15 and the cross term is 2. Require zero residual here because the small integers and all intermediate results are exactly representable.
This input refutes a universal split that omits the cross term. With `v = [2, -1]` the dot product vanishes and the omission is invisible.
Expanding the dot product establishes the corrected identity for real vectors. The two integer cases alone establish only their own values.

## Interpret discrepancies

- Include an admissible case that activates each disputed term. Use a special case with a known answer as a control. Preserve constraints when varying inputs.
- Compare components before reduction if errors can cancel. Report the worst discrepancy and its input when testing several cases.
- For a scalar reference `r` and candidate `c`, one possible criterion is `|c - r| ≤ atol + rtol |r|`.
  Choose the absolute scale in the quantity's units, especially near zero. Justify the relative tolerance from precision, conditioning and approximation error. For arrays, identify the norm or componentwise criterion.
- Check nonfinite values and loss of significance. Vary precision, step size or resolution as appropriate to distinguish roundoff, discretization and a persistent discrepancy.
  For example, compare `1 - exp(-x)` with `-expm1(-x)` near zero to diagnose cancellation. This checks numerical stability, leaving the underlying model untested.
- Before declaring a counterexample from floating-point disagreement, verify the input constraints and rule out relevant numerical errors, for example by exact substitution or error bounds.

## Make the check repeatable

For a short calculation include runnable code, how to run it, inputs, material environment details, precision, observed values and the reason for the tolerance.
For randomized checks record the generator and seed and keep the actual failing input. Distinguish observed output from predicted output or unexecuted code.

If the response alone would make reproduction difficult, confirm the destination and authority to write there, using any existing instructions. Save a standalone script separately from research inputs and outputs, run it when authorized and report the invocation and result.
For a read-only request keep the check in the response. If saving or execution is pending, provide what can be reproduced so far and identify the remaining gap.
