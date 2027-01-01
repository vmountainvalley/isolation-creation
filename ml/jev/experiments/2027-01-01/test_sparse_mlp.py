import torch
from sparse_mlp import SparseMLP
torch.manual_seed(272);torch.set_num_threads(2)
for k in (1,2):
 m=SparseMLP(16,24,4,k)
 x=torch.randn(3,11,16,requires_grad=True);y=m(x)
 assert y.shape==x.shape and sum(m.last_load)==33*k
 h=x.reshape(-1,16);p=m.router(h).float().softmax(-1);v,i=p.topk(k,dim=-1);w=v if k==1 else v/v.sum(-1,keepdim=True)
 expected=torch.stack([e(h) for e in m.experts],dim=1).gather(1,i.unsqueeze(-1).expand(-1,-1,16))
 expected=(expected*w.unsqueeze(-1)).sum(1).reshape_as(x)
 assert torch.allclose(y,expected,atol=1e-6)
 (y.square().mean()+.01*m.balance_loss).backward()
 assert torch.isfinite(x.grad).all() and m.router.weight.grad.abs().sum()>0
 assert all(torch.isfinite(p.grad).all() for p in m.parameters() if p.grad is not None)
 print('PASS',k,'routes/token',m.last_load,'total',sum(m.last_load))
print('No dropped tokens, sparse dispatch matches full reference, gradients finite; tiny CPU only.')
