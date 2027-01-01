"""Original dense reset-and-gated-message core; NOT an Inkling architecture reproduction."""
import torch
from torch import nn
class MiddleLoop(nn.Module):
    def __init__(self, width, core_count, rank=16):
        super().__init__()
        self.core_count=core_count
        self.gates=nn.ModuleList(nn.Sequential(nn.Linear(width,rank,bias=False),nn.SiLU(),nn.Linear(rank,width)) for _ in range(core_count))
        for g in self.gates:
            nn.init.zeros_(g[-1].weight)
            nn.init.zeros_(g[-1].bias)
    def forward(self, h, layers, apply_layer, passes=3, mode='gated_reset'):
        if passes<1 or len(layers)!=self.core_count or mode not in ('gated_reset','carry','reset'):
            raise ValueError('invalid loop configuration')
        base=h
        previous=None
        for p in range(passes):
            if mode!='carry' or p==0: h=base
            messages=[]
            for i,layer in enumerate(layers):
                if previous is not None and mode=='gated_reset':
                    h=h+torch.tanh(self.gates[i](h))*previous[i]
                before=h
                h=apply_layer(layer,h)
                messages.append(h-before)
            previous=messages
            yield h
