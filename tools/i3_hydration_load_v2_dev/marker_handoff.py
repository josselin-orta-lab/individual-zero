"""One exact byte contract for the preclaim writer and the single-run reader.

Pure file handoff only. The prospective marker is never created remotely here.
The writer and caller's dry preclaim and actual runner all use the same read,
including the terminal LF. No normalizing or rewriting a consumed handoff.
"""
from pathlib import Path
import json,os,stat,re
from tools.i3_history_nonperiodic_support_dev.phase_contract import canon,h,need
KEYS={'marker_commit','plan_sha256','marker_sha256','binding_sha256','delta_sha256'}
H40=re.compile('[0-9a-f]{40}\\Z');H64=re.compile('[0-9a-f]{64}\\Z')
def check(v):
    need(type(v) is dict and set(v)==KEYS and type(v['marker_commit']) is str and H40.fullmatch(v['marker_commit'])
         and all(type(v[k]) is str and H64.fullmatch(v[k]) for k in KEYS-{'marker_commit'}),'expected marker schema')
    return v
def encode(v):
    raw=canon(check(v))+b'\n'
    need(decode(raw)==v,'expected marker encode/decode differs')
    return raw
def decode(raw):
    need(type(raw) is bytes and 0<len(raw)<=4096,'expected marker size')
    v=check(json.loads(raw))
    need(raw==canon(v)+b'\n','noncanonical expected marker')
    return v
def read(path):
    p=Path(path);s=p.lstat()
    need(p.is_absolute() and p.resolve()==p and not p.is_symlink() and stat.S_ISREG(s.st_mode)
         and s.st_uid==os.getuid() and s.st_nlink==1 and not s.st_mode&0o077 and 0<s.st_size<=4096,'unsafe handoff path')
    with p.open('rb') as f:raw=f.read(4097)
    a=p.lstat();need(len(raw)==s.st_size and (s.st_dev,s.st_ino,s.st_size,s.st_ctime_ns,s.st_mtime_ns)==(a.st_dev,a.st_ino,a.st_size,a.st_ctime_ns,a.st_mtime_ns),'handoff changed during read')
    return decode(raw)
def writer(path,expected):
    p=Path(path);need(p.is_absolute() and p.parent.resolve()==p.parent and p.parent.is_dir() and not p.exists() and not p.is_symlink(),'fresh private handoff required')
    d=os.open(p.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:
        raw=encode(expected);fd=os.open(p.name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600,dir_fd=d)
        with os.fdopen(fd,'wb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
        os.fsync(d)
    finally:os.close(d)
    need(read(p)==expected and p.read_bytes()==raw,'handoff readback differs')
    return h(raw)
def expected_from_inputs(marker,plan,binding,delta,record):
    return check({'marker_commit':marker,'plan_sha256':h(plan),'binding_sha256':h(binding),'delta_sha256':h(delta),'marker_sha256':h(record)})
def verify_inputs(path,marker,plan,binding,delta,record):
    expected=expected_from_inputs(marker,plan,binding,delta,record)
    need(read(path)==expected,'handoff input bytes differ')
    return expected
