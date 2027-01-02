"""Full-width cloned experts, top-1 routing; match per-token expert MLP width to dense."""
import copy
import torch
from torch import nn
class ExpandedGLU(nn.Module):
 def __init__(self,dense,experts=4,k=1):
  super().__init__();c=dense.config
  if experts<2 or k!=1:raise ValueError('matched-active variant is top-1 only')
  self.k=1;self.n=experts;self.router=nn.Linear(c.hidden_size,experts,bias=False);nn.init.normal_(self.router.weight,std=.001)
  self.experts=nn.ModuleList(copy.deepcopy(dense)for _ in range(experts));self.valid=None;self.last_load=None;self.balance_loss=None
 def forward(self,x):
  shape=x.shape;flat=x.reshape(-1,shape[-1]);indices=torch.arange(len(flat),device=x.device)if self.valid is None else torch.where(self.valid.reshape(-1).bool())[0]
  if not indices.numel():raise ValueError('no real tokens')
  h=flat.index_select(0,indices);p=self.router(h).float().softmax(-1);top,which=p.max(-1)
  # Straight-through gate: exactly one in forward pass, selected-probability gradient in backward.
  # At initialization all experts copy identical dense weights; preserve exact dense behavior on nonpadding tokens.
  w=1+(top-top.detach());out=torch.zeros_like(h);counts=[]
  for i,e in enumerate(self.experts):
   ids=torch.where(which==i)[0];counts.append(ids.numel())
   if ids.numel():out=out.index_add(0,ids,e(h.index_select(0,ids))*w[ids,None].to(h.dtype))
  self.last_load=counts;freq=torch.tensor(counts,device=h.device,dtype=p.dtype)/h.shape[0]
  self.balance_loss=self.n*(freq*p.mean(0)).sum()
  return torch.zeros_like(flat).index_add(0,indices,out).reshape(shape)
