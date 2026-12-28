import copy,fcntl,hashlib,json,os,pathlib,subprocess,sys,tempfile,unittest
import pactweft_agent as m
P=pathlib.Path
SCRIPT=P(__file__).with_name("pactweft_agent.py")
class Test(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=P(self.tmp.name);self.art=self.root/"art";self.art.mkdir(mode=0o700);self.store=self.root/"state"
  self.ctx={"repo":"research/pactweft-runtime","branch":"main","base_sha":"95dd41bfdccd9f2eb80cd0c4f66c32a0228a8690","artifact_sha":"2"*64,"verifier_version":"v1","epoch":1}
  self.conf={"scope":"research","owner":"owner","coordinator":"coord","approval_sha":"3"*64,"checker_sha":"4"*64,"artifact_root":str(self.art),"context":self.ctx,"budget":40,"verifiers":["reviewer","reviewer2"]}
  self.anchor=None
 def tearDown(self):self.tmp.cleanup()
 def cli(self,op,d=None,expected=None,anchor=True):
  cmd=[sys.executable]
  if sys.flags.optimize:cmd+=["-O"]
  cmd+=["-B",str(SCRIPT),str(self.store),op]
  if anchor and self.anchor is not None:cmd+=["--anchor",self.anchor]
  if d is not None:cmd+=["--json",json.dumps(d,separators=(",",":"))]
  r=subprocess.run(cmd,capture_output=True,text=True,timeout=10)
  self.assertEqual(r.stderr,"")
  v=json.loads(r.stdout)
  if expected is not None:self.assertEqual(v["status"],expected,v)
  if "anchor" in v:self.anchor=v["anchor"]
  return v,r.returncode
 def init(self,budget=None):
  if budget is not None:self.conf["budget"]=budget
  v,rc=self.cli("init",self.conf,"INITIALIZED");self.assertEqual(rc,0);self.cs=v["context_sha"]
 def auth(self,actor="coord"):return {"issuer":"coord","actor":actor,"approval_sha":"3"*64}
 def adm(self,i="task1",artifact="a.txt",lane="lane1",writer="writer",view=1,lineage=m.ZERO,approach="a",protected=False):
  return {"id":i,"context_sha":self.cs,"artifact":artifact,"lane":lane,"writer":writer,"view":view,"lineage":lineage,"approach":approach,"protected":protected,"attestation":self.auth()}
 def st(self):return self.cli("status",expected="READBACK")[0]["state"]
 def create(self,n,raw):f=self.art/n;f.write_bytes(raw);return m.digest(raw)
 def proposed(self):
  self.init();self.cli("admit",self.adm(),"ADMITTED")
  h=self.create("a.txt",b"fictional candidate")
  self.cli("candidate",{"id":"task1","context_sha":self.cs,"artifact_sha":h,"attestation":self.auth("writer")},"PROPOSED_UNKNOWN")
  return self.st()["tasks"]["task1"]["candidate"]
 def receipt(self,c,role,actor,outcome="PASS",name=None,tag=None,checker=None):
  name=name or role+".ack"
  evidence=name+".evidence";evidence_sha=self.create(evidence,("synthetic independent report "+role+" "+actor+" "+outcome).encode())
  body={"actor":actor,"occurrence_id":c["occurrence_id"],"artifact_sha":c["artifact_sha"],"checker_sha":checker or self.conf["checker_sha"],"outcome":outcome,"evidence_path":evidence,"evidence_sha":evidence_sha}
  h=self.create(name,m.frame(tag or role,c["context"],body))
  return {"id":"task1","context_sha":self.cs,"role":role,"receipt":name,"receipt_sha":h,"attestation":self.auth(actor)}
 def closure(self,c,hashes,name="seal.ack"):
  h=self.create(name,m.frame("closure",c["context"],{"occurrence_id":c["occurrence_id"],"artifact_sha":c["artifact_sha"],"evidence_sha":hashes}))
  return {"id":"task1","context_sha":self.cs,"receipt":name,"receipt_sha":h,"attestation":self.auth()}
 def test_frame_canonical(self):
  b=m.frame("builder",self.ctx,{"x":1,"a":"é"})
  self.assertEqual(m.decode("builder",b)["body"],{"x":1,"a":"é"})
  for tag,raw in [("replayer",b),("builder",b+b" "),("builder",b[:4]+b"\x00\x00\x00\x01"+b[8:])]:
   with self.assertRaises(m.Hold):m.decode(tag,raw)
  payload=b'{"context":'+m.wire(self.ctx)+b',"body":{"x":1}}'
  with self.assertRaises(m.Hold):m.decode("builder",b"PW1"+bytes([m.TAGS["builder"]])+len(payload).to_bytes(4,"big")+payload)
  for x in (b'{"a":1,"a":2}',b'{"a":1.1}',b'{"a":NaN}'):
   with self.assertRaises(m.Hold):m.strict(x)
 def test_anchor_and_restart(self):
  self.init()
  first=self.anchor
  self.cli("admit",self.adm(),"ADMITTED")
  current=self.anchor
  self.anchor=first;v,rc=self.cli("status",expected="HOLD");self.assertEqual(rc,2)
  self.anchor=current;self.assertEqual(self.st()["used"],1)
  self.cli("status",expected="HOLD",anchor=False)
  self.assertEqual(self.st()["used"],1)
 def test_charge_duplicate_stale_protected_budget(self):
  self.init(4);d=self.adm()
  self.cli("admit",d,"ADMITTED")
  self.cli("admit",d,"DUPLICATE_REJECTED")
  stale=self.adm("task2","b.txt","lane2");stale["context_sha"]="5"*64
  self.cli("admit",stale,"HOLD_STALE_CONTEXT")
  self.cli("admit",self.adm("task3","c.txt","lane3",protected=True),"NEEDS_HUMAN")
  self.cli("admit",self.adm("task4","d.txt","lane4"),"HOLD")
  self.assertEqual(self.st()["used"],4)
  self.assertEqual(len(self.st()["tasks"]),1)
 def test_raw_pair(self):
  self.init();self.cli("admit",self.adm(),"ADMITTED")
  self.cli("admit",self.adm("task2","a.txt","lane2","other"),"HOLD_RAW_PAIR_CONFLICT")
  # same-lane/view with different artifact also conflicts
  self.cli("admit",self.adm("task3","b.txt","lane1","other"),"HOLD_RAW_PAIR_CONFLICT")
  s=self.st();self.assertEqual(len(s["conflicts"]),2);self.assertEqual(len(s["custody"]),1)
  a,b=s["conflicts"][0]["first"],s["conflicts"][0]["second"]
  self.assertEqual(m.decode("custody",bytes.fromhex(a))["body"]["task"],"task1")
  self.assertEqual(m.decode("custody",bytes.fromhex(b))["body"]["task"],"task2")
 def test_seven(self):
  self.init()
  for i in range(7):self.cli("admit",self.adm("t"+str(i),"a"+str(i),"l"+str(i)),"ADMITTED")
  self.cli("admit",self.adm("t8","a8","l8"),"HOLD_MAX_SEVEN")
  self.assertEqual(len(self.st()["custody"]),7)
 def test_custody_lineage_and_two_nonprogress(self):
  self.init();self.cli("admit",self.adm(),"ADMITTED")
  self.cli("report",{"id":"task1","context_sha":self.cs,"outcome":"NO_PROGRESS","attestation":self.auth()},"NO_PROGRESS")
  head=self.st()["lane_head"]["lane1"];lin=m.digest(bytes.fromhex(head["raw"]))
  self.cli("admit",self.adm("task2",view=2,approach="b"),"HOLD_CUSTODY_LINEAGE")
  self.cli("admit",self.adm("task2",view=2,lineage=lin,approach="b"),"ADMITTED")
  self.cli("report",{"id":"task2","context_sha":self.cs,"outcome":"NO_PROGRESS","attestation":self.auth()},"STOPPED_BLOCKED")
  head=self.st()["lane_head"]["lane1"]
  self.cli("admit",self.adm("task3",view=3,lineage=m.digest(bytes.fromhex(head["raw"])),approach="c"),"STOPPED_BLOCKED")
  new=dict(self.ctx,epoch=2,base_sha="7"*64)
  v,_=self.cli("rotate",{"context_sha":self.cs,"context":new,"attestation":self.auth()},"CONTEXT_ROTATED");self.cs=v["context_sha"]
  self.cli("admit",self.adm("task4",view=3,lineage=m.digest(bytes.fromhex(head["raw"])),approach="d"),"STOPPED_BLOCKED")
  self.assertEqual(self.st()["used"],6)
 def test_stale_aba(self):
  self.init();old=self.cs
  new=dict(self.ctx,epoch=2,base_sha="7"*64)
  v,_=self.cli("rotate",{"context_sha":self.cs,"context":new,"attestation":self.auth()},"CONTEXT_ROTATED");self.cs=v["context_sha"]
  self.cli("rotate",{"context_sha":self.cs,"context":self.ctx,"attestation":self.auth()},"HOLD_STALE_EPOCH")
  d=self.adm();d["context_sha"]=old
  self.cli("admit",d,"HOLD_STALE_CONTEXT")
  self.assertEqual(self.st()["used"],3)
 def test_candidate_ack_seal(self):
  c=self.proposed();a=self.receipt(c,"builder","writer")
  self.cli("ack",a,"ACKNOWLEDGED_UNKNOWN")
  self.cli("ack",a,"ACK_DUPLICATE_IDEMPOTENT")
  self.cli("seal",self.closure(c,[a["receipt_sha"]]),"HOLD_CLOSURE_PREMATURE")
  # exact role transplant rejected
  b=self.receipt(c,"replayer","reviewer",name="bad.ack",tag="builder")
  self.cli("ack",b,"HOLD_DOMAIN_MISMATCH")
  bad=self.receipt(c,"replayer","writer",name="self.ack")
  self.cli("ack",bad,"HOLD_INDEPENDENT_ROLE")
  bad=self.receipt(c,"replayer","reviewer",name="checker.ack",checker="0"*64)
  self.cli("ack",bad,"HOLD_ACK_BINDING")
  b=self.receipt(c,"replayer","reviewer")
  self.cli("ack",b,"ACKNOWLEDGED_UNKNOWN")
  self.cli("seal",self.closure(c,[a["receipt_sha"],a["receipt_sha"]]),"HOLD_CLOSURE_SCOPE")
  z=self.closure(c,sorted([a["receipt_sha"],b["receipt_sha"]]))
  self.cli("seal",z,"FINAL_PASS")
  self.cli("ack",a,"ACK_DUPLICATE_IDEMPOTENT")
  s=self.st();self.assertEqual(s["tasks"]["task1"]["state"],"FINAL_PASS")
  self.assertEqual(len(s["tasks"]["task1"]["acks"]),2)
  self.assertEqual(s["custody"],{})
 def test_git_object_id(self):
  self.assertEqual(len(self.ctx["base_sha"]),40)
  self.assertEqual(m.context(self.ctx),self.ctx)
  self.assertEqual(m.context(dict(self.ctx,base_sha="e"*64))["base_sha"],"e"*64)
  for bad in (dict(self.ctx,base_sha="e"*39),dict(self.ctx,base_sha="E"*40),dict(self.ctx,artifact_sha="e"*40)):
   with self.assertRaises(m.Hold):m.context(bad)
 def test_evidence_pins(self):
  c=self.proposed();a=self.receipt(c,"builder","writer")
  b=self.receipt(c,"replayer","reviewer")
  self.create("builder.ack.evidence",b"wrong evidence")
  self.cli("ack",a,"HOLD_EVIDENCE_HASH")
  a=self.receipt(c,"builder","writer")
  self.cli("ack",a,"ACKNOWLEDGED_UNKNOWN")
  # Same byte evidence path cannot be claimed as two independent reports.
  obj=m.decode("replayer",(self.art/b["receipt"]).read_bytes())
  obj["body"]["evidence_path"]="builder.ack.evidence"
  obj["body"]["evidence_sha"]=m.digest((self.art/"builder.ack.evidence").read_bytes())
  b["receipt_sha"]=self.create(b["receipt"],m.frame("replayer",obj["context"],obj["body"]))
  self.cli("ack",b,"HOLD_EVIDENCE_ROLE_DISTINCT")
  b=self.receipt(c,"replayer","reviewer")
  self.cli("ack",b,"ACKNOWLEDGED_UNKNOWN")
  self.create("replayer.ack.evidence",b"changed after actual ACK")
  self.cli("seal",self.closure(c,sorted([a["receipt_sha"],b["receipt_sha"]])),"HOLD_EVIDENCE_CHANGED")
  self.assertEqual(self.st()["tasks"]["task1"]["state"],"CANDIDATE")
 def test_changed_artifact(self):
  c=self.proposed();a=self.receipt(c,"builder","writer")
  self.create("a.txt",b"altered")
  self.cli("ack",a,"HOLD_ARTIFACT_CHANGED")
  self.assertEqual(self.st()["tasks"]["task1"]["state"],"CANDIDATE")
 def test_mismatch_and_unknown(self):
  c=self.proposed();a=self.receipt(c,"builder","writer")
  b=self.receipt(c,"replayer","reviewer","MISMATCH")
  self.cli("ack",a,"ACKNOWLEDGED_UNKNOWN");self.cli("ack",b,"ACKNOWLEDGED_UNKNOWN")
  self.cli("seal",self.closure(c,sorted([a["receipt_sha"],b["receipt_sha"]])),"FINAL_MISMATCH")
  self.assertEqual(self.st()["tasks"]["task1"]["state"],"FINAL_MISMATCH")
  self.cli("admit",self.adm("task2","b.txt","lane2"),"ADMITTED")
  self.cli("report",{"id":"task2","context_sha":self.cs,"outcome":"UNKNOWN","attestation":self.auth()},"HOLD_UNKNOWN")
  self.assertIn("b.txt",self.st()["custody"])
 def test_wrong_context_and_occurrence(self):
  c=self.proposed();wrong=copy.deepcopy(c);wrong["occurrence_id"]="0"*64
  self.cli("ack",self.receipt(wrong,"builder","writer"),"HOLD_ACK_BINDING")
  wrong=copy.deepcopy(c);wrong["context"]["epoch"]=2
  self.cli("ack",self.receipt(wrong,"builder","writer"),"HOLD_ACK_BINDING")
 def test_pending_and_corruption(self):
  self.init()
  with m.locked(self.store) as p:
   j,s,prior=m.read_store(p);s["used"]+=1;s["pending"]={"op":"admit","input_sha":"a"*64,"prior_anchor":prior}
   self.anchor=m.append(p,j,s,{"kind":"CHARGE","op":"admit","input_sha":"a"*64})
  self.cli("status",expected="HOLD_PENDING")
  self.cli("admit",self.adm(),"HOLD")
  f=self.store/"journal.json";raw=f.read_bytes();f.write_bytes(raw.replace(b'"used":1',b'"used":0',1))
  self.cli("status",expected="HOLD")
 def test_lock_and_paths(self):
  self.init()
  with m.locked(self.store):
   self.cli("status",expected="HOLD")
  self.cli("admit",self.adm(artifact="../a"),"HOLD_ARTIFACT_PATH")
  self.cli("admit",self.adm(),"ADMITTED")
  (self.art/"a.txt").symlink_to("/etc/passwd")
  self.cli("candidate",{"id":"task1","context_sha":self.cs,"artifact_sha":"a"*64,"attestation":self.auth("writer")},"HOLD_FILE_METADATA")
if __name__=="__main__":unittest.main(verbosity=2)
