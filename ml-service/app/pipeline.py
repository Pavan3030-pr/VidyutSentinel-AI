"""Local orchestration; caller supplies explicit observation cutoff."""
from .ingestion import ingest
from .audit import audit_assets
from .features import build_features

def run_pipeline(master_path, loading_path, cutoff):
    assets, counts = ingest(master_path, loading_path, cutoff)
    return {"cutoff":cutoff.isoformat(), "audit":audit_assets(assets,counts),
            "features":build_features(assets)}
