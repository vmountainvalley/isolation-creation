#!/usr/bin/env python3
"""INTERNAL_AGENT_RUNTIME_PILOT: local evidence/admission ledger, not an executor."""
import argparse, copy, fcntl, hashlib, json, os, pathlib, re, stat, sys, tempfile
from contextlib import contextmanager

P=pathlib.Path
VERSION="INTERNAL_AGENT_RUNTIME_PILOT_R2"
ZERO="0"*64
MAX_JSON=65536
MAX_STORE=16_000_000
MAX_FILE=32_000_000
TAGS={"admission":1,"custody":2,"builder":3,"replayer":4,"closure":5,"context":6}
SHA=re.compile(r"[0-9a-f]{64}\Z")
GIT_OBJECT_ID=re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})\Z")
TOKEN=re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,95}\Z")
REL=re.compile(r"[A-Za-z0-9._-]+(?:/[A-Za-z0-9._-]+)*\Z")
class Hold(ValueError):pass
def need(ok,msg):
    if not ok:raise Hold(msg)
def sha(x):return type(x) is str and SHA.fullmatch(x) is not None
def tok(x):return type(x) is str and TOKEN.fullmatch(x) is not None
def integer(x):return type(x) is int and x>=0
def fields(x,keys):need(type(x) is dict and set(x)==set(keys.split()),"FIELDS")
def wire(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode("ascii")
def digest(x):return hashlib.sha256(x).hexdigest()
def objsha(x):return digest(wire(x))
def strict(raw,bound=MAX_JSON):
    need(type(raw) is bytes and 0<len(raw)<=bound,"JSON_BOUND")
    def pairs(a):
        d={}
        for k,v in a:
            need(k not in d,"DUPLICATE_KEY");d[k]=v
        return d
    def nonint(_):raise Hold("NONINTEGER")
    return json.loads(raw.decode("utf-8","strict"),object_pairs_hook=pairs,parse_float=nonint,parse_constant=nonint)
def context(c):
    fields(c,"repo branch base_sha artifact_sha verifier_version epoch")
    pathrel(c["repo"]);pathrel(c["branch"]);need(tok(c["verifier_version"]),"CONTEXT_TOKEN")
    need(type(c["base_sha"]) is str and GIT_OBJECT_ID.fullmatch(c["base_sha"]) is not None and sha(c["artifact_sha"]) and integer(c["epoch"]),"CONTEXT_PIN")
    return c
def frame(tag,c,body):
    need(tag in TAGS,"DOMAIN")
    payload=wire({"context":context(c),"body":body})
    need(len(payload)<=MAX_JSON,"FRAME_BOUND");strict(payload)
    return b"PW1"+bytes([TAGS[tag]])+len(payload).to_bytes(4,"big")+payload
def decode(tag,raw):
    need(type(raw) is bytes and tag in TAGS and 8<=len(raw)<=MAX_JSON+8,"FRAME_BOUND")
    need(raw[:4]==b"PW1"+bytes([TAGS[tag]]),"DOMAIN_MISMATCH")
    need(int.from_bytes(raw[4:8],"big")==len(raw)-8,"FRAME_LENGTH")
    v=strict(raw[8:])
    fields(v,"context body")
    need(frame(tag,v["context"],v["body"])==raw,"NONCANONICAL")
    return v
def rawframe(tag,c,body):return frame(tag,c,body).hex()
def pathrel(x):
    need(type(x) is str and 0<len(x)<=512 and REL.fullmatch(x) is not None and all(y not in (".","..") for y in x.split("/")),"ARTIFACT_PATH")
    return x
def stmeta(s):return (s.st_dev,s.st_ino,s.st_uid,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def regular(s,limit):
    need(stat.S_ISREG(s.st_mode) and s.st_uid==os.getuid() and s.st_nlink==1 and not s.st_mode&0o022 and 0<s.st_size<=limit,"FILE_METADATA")
def safe_root(root):
    p=P(root);need(p.is_absolute() and p.resolve(strict=True)==p,"ROOT_PATH")
    s=p.lstat();need(stat.S_ISDIR(s.st_mode) and s.st_uid==os.getuid() and not s.st_mode&0o022,"ROOT_OWNERSHIP")
    return p
def read_artifact(root,rel,limit=MAX_FILE):
    p=safe_root(root);parts=pathrel(rel).split("/")
    opened=[]
    try:
        fd=os.open(p,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC);opened.append(fd)
        for n in parts[:-1]:
            fd=os.open(n,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC,dir_fd=fd);opened.append(fd)
            s=os.fstat(fd);need(s.st_uid==os.getuid() and not s.st_mode&0o022,"ARTIFACT_DIR")
        leaf=parts[-1];before=os.stat(leaf,dir_fd=fd,follow_symlinks=False);regular(before,limit)
        f=os.open(leaf,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC,dir_fd=fd);opened.append(f)
        need(stmeta(os.fstat(f))==stmeta(before),"FILE_REPLACED")
        result=bytearray()
        while len(result)<=limit:
            block=os.read(f,min(65536,limit+1-len(result)))
            if not block:break
            result.extend(block)
        need(len(result)==before.st_size and stmeta(os.fstat(f))==stmeta(before) and stmeta(os.stat(leaf,dir_fd=fd,follow_symlinks=False))==stmeta(before),"FILE_CHANGED")
        return bytes(result)
    finally:
        for fd in reversed(opened):os.close(fd)
def validate_config(c):
    fields(c,"scope owner coordinator approval_sha artifact_root context budget verifiers checker_sha")
    need(tok(c["scope"]) and tok(c["owner"]) and tok(c["coordinator"]) and sha(c["approval_sha"]) and sha(c["checker_sha"]),"OWNER_APPROVAL")
    need(type(c["budget"]) is int and 1<=c["budget"]<=100,"BUDGET")
    need(type(c["verifiers"]) is list and 1<=len(c["verifiers"])<=7 and all(tok(v) for v in c["verifiers"]) and len(set(c["verifiers"]))==len(c["verifiers"]),"VERIFIER_ALLOWLIST")
    need(c["coordinator"] not in c["verifiers"],"INDEPENDENCE_LABEL")
    safe_root(c["artifact_root"]);context(c["context"])
    return c
def auth(s,a,actor=None):
    fields(a,"issuer actor approval_sha")
    need(a["issuer"]==s["config"]["coordinator"] and a["approval_sha"]==s["config"]["approval_sha"] and tok(a["actor"]),"EXTERNAL_ATTESTATION")
    if actor is not None:need(a["actor"]==actor,"ACTOR_BINDING")
def context_sha(s):return objsha(s["context"])
def initial(c):
    return {"config":c,"context":c["context"],"used":0,"tasks":{},"keys":{},"streak":{},"custody":{},"custody_history":{},"lane_head":{},"conflicts":[],"pending":None}
def store_path(root):
    p=safe_root(root);need(stat.S_IMODE(p.lstat().st_mode)==0o700,"STORE_PRIVATE")
    return p
@contextmanager
def locked(root):
    p=store_path(root);f=p/"LOCK"
    fd=os.open(f,os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW|os.O_CLOEXEC,0o600)
    try:
        st=os.fstat(fd);need(stat.S_ISREG(st.st_mode) and st.st_uid==os.getuid() and st.st_nlink==1 and stat.S_IMODE(st.st_mode)==0o600,"LOCK_FILE")
        try:fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:raise Hold("LOCK_BUSY")
        need(stmeta(f.lstat())==stmeta(st),"LOCK_REPLACED")
        yield p
    finally:os.close(fd)
def read_store(p):
    path=p/"journal.json";raw=read_artifact(str(p),"journal.json",MAX_STORE)
    j=strict(raw,MAX_STORE);need(wire(j)==raw,"JOURNAL_NONCANONICAL")
    fields(j,"version rows")
    need(j["version"]==VERSION and type(j["rows"]) is list and 0<len(j["rows"])<=401,"JOURNAL_VERSION_BOUND")
    prev=ZERO
    for i,row in enumerate(j["rows"]):
        fields(row,"seq prev event state hash")
        need(type(row["seq"]) is int and row["seq"]==i and row["prev"]==prev and sha(row["hash"]),"JOURNAL_CHAIN")
        core={k:row[k] for k in ("seq","prev","event","state")}
        need(row["hash"]==objsha(core),"JOURNAL_HASH");prev=row["hash"]
    return j,copy.deepcopy(j["rows"][-1]["state"]),prev
def save(p,j):
    raw=wire(j);need(len(raw)<=MAX_STORE,"JOURNAL_BOUND")
    fd,name=tempfile.mkstemp(prefix=".journal-",dir=p)
    try:
        os.fchmod(fd,0o600)
        with os.fdopen(fd,"wb") as f:
            f.write(raw);f.flush();os.fsync(f.fileno())
        os.replace(name,p/"journal.json")
        df=os.open(p,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        try:os.fsync(df)
        finally:os.close(df)
        need(read_artifact(str(p),"journal.json",MAX_STORE)==raw,"JOURNAL_READBACK")
    finally:
        if os.path.exists(name):os.unlink(name)
def append(p,j,s,event):
    prev=j["rows"][-1]["hash"] if j["rows"] else ZERO
    core={"seq":len(j["rows"]),"prev":prev,"event":event,"state":copy.deepcopy(s)}
    row=dict(core,hash=objsha(core));j["rows"].append(row);save(p,j);return row["hash"]
def admitted_tasks(s):return [v for v in s["tasks"].values() if v["state"] in ("ACTIVE","CANDIDATE","HOLD_UNKNOWN")]
def task(s,d):
    need(tok(d["id"]) and d["id"] in s["tasks"],"TASK_UNKNOWN")
    t=s["tasks"][d["id"]]
    need(d["context_sha"]==context_sha(s)==t["context_sha"],"STALE_CONTEXT")
    return t
def release(s,t):
    k=t["artifact"]
    need(s["custody"].get(k,{}).get("task")==t["id"],"CUSTODY_LOST")
    del s["custody"][k]
def nonprogress(s,t):
    k=t["streak_key"];s["streak"][k]=s["streak"].get(k,0)+1
    t["state"]="STOPPED_BLOCKED" if s["streak"][k]>=2 else "NO_PROGRESS"
    release(s,t)
    return t["state"]
def admission(s,d,prior_anchor):
    fields(d,"id context_sha artifact lane writer view lineage approach protected attestation")
    auth(s,d["attestation"],s["config"]["coordinator"])
    need(all(tok(d[k]) for k in ("id","lane","writer","approach")) and integer(d["view"]) and sha(d["lineage"]) and type(d["protected"]) is bool,"ADMISSION_DOMAIN")
    k=pathrel(d["artifact"])
    need(d["context_sha"]==context_sha(s),"STALE_CONTEXT")
    if d["protected"]:return "NEEDS_HUMAN"
    akey=objsha({"context":d["context_sha"],"artifact":k,"lane":d["lane"],"approach":d["approach"]})
    skey=objsha({"scope":s["config"]["scope"],"artifact":k,"lane":d["lane"]})
    custody={"lane":d["lane"],"owner":d["writer"],"base_sha":s["context"]["base_sha"],"view":d["view"],"anchor_sha":prior_anchor,"lineage":d["lineage"],"artifact":k,"task":d["id"]}
    raw=rawframe("custody",s["context"],custody)
    slot=objsha({"lane":d["lane"],"view":d["view"]})
    old=s["custody_history"].get(slot)
    if old:
        # The anchor changes per charged retry; exact logical self-repetition is
        # not a contradictory identity claim. Any changed binding is a raw pair.
        same=all(old[x]==custody[x] for x in ("lane","owner","base_sha","view","lineage","artifact","task")) and old["context_sha"]==d["context_sha"]
        if not same:
            s["conflicts"].append({"first":old["raw"],"second":raw})
            return "HOLD_RAW_PAIR_CONFLICT"
        return "DUPLICATE_REJECTED"
    conflict=next((v for key,v in s["custody"].items() if key==k or v["lane"]==d["lane"]),None)
    if conflict:
        s["conflicts"].append({"first":conflict["raw"],"second":raw})
        return "HOLD_RAW_PAIR_CONFLICT"
    if d["id"] in s["tasks"] or akey in s["keys"]:return "DUPLICATE_REJECTED"
    if s["streak"].get(skey,0)>=2:return "STOPPED_BLOCKED"
    head=s["lane_head"].get(d["lane"])
    need((d["view"]==1 and d["lineage"]==ZERO) if head is None else (d["view"]==head["view"]+1 and d["lineage"]==digest(bytes.fromhex(head["raw"]))),"CUSTODY_LINEAGE")
    need(len(admitted_tasks(s))<7,"MAX_SEVEN")
    t={"id":d["id"],"context_sha":d["context_sha"],"artifact":k,"lane":d["lane"],"writer":d["writer"],"approach":d["approach"],"state":"ACTIVE","streak_key":skey,"acks":{},"candidate":None}
    record=dict(custody,raw=raw,context_sha=d["context_sha"])
    s["keys"][akey]=d["id"];s["tasks"][d["id"]]=t;s["custody"][k]=record;s["custody_history"][slot]=record;s["lane_head"][d["lane"]]=record
    return "ADMITTED"
def candidate(s,d):
    fields(d,"id context_sha artifact_sha attestation")
    t=task(s,d);auth(s,d["attestation"],t["writer"])
    need(t["state"]=="ACTIVE" and sha(d["artifact_sha"]),"CANDIDATE_STATE")
    actual=digest(read_artifact(s["config"]["artifact_root"],t["artifact"]))
    need(actual==d["artifact_sha"],"ARTIFACT_HASH")
    c=dict(s["context"],artifact_sha=actual)
    t["candidate"]={"context":c,"context_sha":objsha(c),"artifact_sha":actual,"occurrence_id":objsha({"id":t["id"],"context":c,"artifact":t["artifact"]})}
    t["state"]="CANDIDATE"
    return "PROPOSED_UNKNOWN"
def check_current_artifact(s,t):
    need(t["candidate"] is not None and digest(read_artifact(s["config"]["artifact_root"],t["artifact"]))==t["candidate"]["artifact_sha"],"ARTIFACT_CHANGED")
def ack(s,d):
    fields(d,"id context_sha role receipt receipt_sha attestation")
    t=task(s,d);need(t["state"] in ("CANDIDATE","FINAL_PASS","FINAL_MISMATCH","HOLD_UNKNOWN") and d["role"] in ("builder","replayer") and sha(d["receipt_sha"]),"ACK_STATE")
    auth(s,d["attestation"]);actor=d["attestation"]["actor"];role=d["role"]
    need((actor==t["writer"]) if role=="builder" else (actor in s["config"]["verifiers"] and actor!=t["writer"]),"INDEPENDENT_ROLE")
    rel=pathrel(d["receipt"]);need(rel!=t["artifact"],"RECEIPT_DISTINCT")
    raw=read_artifact(s["config"]["artifact_root"],rel,MAX_JSON+8);need(digest(raw)==d["receipt_sha"],"RECEIPT_HASH")
    obj=decode(role,raw);b=obj["body"];fields(b,"actor occurrence_id artifact_sha checker_sha outcome evidence_path evidence_sha")
    c=t["candidate"];need(obj["context"]==c["context"] and b["occurrence_id"]==c["occurrence_id"] and b["artifact_sha"]==c["artifact_sha"] and b["actor"]==actor and b["checker_sha"]==s["config"]["checker_sha"],"ACK_BINDING")
    need(b["outcome"] in ("PASS","MISMATCH","UNKNOWN"),"ACK_OUTCOME")
    evidence=pathrel(b["evidence_path"])
    need(sha(b["evidence_sha"]) and evidence not in (rel,t["artifact"]),"EVIDENCE_DISTINCT_OR_PIN")
    need(digest(read_artifact(s["config"]["artifact_root"],evidence))==b["evidence_sha"],"EVIDENCE_HASH")
    for old_role,old in t["acks"].items():
        if old_role!=role:
            need(evidence not in (old["path"],old["evidence_path"]) and rel not in (old["path"],old["evidence_path"]),"EVIDENCE_ROLE_DISTINCT")
    check_current_artifact(s,t)
    row={"sha":d["receipt_sha"],"path":rel,"actor":actor,"outcome":b["outcome"],"evidence_path":evidence,"evidence_sha":b["evidence_sha"]}
    if role in t["acks"]:
        need(t["acks"][role]==row,"ACK_CONFLICT")
        return "ACK_DUPLICATE_IDEMPOTENT"
    need(t["state"]=="CANDIDATE","ACK_TERMINAL");t["acks"][role]=row
    if b["outcome"]=="UNKNOWN":t["state"]="HOLD_UNKNOWN";return "HOLD_UNKNOWN"
    return "ACKNOWLEDGED_UNKNOWN"
def seal(s,d):
    fields(d,"id context_sha receipt receipt_sha attestation")
    t=task(s,d);auth(s,d["attestation"],s["config"]["coordinator"])
    need(t["state"]=="CANDIDATE" and set(t["acks"])=={"builder","replayer"} and sha(d["receipt_sha"]),"CLOSURE_PREMATURE")
    check_current_artifact(s,t)
    c=t["candidate"];ackrows=list(t["acks"].values())
    need(ackrows[0]["actor"]!=ackrows[1]["actor"] and ackrows[0]["path"]!=ackrows[1]["path"],"INDEPENDENCE_LABEL")
    for row in ackrows:
        need(digest(read_artifact(s["config"]["artifact_root"],row["path"],MAX_JSON+8))==row["sha"],"ACK_CHANGED")
        need(digest(read_artifact(s["config"]["artifact_root"],row["evidence_path"]))==row["evidence_sha"],"EVIDENCE_CHANGED")
    rel=pathrel(d["receipt"]);need(rel not in [t["artifact"]]+[path for row in ackrows for path in (row["path"],row["evidence_path"])],"CLOSURE_DISTINCT")
    raw=read_artifact(s["config"]["artifact_root"],rel,MAX_JSON+8);need(digest(raw)==d["receipt_sha"],"CLOSURE_HASH")
    obj=decode("closure",raw);b=obj["body"];fields(b,"occurrence_id artifact_sha evidence_sha")
    need(obj["context"]==c["context"] and b["occurrence_id"]==c["occurrence_id"] and b["artifact_sha"]==c["artifact_sha"] and b["evidence_sha"]==sorted(row["sha"] for row in ackrows),"CLOSURE_SCOPE")
    result="FINAL_PASS" if all(row["outcome"]=="PASS" for row in ackrows) else "FINAL_MISMATCH"
    t["seal_sha"]=d["receipt_sha"];t["state"]=result
    if result=="FINAL_PASS":s["streak"][t["streak_key"]]=0;release(s,t)
    else:t["nonprogress_status"]=nonprogress(s,t);t["state"]=result
    return result
def execute(s,op,d,prior):
    if op=="admit":return admission(s,d,prior)
    if op=="candidate":return candidate(s,d)
    if op=="ack":return ack(s,d)
    if op=="seal":return seal(s,d)
    if op=="report":
        fields(d,"id context_sha outcome attestation")
        t=task(s,d);auth(s,d["attestation"],s["config"]["coordinator"])
        need(t["state"] in ("ACTIVE","CANDIDATE") and d["outcome"] in ("NO_PROGRESS","UNKNOWN"),"REPORT_STATE")
        if d["outcome"]=="UNKNOWN":t["state"]="HOLD_UNKNOWN";return "HOLD_UNKNOWN"
        return nonprogress(s,t)
    if op=="rotate":
        fields(d,"context_sha context attestation")
        auth(s,d["attestation"],s["config"]["coordinator"])
        need(d["context_sha"]==context_sha(s) and not admitted_tasks(s),"ROTATE_STALE_OR_ACTIVE")
        c=context(d["context"]);need(c["epoch"]>s["context"]["epoch"],"STALE_EPOCH")
        s["context"]=c
        return "CONTEXT_ROTATED"
    raise Hold("UNKNOWN_OPERATION")
def mutate(p,j,s,prior,op,d):
    need(s["pending"] is None,"UNRESOLVED_PENDING")
    # Only logical proposals and context transitions consume proposal budget;
    # receipt recording is allowed after exhaustion to reconcile owned tasks.
    charged=op in ("admit","rotate")
    if charged:
        need(s["used"]<s["config"]["budget"],"BUDGET_EXHAUSTED")
        s["used"]+=1;s["pending"]={"op":op,"input_sha":objsha(d),"prior_anchor":prior}
        append(p,j,s,{"kind":"CHARGE","op":op,"input_sha":objsha(d)})
    try:
        nxt=copy.deepcopy(s);status=execute(nxt,op,d,prior)
    except (Hold,OSError,ValueError,KeyError,TypeError) as e:
        nxt=copy.deepcopy(s);status="HOLD_"+str(e) if isinstance(e,Hold) else "HOLD_INPUT_OR_IO"
    nxt["pending"]=None
    anchor=append(p,j,nxt,{"kind":"RESULT","op":op,"status":status,"input_sha":objsha(d)})
    return status,anchor,nxt
def run_cli(argv=None):
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("store");a.add_argument("op",choices=("init","status","admit","candidate","ack","seal","report","rotate","frame"))
    a.add_argument("--anchor");a.add_argument("--json");a.add_argument("--domain",choices=tuple(TAGS))
    args=a.parse_args(argv)
    try:
        d=strict(args.json.encode("utf-8")) if args.json is not None else None
        if args.op=="frame":
            # Pure encoding only, no store mutation or authority.
            fields(d,"context body");need(args.domain is not None,"DOMAIN")
            print(frame(args.domain,d["context"],d["body"]).hex());return 0
        if args.op=="init":
            need(args.anchor is None and d is not None,"INIT_FIELDS")
            c=validate_config(d)
            p=P(args.store);need(p.is_absolute() and p.parent.resolve()==p.parent,"STORE_PARENT")
            ar=P(c["artifact_root"]);need(p!=ar and p not in ar.parents and ar not in p.parents,"STORE_ARTIFACT_SEPARATION")
            p.mkdir(mode=0o700)
            with locked(p):
                j={"version":VERSION,"rows":[]};s=initial(c)
                anchor=append(p,j,s,{"kind":"INIT"})
            print(wire({"status":"INITIALIZED","anchor":anchor,"context_sha":context_sha(s)}).decode());return 0
        with locked(args.store) as p:
            j,s,prior=read_store(p)
            need(sha(args.anchor) and args.anchor==prior,"TRUSTED_ANCHOR_REQUIRED_OR_STALE")
            if args.op=="status":
                need(d is None,"STATUS_FIELDS")
                print(wire({"status":"HOLD_PENDING" if s["pending"] else "READBACK","anchor":prior,"state":s}).decode());return 0 if s["pending"] is None else 2
            need(type(d) is dict,"INPUT_REQUIRED")
            result,anchor,nxt=mutate(p,j,s,prior,args.op,d)
            print(wire({"status":result,"anchor":anchor,"context_sha":context_sha(nxt),"used":nxt["used"]}).decode())
            return 2 if result.startswith("HOLD") or result in ("NEEDS_HUMAN","STOPPED_BLOCKED","DUPLICATE_REJECTED","FINAL_MISMATCH") else 0
    except (Hold,OSError,ValueError,KeyError,TypeError) as e:
        print(wire({"status":"HOLD","reason":str(e) if isinstance(e,Hold) else "INPUT_OR_IO"}).decode());return 2
if __name__=="__main__":sys.exit(run_cli())
