"""Experimental token-routed sparse MLP; actual selected experts only, no dropped tokens."""
import torch
from torch import nn
class SparseMLP(nn.Module):
    def __init__(self,width,hidden,experts=4,k=1):
        super().__init__()
        if not 1<=k<=experts: raise ValueError('invalid route count')
        self.router=nn.Linear(width,experts,bias=False)
        self.experts=nn.ModuleList(nn.Sequential(nn.Linear(width,hidden,bias=False),nn.GELU(),nn.Linear(hidden,width,bias=False)) for _ in range(experts))
        self.k=k; self.last_load=None; self.balance_loss=None
    def forward(self,x):
        shape=x.shape; h=x.reshape(-1,shape[-1]); probs=self.router(h).float().softmax(-1)
        top,which=probs.topk(self.k,dim=-1)
        # Preserve differentiable router weight even for k=1; for k>1 normalized mixture.
        weights=top if self.k==1 else top/top.sum(-1,keepdim=True)
        out=torch.zeros_like(h); counts=[]
        for j,e in enumerate(self.experts):
            token,slot=torch.where(which==j);counts.append(token.numel())
            if token.numel():
                z=e(h.index_select(0,token))*weights[token,slot,None].to(h.dtype)
                out=out.index_add(0,token,z)
        self.last_load=counts
        frac=torch.tensor(counts,device=h.device,dtype=probs.dtype)/(h.size(0)*self.k)
        self.balance_loss=len(self.experts)*(frac*probs.mean(0)).sum()
        return out.reshape(shape)
