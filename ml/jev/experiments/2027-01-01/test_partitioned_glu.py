import torch
from transformers import ModernBertConfig
from transformers.models.modernbert.modeling_modernbert import ModernBertMLP
from partitioned_glu import PartitionedGLU
torch.manual_seed(9);torch.set_num_threads(2)
c=ModernBertConfig(hidden_size=24,intermediate_size=32,num_attention_heads=4,mlp_bias=True,mlp_dropout=0.0)
d=ModernBertMLP(c).eval();x=torch.randn(2,7,24,requires_grad=True)
# Exact original dense sum and count.
m=PartitionedGLU(d,4,4).eval();assert torch.allclose(m(x),d(x),atol=2e-6)
assert sum(m.last_load)==56
for k in (1,2):
 m=PartitionedGLU(d,4,k);valid=torch.tensor([[True]*5+[False]*2,[True]*4+[False]*3]);m.valid=valid;y=m(x)
 assert sum(m.last_load)==int(valid.sum())*k and not y[~valid].any()
 (y.square().mean()+.01*m.balance_loss).backward()
 assert m.router.weight.grad.abs().sum()>0 and all(torch.isfinite(p.grad).all()for p in m.parameters() if p.grad is not None)
 print('PASS',k,'real-token routing',m.last_load)
print('PASS actual ModernBERT GLU shard reconstruction, padding exclusion, exact route count, gradients. Tiny CPU test.')
