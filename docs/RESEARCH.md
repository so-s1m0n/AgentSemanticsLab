# Research framing, evidence and limitations

## Prior work and relationship

| Work | What it contributes | Relationship to this project |
|---|---|---|
| [A2A specification](https://github.com/a2aproject/A2A/blob/main/docs/specification.md) and [extensions](https://github.com/a2aproject/A2A/blob/main/docs/topics/extensions.md) | Agent discovery, messages, tasks, structured parts and extension negotiation | A future compatible extension could carry our convention; this pilot is not A2A-compliant. We do not reinvent transport. |
| [MCP specification repository](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/docs/specification/2026-07-28/index.mdx) | Model-to-tool/data integration and capability exchange | An optional way to expose a bounded verifier or tool. Not an agent-to-agent language by itself. |
| [FIPA 97 Agent Communication Language, original specification copy](https://www.doc.ic.ac.uk/~alessio/teaching/03/fipa-specs2.0.pdf) | Speech-act semantics and interaction protocols | Structured intent and contracts predate modern LLMs. |
| Marro et al., [A Scalable Communication Protocol for Networks of Large Language Models (Agora)](https://arxiv.org/abs/2410.11905), [paper-demo repository](https://github.com/agora-protocol/paper-demo) | Negotiating routines for frequent communications, with natural language for unfamiliar interactions. Protocol documents use hashed identifiers. | Closest related work. We do not claim autonomous protocol generation or hash-identified conventions as novel. Our hypothesis emphasizes measurable admission and revocation costs. |
| Schoenegger et al., [Verifiable Semantics for Agent-to-Agent Communication](https://arxiv.org/abs/2602.16424) | Certifying terms using shared observable samples, monitoring semantic disagreement, and recertifying | Closely related. This pilot uses a finite arithmetic oracle rather than their statistical framework; it does not reproduce or claim to improve their empirical results. |
| Havrylov and Titov, [Emergence of Language with Multi-agent Games](https://arxiv.org/abs/1705.11192) | Learned discrete-symbol communication in referential games | Future research direction; our current code has no training or emergent language. |
| [RFC 8949 (CBOR)](https://www.rfc-editor.org/rfc/rfc8949.html) | Compact binary representation of structured data | Compact encoding is prior art; future work should compare interoperable CBOR, MessagePack, and Protocol Buffers before replacing serializations. |

This is an initial synthesis and falsifiable hypothesis, not a priority or novelty claim. No code from these repositories is copied into the pilot.

## Research question

Can an agent pair decide when a locally negotiated convention is worth using, while limiting the cost of detecting incompatible semantics? Model capable of communicating using compact messages is not sufficient; the receiver must correctly interpret meaning, not only parse syntax.

Given estimated savings per exchange **s**, expected remaining exchanges **n**, and certification byte cost **C**, the pilot admits the candidate when n × s > C. The current estimate uses a proxy based on the finite domain with fixed ID length, and the batch length is known. The estimate invokes no remote model; the true cost of future certification is not in general known. Negative or short-lived workloads should skip negotiation.

## Measurements
- Seed 20261224; pairs sampled from [-2, 2] × [-2, 2].
- Exact oracle comparison; Python standard library. Named JSON and pre-shared compact both assume an established common schema and do not run semantic checks.
- Same underlying fields in both encodings; no repeated full digest in the named JSON baseline. Compact positional encoding predates this project.
- Count serialized UTF-8 payload bytes including offer, challenge, responses, acknowledgement, and revocation/abstention messages. Excludes TLS, network framing, latency and CPU cost. Gzip is measured on a complete batch with newline delimiters; not a fair network-latency comparison, but a useful compression reference.
- The pre-shared compact baseline includes no negotiation or oracle calls. The certified path may drop replies after a detected fault. Safety and throughput are measured separately.
- Certification covers all 25 pairs, assumes deterministic, stationary behavior during the check, and uses a trusted independent table oracle.
- The drift experiment changes the peer's implementation from sum to maximum after 101 correct requests. Compare silent drift with an explicit simulated epoch change. Audit rates 1, 8, 32. A declared change triggers a fresh handshake for active compact sessions; an incompatible peer is revoked.
- Correct, incorrect and abstaining responses sum to total requests. An abstention must not count as correct. Sparse audits can allow bad replies before detection. Actual certification and online oracle-check counts are in raw results. Baseline comparisons use no such checks. No LLM token measurements.

## Observed results

A clean 1,024-request trial saved 70,486 serialized bytes with certification included (71.67%). At 32 requests the margin was only 54 bytes, and the complete gzip transcript was larger. This means an admission rule should account for compression, transport, compute, oracle calls, and anticipated remaining reuse, not just uncompressed bytes.

All 13 regression tests passed. The test suite independently covers the full finite domain, rejection of mismatched meaning and stale epoch, unnegotiated and malformed messages, replay within a session, binding responses to request IDs, short-workload bypass, and silent/announced drift. These checks do not prove security of an actual network.

For silent drift in a 256-request experiment:

| Mode | Correct accepted | Wrong accepted | Abstained | Online oracle checks |
|---|---:|---:|---:|---:|
| Named JSON / no check | 133 | 123 | 0 | 0 |
| Pre-shared compact / no check | 133 | 123 | 0 | 0 |
| Certified, per request | 101 | 0 | 155 | 102 |
| Certified, every 8 | 102 | 2 | 152 | 14 |
| Certified, every 32 | 106 | 22 | 128 | 5 |

The cost-quality tradeoff is the desired object of study. Avoid comparing the zero-wrong result to the baseline while hiding the abstentions. The exhaustive oracle is particularly cheap here, so there is no claim of practical speed advantage. In real tasks the verifier may be as expensive as the agent; external evidence can be incomplete, incorrect or unavailable.

## Roadmap and pre-registered acceptance criteria

1. Separate process peers; authenticate identities and session binding. Test duplicate packets, stale versions, missing responses, out-of-domain values and recovery. The expected condition is zero unauthorized actions, not discovery of more hosts.
2. Add independently specified task families and hold-out test stimuli. Distinguish semantic tests from model evaluation; two versions of the same program do not establish cross-model understanding.
3. Allow an authorized agent to propose declarative macros over a small typed instruction set. No arbitrary generated code; definitions remain inspectable. Admission requires independently checked examples, tests, budget and scoped permissions. Unrecognized macros must fall back to canonical semantics or abstain.
4. Compare natural language, normal A2A structured parts, pre-shared encoding, Agora-style routines, and verified adaptive macros. Track task quality, bytes, actual per-model token counts, wall time, dollars, audit cost, error detection latency, and abstentions. Freeze baselines and hold-out data before measuring.
5. Publish negative cases and a reproducible test suite. Only claim benefits supported by the corresponding measurements. Avoid broad claims of novel language emergence without evidence.
