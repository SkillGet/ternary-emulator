# Finding (Corrected): Gradient Training DOES Work on Native Ternary Perceptrons

Date: December 6, 2026
Supersedes: ste_tgd_negative_result.md (stage36). The original negative result
was an IMPLEMENTATION ARTIFACT, not a property of ternary networks.

## Bugs found in the original trainer.py

1. Backprop ordering: the output layer was updated in-place BEFORE hidden-layer
   gradients were computed, so hidden gradients used the NEW output weights
   instead of the weights used in the forward pass.
2. Shadow/discrete desynchronization: discrete weights started as random trits
   but shadow weights started as uniform(-0.5, 0.5); the first rounding collapsed
   nearly all weights to 0, destroying the learning signal.

## Fix (STETrainerFixed)

- Initialize shadow weights as floats of the SAME discrete trits.
- Compute ALL gradients from the forward-pass (old) weights, then update shadows.
- Clip latent weights to [-1, 1] (as in BitNet) to prevent momentum runaway.
- Pure STE (d sign / d x = 1).

## Result

8/8 random seeds reach 100% accuracy on XOR within 400 epochs
(seed 0 converges at epoch 3). Learning is reliable, not fundamentally blocked.

## Corrected claim for article

"Straight-Through Estimation with synchronized latent weights and correct
backprop ordering trains native ternary perceptrons to solve XOR reliably
(8/8 seeds). Earlier reports of gradient failure on such architectures can be
attributed to implementation errors rather than inherent limitations."

## Lessons

Negative results must be validated against a correct reference implementation
before being claimed as fundamental. This correction strengthens the paper's
credibility.
