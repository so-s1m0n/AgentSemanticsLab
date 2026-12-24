# Proposed convention layer, v0.1 experimental

The intended design is a semantic extension over an authorized agent transport, not a competing transport protocol.

## Candidate lifecycle

```text
discover permitted peer
    -> offer canonical definition + domain + schema version
    -> exchange independent challenges and responses
    -> accept if checks pass; otherwise decline
    -> use compact representation within that session and version
    -> audit results against separately trusted evidence
    -> invalidate / recertify on version change or mismatch
```

The initial implementation simulates these steps in memory. It does not open listening ports, access other agents or use credentials. Every serialized message is valid JSON, with a human-readable canonical form. A schema ID is a local mapping, not the global semantic identity. The offer binds the fixed definition using SHA-256; a hash is integrity evidence, not identity authentication or semantic correctness. No signatures, network authentication or independent peer-process isolation are implemented yet.

### Example

Canonical:
```json
{"a":2,"b":-1,"id":42,"kind":"request","schema":1}
{"id":42,"kind":"result","schema":1,"sum":1}
```
After certified admission, compact:
```json
[1,1,42,2,-1]
[1,2,42,1]
```

Schema 1; operation 1=request, 2=result. The concrete finite domain is two integers each from -2 to 2. The response gives their integer sum. An existing canonical representation and pre-installed dictionary are strong baselines; the research focus is negotiation/admission and invalidation rather than the positional list itself.

### Safety boundary

- A request may use only explicitly available, permitted operations. A new macro cannot confer new authority. Permit changes are managed by the owner, not agent-to-agent bargaining.
- The pilot's only effect is pure arithmetic. No generated arbitrary programs, shell operations, third-party messages, purchases, real data, or hidden channels are used.
- Challenges and acceptance are bounded and directly inspectable. In real deployments, isolate evidence and permissions, cap negotiation attempts and costs, authenticate identity and verify message binding, expiration, replay resistance and revocation independently of the model.
- An audit failure revokes the peer's current session. The pilot abstains rather than continuing silently or executing the same request with unverified semantics.
- Protocol version and epoch signals cannot be assumed honest. Per-result verification remains the strongest studied gate in this limited domain; sparse auditing demonstrates missed errors.
- Avoid assuming that typed input or compact language makes instructions trusted. Content received from a peer is data, not authority.
