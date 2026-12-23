# Analytical Checks

## Match the quantities

Compare definitions before comparing final expressions. Write the conversion explicitly and substitute it into a defining equation.
For an indexed pair, track both members and the direction of the difference. For a transform, pair the kernel sign with its inverse and normalization.
For an average, identify the measure, conditioning and whether normalization happens before or after averaging.
If the cited version or its conventions are unavailable, give the result in the known convention and leave the source match open.

For example, define `F[f] = ∫ₐᵇ f(x) exp(-ikx) dx` for a continuously differentiable function on a finite interval. Integration by parts gives
`F[f'] = f(b) exp(-ikb) - f(a) exp(-ika) + ik F[f]`.
Evaluate the endpoint difference. Periodicity of `f` alone need not cancel it if the phases differ. On the real line, check convergence and the boundary limits separately.
Changing the kernel to `exp(+ikx)` reverses the sign of the bulk term. A sign comparison alone cannot distinguish these conventions.

## Check the decisive step

- Keep discarded terms until the condition that removes them is clear. Test a claimed cancellation with the term retained.
- Check the domain before division, logarithms, square roots or inversion. Revisit excluded cases in the original equation.
- For limits through an integral, expectation or infinite sum, justify the interchange under the actual hypotheses. If only a formal expansion is available, label it as such.
- Compare asymptotic terms in the same variable, normalization and limiting regime. Track the first omitted order or explain what controls the error. Check whether a second parameter can invalidate the ordering.

For example, for fixed positive `a` and lag `h → 0+`,
`(1 - exp(-a h))/h = a - a² h/2 + O(a³ h²)`.
The leading term approximates the finite-lag rate when `a h` is small. Taking `a = 1/h` keeps the relative discrepancy finite even as the lag vanishes.

## Seek a discriminating check

Try substitution into the governing equation **and** the required initial or boundary data. Satisfying the differential equation alone may leave a family of solutions.
For a balance, derive the total before decomposing it and track the flux orientation. For a claimed symmetry, transform the inputs and predict the change from the definition.

For example, let `Aᵢⱼ = ∂ⱼuᵢ` and `E = u·u/2` for a real velocity field.
Differentiation gives `∂ⱼE = Σᵢ uᵢ Aᵢⱼ`, so the column gradient is `Aᵀu`.
For the incompressible shear `u(x,y) = (y,0)`, differentiating `y²/2` gives `(0,y)`, whereas `Au = (0,0)`.
Testing only symmetric gradients or contracting both candidates with `u` would hide this transpose error.

Keep a counterexample inside the claimed domain, including any constraints such as incompressibility, positivity or independence.
Explain why it defeats the stated quantifier and which narrower statement survives.
An unjustified transformation alone leaves the result unresolved if another argument could still establish it.
