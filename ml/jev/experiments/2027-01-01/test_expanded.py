import torch
from transformers import ModernBertConfig
from transformers.models.modernbert.modeling_modernbert import ModernBertMLP
from expanded_glu import ExpandedGLU
torch.manual_seed(2027);torch.set_num_threads(2)
c=ModernBertConfig(hidden_size=24,intermediate_size=32,num_attention_heads=4,mlp_bias=False,mlp_dropout=0.0)
dense=ModernBertMLP(c).eval();m=ExpandedGLU(dense,8,1).eval();x=torch.randn(2,7,24,requires_grad=True);mask=torch.tensor([[True]*5+[False]*2,[True]*4+[False]*3]);m.valid=mask
y=m(x);assert torch.allclose(y[mask],dense(x)[mask],rtol=1e-5,atol=2e-6);assert not y[~mask].any() and sum(m.last_load)==9
(y.square().mean()+.01*m.balance_loss).backward();assert m.router.weight.grad.abs().sum()>0
assert all(torch.isfinite(p.grad).all()for p in m.parameters()if p.grad is not None)
base=sum(p.numel()for p in dense.parameters());assert all(sum(p.numel()for p in e.parameters())==base for e in m.experts)
print('PASS dense-equivalent first forward, exactly one full-width expert per real token, no drops, finite gradients, shared-width parameter accounting.')
print('dense MLP',base,'stored expert params',8*base,'active expert params/token',base,'router',sum(p.numel()for p in m.router.parameters()))
