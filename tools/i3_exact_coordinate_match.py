"""Experimental byte-level coordinate scanner, pure stdlib, no live use.
Return the same complete pattern match roster as naive membership checks.
No truncation, no regex interpretation of candidate bytes, preserve overlaps.
"""
from collections import defaultdict
import re
_DIGITS=re.compile(rb'[0-9]{77,}')
_HEX=re.compile(rb'[0-9a-fA-F]{64,}')
_HIGH=re.compile(rb'[\x80-\xff]')
_LOW_BYTES=bytes(range(128))

def patterns(n):
    return {str(n).encode(),format(n,'064x').encode(),format(n,'064X').encode(),n.to_bytes(32,'big'),n.to_bytes(32,'little')}

class CoordinateMatcher:
    def __init__(self,numbers):
        if type(numbers) is not list or not numbers or numbers!=sorted(set(numbers)) or not all(type(n) is int and n>0 and n.bit_length()==256 for n in numbers):
            raise ValueError('fixed sorted unique positive 256-bit coordinates')
        self.numbers=tuple(numbers);self.terms={n:patterns(n) for n in numbers}
        self.dec={str(n).encode() for n in numbers};self.hex={v for n in numbers for v in (format(n,'064x').encode(),format(n,'064X').encode())}
        self.be={n.to_bytes(32,'big') for n in numbers};self.le={n.to_bytes(32,'little') for n in numbers}
        self.bin=self.be|self.le
        self.reverse=defaultdict(set)
        for n,reps in self.terms.items():
            for p in reps:self.reverse[p].add(n)

    @staticmethod
    def _text(raw,regex,terms,sizes):
        matches=set()
        # Greedy runs contain every possible matching substring. All windows
        # are checked, including overlapping ones and ones embedded in bigger
        # strings. If run volume is very high, native membership is quicker.
        windows=0;limit=max(1024,len(raw)//16)
        for m in regex.finditer(raw):
            a,b=m.span()
            windows+=sum(max(0,b-a-k+1) for k in sizes)
            if windows>limit:
                return {p for p in terms if p in raw}
            for k in sizes:
                for i in range(a,b-k+1):
                    q=raw[i:i+k]
                    if q in terms:matches.add(q)
        return matches

    def match_patterns(self,raw):
        if type(raw) is not bytes:raise TypeError('exact bytes required')
        found=self._text(raw,_DIGITS,self.dec,tuple(sorted({len(p) for p in self.dec})))
        found|=self._text(raw,_HEX,self.hex,(64,))
        # Positive 256-bit integer guarantees high bit in first BE or last LE
        # byte. ASCII cannot contain either representation. High-density
        # binary objects use the original exact membership algorithm.
        if not raw.isascii():
            n=len(raw);high_count=len(raw.translate(None,_LOW_BYTES))
            if high_count>max(2048,n//128):
                found|={p for p in self.bin if p in raw}
            else:
                for m in _HIGH.finditer(raw):
                    i=m.start()
                    if i+32<=n:
                        q=raw[i:i+32]
                        if q in self.be:found.add(q)
                    if i>=31:
                        q=raw[i-31:i+1]
                        if q in self.le:found.add(q)
        return found

    def matches(self,raw):
        by=defaultdict(set)
        for p in self.match_patterns(raw):
            for n in self.reverse[p]:by[n].add(p.hex())
        return {n:sorted(v) for n,v in sorted(by.items())}

    def naive(self,raw):
        return {n:sorted(p.hex() for p in terms if p in raw) for n,terms in self.terms.items() if any(p in raw for p in terms)}
