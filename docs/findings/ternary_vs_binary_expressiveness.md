# Finding (Corrected): Signed Weights Are the Key Factor for XOR, Not Ternary Alphabet

Date: December 6, 2026
Supersedes: ternary_vs_binary_expressiveness.md (stage40). Original framing overstated novelty.

## Experiments (exhaustive search, architecture (3,2)+(3,1), 9 weights incl. biases)

| Weight alphabet | Activation | Search space | Solutions | Density |
|-----------------|------------|--------------|-----------|---------|
| {0,1}           | step       | 512          | 0         | 0%      |
| {-1,+1}         | sign       | 512          | 16        | 3.13%   |
| {-1,0,+1}       | sign       | 19683        | 16        | 0.08%   |

## Interpretation

1. Non-negative {0,1} weights with step activation produce monotone input-output
   maps. XOR is non-monotone, hence impossible. This is a known property of
   monotone functions, NOT a new extension of Minsky-Papert (1969), which
   concerns single-layer linear separability.

2. Signed weights (bipolar OR ternary) both solve XOR with 2 hidden neurons.
   The ternary alphabet is NOT necessary for XOR expressiveness.

3. Solution density: bipolar 3.13% vs ternary 0.08% (~38x higher). For this task,
   search over bipolar weights is relatively more efficient.

4. Ternary advantages that remain valid: native zero weight (sparse/silent
   connections), balanced-ternary hardware alignment, log2(3)=1.585 bits of
   information per weight. These are engineering/hardware arguments, not
   expressiveness necessity claims.

## Corrected claim for article

"Non-negative binary weights cannot represent parity functions due to
monotonicity; signed discrete alphabets (bipolar and ternary) both can.
We quantify solution counts and densities across three weight alphabets,
with ternary inference verified on a native ternary emulator via DOT_PROD."

## Related claims requiring re-verification before preprint

- Gradient-method failure: suspected backprop ordering bug in trainer.py
  (output layer updated BEFORE hidden-layer gradients are computed).
  Negative result may be an implementation artifact. Re-test required.
- "Minimum 6 hidden neurons for parity-3": only existence of a 6-neuron
  solution shown; minimality NOT proven (random search, not exhaustive).
- "Scalability limit n<=3": observation about random search failure,
  NOT a proven capacity bound. Constructive solutions for parity-4
  exist in the literature.
