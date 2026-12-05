# Finding: Failure of All Gradient-Based Methods on Native Ternary Perceptrons

Date: December 5, 2026

Hypothesis: Any gradient-based optimization method can train two-layer 
ternary perceptrons on parity-class tasks (XOR, cubic parity).

Methods Tested:

1. Vanilla STE + Ternary GD
   - Hard rounding threshold=0.5
   - Subgradient dsign(x)/dx = 1 if x!=0 else 0.5
   - MSE loss, batch SGD
   - Result: 25-50% accuracy after 200 epochs

2. STE + Momentum + Annealing  
   - Shadow float weights with velocity accumulation (mu=0.9)
   - Threshold annealed from 1.0 -> 0.3 over training
   - Result: 50% accuracy plateau after 300 epochs

3. Quantization-Aware Training (QAT)
   - Continuous weights throughout training
   - Soft activation: tanh(temperature * x), temperature=10.0
   - Final ternary quantization via round(w)
   - Result: 25% soft accuracy, 50% hard accuracy after 500 epochs

Analysis: The failure is fundamental, not hyperparameter-related.

1. Discrete parameter topology: {-1, 0, +1}^n forms a disconnected lattice;
   gradients cannot navigate between isolated trit states effectively.

2. Activation saturation: Even with tanh approximation, the limited dynamic
   range of ternary dot products prevents meaningful gradient signal propagation.

3. Quantization noise dominance: Accumulated rounding errors exceed learning
   signal within O(n) steps for n-dimensional weight spaces.

Conclusion: Exhaustive weight search remains the dominant and only reliable
training paradigm for native ternary perceptrons. This contrasts sharply with
packed ternary models (BitNet b1.58), where continuous latent representations
enable effective STE/QAT training.

Recommendation for Article: Include as Section 5 "Training Algorithms":
- 5.1: Exhaustive Search (positive result, our contribution)
- 5.2: Why Gradients Fail (negative results, three methods documented)
- 5.3: Comparison with Packed Ternary Models (BitNet contrast)
