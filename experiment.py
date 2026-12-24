"""Compare canonical, pre-shared compact, and certified adaptive payloads."""
from __future__ import annotations
import gzip
import json
import random
from pathlib import Path
from protocol import *

SEED=20261224
def tasks(n):
    rng=random.Random(SEED)
    return [(i,rng.choice(VALUES),rng.choice(VALUES)) for i in range(n)]

def run(n, strategy, audit=1, drift=None, bug="none", epoch_change=False):
    if audit<=0: raise ValueError("audit must be positive")
    peer=Peer()
    trace=Transcript()
    offers=checks=audits=wrong=correct=abstained=revocations=0
    first_certified=False
    active=False
    revoked=False
    cert_cost,saving=threshold()
    if strategy=="certified" and n*saving > cert_cost:
        active,c=handshake(peer,trace)
        first_certified=active
        offers+=1;checks+=c
    elif strategy=="pre_shared_compact":
        active=True
    for i,a,b in tasks(n):
        if drift is not None and i==drift:
            peer.bug=bug
            if epoch_change:
                peer.epoch+=1
                if strategy=="certified" and active:
                    trace.send({"kind":"revoke","reason":"peer epoch changed"})
                    revocations+=1;active=False;revoked=True
                    active,c=handshake(peer,trace)
                    offers+=1;checks+=c
        if strategy=="certified" and revoked and not active:
            trace.send({"kind":"abstain","id":i,"reason":"peer certification invalid"})
            abstained+=1
            continue
        request=trace.send([1,1,i,a,b] if active else canonical_request(i,a,b))
        try:
            reply=trace.send(peer.dispatch(request,active))
            result=decode(reply,i,active)
        except ValueError:
            abstained+=1
            if strategy=="certified":
                if active:
                    trace.send({"kind":"revoke","reason":"invalid response"})
                    revocations+=1
                active=False;revoked=True
            continue
        if strategy=="certified" and i%audit==0:
            audits+=1
            if result!=oracle(a,b):
                trace.send({"kind":"revoke","reason":"audit mismatch"})
                active=False;revoked=True;revocations+=1;abstained+=1;continue
        if result==oracle(a,b):correct+=1
        else:wrong+=1
    assert correct+wrong+abstained==n
    return dict(n=n,strategy=strategy,audit_every=audit,certification_attempts=offers,
                certification_challenges=checks,online_oracle_checks=audits,
                correct_accepted=correct,wrong_accepted=wrong,abstained=abstained,
                revocations=revocations,initial_certified=first_certified,
                payload_bytes=trace.size,
                gzip_batch_bytes=len(gzip.compress(b"\n".join(trace.messages),mtime=0)))

def main():
    base=[]
    for n in [8,32,128,1024]:
        for strategy in ["canonical","pre_shared_compact","certified"]:
            base.append(run(n,strategy))
    drifts=[]
    for strategy,audit in [("canonical",1),("pre_shared_compact",1),("certified",1),("certified",8),("certified",32)]:
        for epoch_change in [False,True]:
            drifts.append(dict(announced_epoch_change=epoch_change,**run(256,strategy,audit,drift=101,bug="max",epoch_change=epoch_change)))
    outset=Transcript()
    accepted,checks=handshake(Peer("rare"),outset)
    assert not accepted
    results={"seed":SEED,"model_calls":0,"contract_digest":DIGEST,
             "certification_payload_bytes":threshold()[0],"forecast_bytes_saved_per_exchange":threshold()[1],
             "rare_fault_at_certification":{"accepted":accepted,"challenges":checks},
             "clean":base,"drift":drifts}
    Path("results.json").write_text(json.dumps(results,indent=2,sort_keys=True)+"\n")
    print(json.dumps(results,indent=2))
if __name__=="__main__": main()
