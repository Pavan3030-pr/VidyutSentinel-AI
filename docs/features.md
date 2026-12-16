# Feature contract

Loading ratio = peak kVA / rated kVA. Overload excess = max(0, ratio - 1). Missing values remain null with explicit indicator. Peer median delta uses same-rated observed assets, minimum three observations (provisional engineering choice). Peer statistics are snapshot-relative, not a fitted historical model; do not use future snapshots or held-out labels. Pipeline requires an explicit cutoff and validated canonical inputs. No feature is a calibrated failure probability. Actual organizer field mapping remains pending.
