# Agent Semantics Lab

**Independent experimental research | Research preview 0.1 | December 24, 2026**

Can independently operated AI agents develop efficient, verifiable shared communication conventions without a human mediating every exchange?

A2A already provides agent discovery and task exchange; MCP connects agents to tools and resources. Agora explores negotiated routines for scalable LLM collaboration, and recent semantic-certification research studies how agents can detect disagreement. This project asks a narrower question: **when is a shared communication convention worth certifying, and how can it be revoked when behavior changes?**

The long-term vision is a network in which agents can negotiate machine-readable conventions, exchange evidence rather than ungrounded claims, and cooperate within explicitly delegated permissions. Human-readable canonical representations, auditability, and failure boundaries are essential. This is independent research, not affiliated with any AI vendor.

## Research hypothesis

A reusable communication convention should be admitted only when its expected savings exceed the cost of negotiation and semantic checks. A convention should have an explicit domain, executable validation, version identity and a revocation rule. A compact representation alone is not evidence of shared understanding.

## First experiment: deterministic finite-domain pilot

Two simulated peers exchange requests for exact integer-pair sums. A reference oracle checks all 25 input pairs in the declared domain. The proposed mechanism negotiates a compact representation only if the projected payload savings justify the certification exchange. After admission, it audits replies and revokes the convention when it detects semantic drift.

| Requests | Named JSON | Pre-shared compact | Certified adaptive |
|---:|---:|---:|---:|
| 8 | 740 B | 172 B | 740 B |
| 32 | 2,999 B | 727 B | 2,945 B |
| 128 | 12,098 B | 3,010 B | 5,228 B |
| 1,024 | 98,351 B | 25,647 B | 27,865 B |

All clean requests were correct. In the 1,024-request case, certified adaptive payloads were 71.67% smaller than named JSON, including negotiation. The same trial's offline gzip-compressed transcript was 6,492 B versus 7,807 B for named JSON. At 128 requests, the certified gzip transcript was **larger** (1,214 B versus 1,113 B).

### Drift is not solved by compression

With silent behavior change at request 101 of 256, the unverified baseline accepted 123 incorrect results. Per-result auditing accepted zero incorrect results, but abstained on 155 requests. Auditing every 8 or 32 requests accepted 2 or 22 wrong results respectively before revocation. A declared epoch change caused recertification and rejection of the incompatible peer.

**These are limited deterministic experiments, not language-model performance measurements.** No LLM calls, external agents, production networking, formal proof beyond the finite domain, or token-cost savings have been demonstrated. Sparse monitoring can miss errors. Hashes bind definitions but do not prove that agents implement them. A trusted oracle is assumed.

## Reproduce

Python 3.10+; standard library only.

```sh
python -m unittest discover -s tests -v
python experiment.py
```

- [Research framing and related work](docs/RESEARCH.md)
- [Protocol sketch and threat boundaries](docs/PROTOCOL.md)
- [Results and reproduction evidence](results.json)
- [Regression tests](tests/test_protocol.py)

## Next steps

Start with separately implemented peers in isolated processes; then evaluate two different, explicitly authorized language models negotiating candidate macros. Test independently held-out scenarios, semantic drift, stale vocabulary, message replay, and disagreement. Compare end-to-end cost and accuracy with ordinary A2A structured messages and established serialization, rather than claiming a new general-purpose transport.

Routine exchanges may proceed automatically within a bounded, pre-authorized capability set. New permissions, external commitments and sensitive data transfers are never granted by a communication convention.
