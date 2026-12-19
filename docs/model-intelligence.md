# Model intelligence

The private history model uses distinct event days, age of latest event, time-decayed burden, activity counts in 30 and 90 days, and mean event weight. Isolation Forest supplies a bounded activity-gated adjustment, not a calibrated failure probability.

Historical replay compares recency, frequency, engineering and hybrid ranking using three 30-day windows and only earlier events to define eligible cohorts. Precision, recall and NDCG are reported at 5, 10, 20 and 50. Repeat notifications are proxy outcomes, not verified failures. Empty eligible folds are not evidence of accuracy.

Sensitivity scenarios vary the default 90-day half-life to 45 and 180 days, loading weight from 35% to 15% and 55%, and disable the anomaly bonus. Top-K overlap and Jaccard measure agreement, not correctness. Loading-weight scenarios are expected to have no effect when verified loading links are absent.

## Acceptance
Run the private Mac launcher after pulling main. Open Model intelligence, inspect eligible folds and all 20 sensitivity comparisons. Confirm 329 unique candidates, unknown scores remain null, all available metric values lie in [0,1], and no validation records were used for feature fitting. Record aggregate results only. Review the GitHub Inspection and Security workflows for the exact revision. Verified failure evaluation requires separately verified outcomes and the existing --evaluate workflow. Do not claim improvement until observed metrics support it.

## Challenger and promotion policy
A fixed 75% frequency / 25% hybrid rank blend is an exploratory challenger. All three scheduled windows are reported, including skipped windows with reasons. The observed leader uses mean NDCG@20 over eligible windows. No challenger is promoted on these same windows; independently verified outcomes are required. Identical loading sensitivity without linked loads is inactive evidence, not robustness. The existing hybrid remains an unvalidated screening ranking.
