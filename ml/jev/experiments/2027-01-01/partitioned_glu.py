"""A matched-total GLU-to-MoE experiment. Routing paths actually sparse; padding excluded."""
import torch
from torch import nn
from transformers.models.modernbert.modeling_modernbert import ModernBertMLP
class PartitionedGLU(nn.Module):
 def __init__(self,dense,experts=4,k=2):
  super().__init__();c=dense.config;h=c.intermediate_size
  if h%experts or not 1<=k<=experts:raise ValueError('invalid partition')
  self.k=k;self.n=experts;self.router=nn.Linear(c.hidden_size,experts,bias=False);self.valid=None;self.last_load=None;self.balance_loss=None
  # Exact channel partition, with each shard's additive output.
  self.experts=nn.ModuleList()
  import copy
  cc=copy.deepcopy(c);cc.intermediate_size=h//experts
  for j in range(experts):
   a=j*cc.intermediate_size;b=a+cc.intermediate_size;e=ModernBertMLP(cc)
   with torch.no_grad():
    e.Wi.weight.copy_(torch.cat((dense.Wi.weight[a:b],dense.Wi.weight[h+a:h+b]),dim=0))
    e.Wo.weight.copy_(dense.Wo.weight[:,a:b])
    if e.Wi.bias is not None:e.Wi.bias.copy_(torch.cat((dense.Wi.bias[a:b],dense.Wi.bias[h+a:h+b])))
    if e.Wo.bias is not None:e.Wo.bias.copy_(dense.Wo.bias/experts)
   self.experts.append(e)
  # Zero scores are the all-expert identity control; tiny random jitter for sparse training avoids tied routers.
  if k==experts:nn.init.zeros_(self.router.weight)
  else:nn.init.normal_(self.router.weight,std=.001)
 def forward(self,x):
  shape=x.shape;flat=x.reshape(-1,shape[-1]);indices=torch.arange(len(flat),device=x.device) if self.valid is None else torch.where(self.valid.reshape(-1).bool())[0]
  if not indices.numel():raise ValueError('no real tokens')
  h=flat.index_select(0,indices);p=self.router(h).float().softmax(-1);top,which=p.topk(self.k,dim=-1)
  # At uniform p, scale partial expert sums by N/k; all-expert k=N gives exact dense sum.
  # Keep router gradients for single expert by using p directly.
  w=top*(self.n**2) if self.k==1 else top/top.sum(-1,keepdim=True)*self.n
  out=torch.zeros_like(h);counts=[]
  for j,e in enumerate(self.experts):
   i,s=torch.where(which==j);counts.append(i.numel())
   if i.numel():out=out.index_add(0,i,e(h.index_select(0,i))*w[i,s,None].to(h.dtype))
  self.last_load=counts;freq=torch.tensor(counts,device=h.device,dtype=p.dtype)/(h.shape[0]*self.k)
  self.balance_loss=self.n*(freq*p.mean(0)).sum()
  return torch.zeros_like(flat).index_add(0,indices,out).reshape(shape)
