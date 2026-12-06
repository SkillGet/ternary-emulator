# Finding (Corrected): Scalability of Native Ternary Perceptrons - Empirical Observations

Date: December 6, 2026
Supersedes: scalability_limit.md (stage39). Prior wording claimed a proven
boundary; corrected to scoped observations.

## Measured results (this repository)

| Task      | Method              | Hidden N | Outcome                          |
|-----------|---------------------|----------|----------------------------------|
| XOR (n=2) | exhaustive          | 2        | 16 solutions; emulator 4/4       |
| parity-3  | exhaustive (output) | 6        | solution found; emulator 8/8     |
| parity-3  | STE (fixed)         | 6        | 1/3 seeds reach 100%             |
| parity-4  | random exhaustive   | 8, 12    | no solution (100/50 configs)     |
| parity-4  | STE (fixed)         | 8, 12    | best 88% (14/16)                 |
| parity-4  | STE (fixed)         | 16       | 0/6 seeds 100%; all plateau 88%  |

## What this DOES show

Within our weight alphabet {-1,0,+1}, sign activation, and our optimizers
(random output-layer search; STE with momentum + latent clip), parity-4 was not
solved in the tested budgets, while parity-2 and parity-3 were.

## What this DOES NOT show

It does NOT prove a capacity lower bound or a fundamental scalability limit.
Constructive depth-2 threshold solutions for parity-n exist in the literature
(using larger integer weights and/or more units). Our restriction to ternary
weights and our specific optimizers is the limiting factor, not a theorem.

## Minimality note

A 6-hidden-neuron solution for parity-3 EXISTS (found by search and by STE).
Minimality (that 4 or 5 neurons cannot work) is NOT proven; random search over a
tiny fraction of the configuration space is not evidence of impossibility.

## Corrected claim for article

"We empirically characterize training difficulty of native ternary perceptrons
on parity tasks: n<=3 solved by exhaustive search and by corrected STE; n=4
plateaued at 88% under STE (N up to 16) and was not found by random search.
These are observations about our procedures, not theoretical bounds."
