# Finding: Ternary Weights Enable Parity Computation Impossible for Binary

Date: December 5, 2026

Hypothesis: Two-layer perceptrons with strictly non-negative binary weights 
({0,1}) and step() activation can compute XOR parity function.

Experiment: Exhaustive search over all possible weight configurations for 
architecture (3,2)+(3,1):
- Hidden layer: 2 neurons × 3 weights (bias + x1 + x2) = 6 bits
- Output layer: 3 weights (bias + h1 + h2) = 3 bits  
- Total search space: 2^9 = 512 configurations

Result: ZERO solutions found.

Control experiment: Same architecture with ternary weights {-1, 0, +1}:
- Search space: 3^9 = 19,683 configurations
- Solutions found: 16 valid weight assignments

Analysis:

The failure is not due to insufficient network size or search depth. It stems 
from a fundamental algebraic property: step() activation with non-negative 
weights produces monotonically increasing outputs as inputs increase. XOR 
requires NON-MONOTONIC behavior (output decreases when both inputs are high). 

Ternary weights allow negative contributions (w=-1) that create the necessary 
non-monotonic response surfaces. Without them, no combination of positive 
weights can produce XOR's characteristic pattern.

This extends Minsky & Papert (1969)'s impossibility result from single-layer 
perceptrons to ALL two-layer perceptrons with non-negative weights.

Conclusion:

Signed representations (ternary {-1,0,+1} or bipolar {-1,+1}) are NECESSARY 
for computing parity-class functions in feedforward networks with hard threshold 
activations. Non-negative binary weights, despite being simpler hardware-wise, 
are expressively inadequate for basic Boolean logic beyond linear separability.

Recommendation for Article: Include as Section 7 "Expressiveness Comparison":
- Table showing 0 binary solutions vs 16 ternary solutions for XOR
- Discussion of monotonicity argument
- Implications for hardware design: ternary arithmetic units justified by 
  expressive completeness, not just energy efficiency
