"""Disclosed structural witness for exact Jev top-2 router. Related result: Liu et al., arXiv:2612.49105."""
from pathlib import Path
import sys,json,torch
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from transformers import ModernBertConfig
from transformers.models.modernbert.modeling_modernbert import ModernBertMLP
from partitioned_glu import PartitionedGLU
torch.manual_seed(2027);torch.set_num_threads(2)
c=ModernBertConfig(hidden_size=24,intermediate_size=32,num_attention_heads=4,mlp_bias=True,mlp_dropout=0.0)
m=PartitionedGLU(ModernBertMLP(c).eval(),4,2).eval();x=torch.zeros(1,8,24);x[:,:,0]=1
def trial(probs):
 with torch.no_grad():
  m.router.weight.zero_();m.router.weight[:,0]=torch.tensor(probs).log()
  out=m(x);return out.clone(),m.last_load.copy(),m.balance_loss.item()
r1,c1,l1=trial([.4,.4,.1,.1]);r2,c2,l2=trial([.26,.26,.24,.24])
assert c1==c2==[8,8,0,0]
assert torch.allclose(r1,r2,atol=2e-6,rtol=1e-6)
assert abs(l1-1.6)<1e-6 and abs(l2-1.04)<1e-6
assert l2<l1
print(json.dumps({'status':'PASS_STRUCTURAL_COUNTEREXAMPLE_NOT_TRAINING_RESULT','first_soft_probabilities':[.4,.4,.1,.1],'second_soft_probabilities':[.26,.26,.24,.24],'first_counts':c1,'second_counts':c2,'first_loss':l1,'second_loss':l2,'identical_routed_output':torch.equal(r1,r2),'max_absolute_difference':(r1-r2).abs().max().item(),'paper':'https://arxiv.org/abs/2612.49105'},indent=2))
