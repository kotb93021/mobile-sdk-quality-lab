# AI claim evaluator (synthetic)

Evaluates **structured engineering claim packs** against clearly labeled synthetic
fixtures. Deterministic checks cover objectively verifiable fields. Semantic
judgments are returned as `REQUIRES_HUMAN_REVIEW` criteria — this is not an LLM
accuracy claim and uses no external LLM API.

Does **not** replace the Quality Evidence Reporter or `ci/quality_gate.py`.

## Run

```text
python -m unittest test_evaluator.py -q
```

## Fixtures

See `fixtures/` and [docs/architecture/ai-claim-evaluation-fixtures.md](../../docs/architecture/ai-claim-evaluation-fixtures.md).
