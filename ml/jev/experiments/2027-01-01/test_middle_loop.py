import torch
from torch import nn
from middle_loop import MiddleLoop
torch.manual_seed(41);torch.set_num_threads(2)
layers=nn.ModuleList(nn.Sequential(nn.Linear(32,32),nn.Tanh()) for _ in range(4))
loop=MiddleLoop(32,4,rank=4)
x=torch.randn(2,9,32)
apply=lambda l,h:l(h)
visits=[0]*4
def counted(l,h):
 visits[list(layers).index(l)]+=1
 return l(h)
a=list(loop(x,layers,counted,passes=3,mode='gated_reset'))
assert visits==[3]*4
assert torch.equal(a[0],a[1]) and torch.equal(a[1],a[2])
b=list(loop(x,layers,apply,passes=1))[0]
assert torch.equal(a[0],b)
a[-1].square().mean().backward()
assert any(g[-1].weight.grad.abs().sum()>0 for g in loop.gates)
assert all(torch.isfinite(p.grad).all()for p in loop.parameters()if p.grad is not None)
with torch.no_grad():
 for g in loop.gates:g[-1].bias.fill_(.25)
c=list(loop(x,layers,apply,passes=3));assert torch.equal(c[0],b);assert not torch.equal(c[1],c[0])
assert len(list(loop(x,layers,apply,passes=5)))==5
assert not torch.equal(list(loop(x,layers,apply,passes=2,mode='carry'))[-1],c[1])
print('PASS 7 structural checks: shared layer visits, zero gate identity, one-pass identity, gate gradients, finite gradients, changed message effect, depth/carry control. Tiny CPU test only.')
