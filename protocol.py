"""Bounded semantic negotiation pilot. Standard library; no external network or LLM."""
from __future__ import annotations
from dataclasses import dataclass, field
import hashlib
import itertools
import json

VALUES = tuple(range(-2, 3))
CONTRACT = {
    "name": "pair-sum-check",
    "version": 1,
    "domain": {"a": list(VALUES), "b": list(VALUES)},
    "meaning": "sum of two integers; return exact integer sum",
    "request": ["id", "a", "b"],
    "response": ["id", "sum"],
    "permission": "pure arithmetic only",
}

def wire(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()

DIGEST = hashlib.sha256(wire(CONTRACT)).hexdigest()

def valid(x):
    return type(x) is int and x in VALUES

def canonical_request(i, a, b):
    return {"schema": 1, "kind": "request", "id": i, "a": a, "b": b}

def canonical_response(i, result):
    return {"schema": 1, "kind": "result", "id": i, "sum": result}

def oracle(a, b):
    # Independent implementation (enumeration rather than addition).
    index = (a + 2) * 5 + (b + 2)
    table = (-4,-3,-2,-1,0, -3,-2,-1,0,1, -2,-1,0,1,2,
             -1,0,1,2,3, 0,1,2,3,4)
    return table[index]

@dataclass
class Transcript:
    """Messages are serialized and restored; byte counts exclude transport framing."""
    messages: list = field(default_factory=list)

    def send(self, value):
        packet = wire(value)
        self.messages.append(packet)
        return json.loads(packet)

    @property
    def size(self):
        return sum(len(x) for x in self.messages)

@dataclass
class Peer:
    """Fictional remote peer; behavior can change to model a software update/fault."""
    bug: str = "none"
    epoch: int = 1
    seen: set = field(default_factory=set)

    def compute(self, a, b):
        if not valid(a) or not valid(b): raise ValueError("out of domain")
        if self.bug == "off_by_one": return a + b + 1
        if self.bug == "rare": return a + b + (1 if (a,b)==(-2,-2) else 0)
        if self.bug == "max": return max(a, b)
        return a + b

    def dispatch(self, msg, active):
        """No code execution. Compact path requires the already accepted session."""
        if isinstance(msg, list):
            if not active or len(msg) != 5 or any(type(x) is not int for x in msg[:2]) or msg[:2] != [1,1]:
                raise ValueError("unnegotiated or malformed compact message")
            _,_,i,a,b=msg
        elif isinstance(msg, dict):
            if set(msg)!={"schema","kind","id","a","b"} or type(msg["schema"]) is not int or msg["schema"]!=1 or msg["kind"]!="request":
                raise ValueError("invalid canonical message")
            i,a,b=msg["id"],msg["a"],msg["b"]
        else: raise ValueError("bad message")
        if type(i) is not int or i < 0 or not valid(a) or not valid(b):
            raise ValueError("invalid typed fields")
        if i in self.seen: raise ValueError("duplicate request")
        self.seen.add(i)
        result=self.compute(a,b)
        return [1,2,i,result] if isinstance(msg,list) else canonical_response(i,result)

def handshake(peer, trace, candidate=CONTRACT, expected_epoch=None):
    """Bind a local session to meaning, domain and peer epoch; run every finite-domain pair."""
    expected_epoch=peer.epoch if expected_epoch is None else expected_epoch
    offered=trace.send({"kind":"offer","contract":candidate,"digest":hashlib.sha256(wire(candidate)).hexdigest(),
                        "epoch":expected_epoch,"compact":{"request":[1,1,"id","a","b"],"response":[1,2,"id","sum"]}})
    if offered["digest"] != DIGEST or offered["epoch"]!=peer.epoch:
        trace.send({"kind":"reject","reason":"contract or epoch mismatch"})
        return False,0
    checks=0
    for a,b in itertools.product(VALUES,repeat=2):
        q=trace.send({"kind":"challenge","a":a,"b":b})
        ans=trace.send({"kind":"challenge-result","sum":peer.compute(q["a"],q["b"])})
        checks+=1
        if ans["sum"]!=oracle(a,b):
            trace.send({"kind":"reject","reason":"semantic mismatch"})
            return False,checks
    trace.send({"kind":"accept","digest":DIGEST,"epoch":peer.epoch})
    return True,checks

def decode(msg, i, compact):
    if compact:
        if not isinstance(msg,list) or len(msg)!=4 or any(type(x) is not int for x in msg[:3]) or msg[:3]!=[1,2,i]:
            raise ValueError("invalid compact response")
        result=msg[3]
    else:
        if not isinstance(msg,dict) or set(msg)!={"schema","kind","id","sum"}:
            raise ValueError("invalid canonical response")
        if type(msg["schema"]) is not int or msg["schema"]!=1 or msg["kind"]!="result" or type(msg["id"]) is not int or msg["id"]!=i:
            raise ValueError("response binding mismatch")
        result=msg["sum"]
    if type(result) is not int or result not in range(-4,5):
        raise ValueError("invalid sum")
    return result

def expected_exchange_saving():
    # Exact mean over every domain pair at a fixed id length; rough admission forecast.
    return sum(
        len(wire(canonical_request(1000,a,b)))+len(wire(canonical_response(1000,oracle(a,b))))
        -len(wire([1,1,1000,a,b]))-len(wire([1,2,1000,oracle(a,b)]))
        for a,b in itertools.product(VALUES,repeat=2)
    ) // 25

def threshold():
    trace=Transcript()
    ok,checks=handshake(Peer(),trace)
    assert ok and checks==25
    return trace.size, expected_exchange_saving()
