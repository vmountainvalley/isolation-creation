#!/usr/bin/env python3
"""Portable root veto; success is NOT an admission or permission to start work."""
import argparse, json, re, sys
FROZEN_ROOT = "1f1b470dabb82a18bf880775e5d4aaa25daba6a52c690528a651929f6f1f6d5c"
def pin(v):
    return type(v) is str and re.fullmatch("[0-9a-f]{64}",v) is not None
def reason(root, expected):
    if not pin(root): return "ROOT_FORMAT"
    if root==FROZEN_ROOT: return "FENCED_STALE_ROOT"
    if not pin(expected) or expected==FROZEN_ROOT: return "ACTIVE_ROOT_UNVERIFIED"
    if root!=expected: return "ROOT_MISMATCH"
    return None
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--root",required=True);p.add_argument("--expected-root",required=True)
    a=p.parse_args();r=reason(a.root,a.expected_root)
    print(json.dumps({"status":"HOLD" if r else "ROOT_GATE_ONLY_PASS","reason":r,"admission_credit":"NONE","provider_starts":0},sort_keys=True))
    return 2 if r else 0
if __name__=="__main__":sys.exit(main())
