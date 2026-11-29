# Evidence-score comparison architecture

```mermaid
flowchart LR
  T[TRAIN only: 70 patches / 17 groups<br/>Frozen support summaries] --> P[Pair attenuation: S'=S times 1-CG]
  O[Saved original adaptive S<br/>unchanged baseline and masks] --> P
  O --> R[Retrospective attenuation<br/>explicit recovery and bare-soil persistence]
  F[2025/26 follow-up<br/>retrospective only] --> R
  T --> Q[Count reliability<br/>insufficient effective support: abstain]
  P --> E[Compare saved aggregates<br/>full matched support]
  R --> E
  Q --> C[Reduced common-support comparison<br/>retain coverage-loss accounting]
  E --> G[Independent evidence gates unresolved]
  C --> G
  G --> N[Accuracy and mining-river association undefined<br/>exploratory: NOT PROMOTED]
```

This is an editable conceptual diagram, not new inference. Pair-only scores have no follow-up influence. Crop context and temporal fluctuation do not establish agricultural labels; support counts do not establish calibrated reliability. No experimental thresholds or weights are changed.
