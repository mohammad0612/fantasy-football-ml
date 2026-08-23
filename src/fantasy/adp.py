"""ADP is intentionally a separate market layer, not a model input."""

def enrich_with_adp(*args, **kwargs):
    raise NotImplementedError("ADP is not part of the frozen core reproduction pipeline; use ECR for the valuation blend")
