# Production recovery and release gates

Public hosting is synthetic-only. Never upload private utility inputs.

## Known recovery evidence
On December 19, 2026 a Git-source deployment reported READY but returned HTTP 404. Production was rolled back to dpl_Ca8PPatjPCDZwr5ippsnhSN7cbyT. A packaged replacement dpl_HbQ3HCwb5KhZRwLJPmDKtQckS3h7 was promoted; inspection, security and production audit workflows subsequently passed. This establishes a recovery path, not a measured recovery-time SLA.

## Release procedure
1. Run inspection, source security and dependency checks on the candidate commit.
2. Package the synthetic site using hosting/build.py. Do not deploy the unbuilt repository root.
3. Record the currently working deployment ID before promotion.
4. Deploy the packaged site and verify READY, public alias, and actual HTTP behavior.
5. Run hosting/production_audit.py and hosting/concurrent_audit.py against production.
6. If any acceptance check fails, roll back to the recorded known-good deployment and repeat the applicable previous-release smoke checks.
7. Preserve workflow evidence. Do not claim production capacity or field accuracy from synthetic tests.

Latest hardened candidate: dpl_6HQmfdsg1SynsMGfVvBwPYQ9Eg1F. Previous known-good release: dpl_HbQ3HCwb5KhZRwLJPmDKtQckS3h7.
