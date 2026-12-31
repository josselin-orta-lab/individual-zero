"""Bounded read-only retry policy, before native entry only.

This never re-enters the runner or retries a write. Discard failed output;
only a completed command may supply a ref snapshot. Validation remains outside.
"""
import subprocess,time,sys
URL='https://github.com/josselin-orta-lab/individual-zero.git'
COMMAND=('git','ls-remote','--refs','--heads','--tags',URL)
DELAYS=(2,5)
def read_remote_refs(*,run=subprocess.run,sleep=time.sleep):
    for attempt in range(1,len(DELAYS)+2):
        result=run(COMMAND,capture_output=True,timeout=45,check=False)
        if result.returncode==0:
            if not isinstance(result.stdout,bytes) or not 0<len(result.stdout)<=1000000:
                raise ValueError('invalid live ref byte bound')
            return result.stdout
        # Narrowly qualify the actual witnessed transient HTTP status only.
        transient=(result.returncode==128 and isinstance(result.stderr,bytes)
                   and b'The requested URL returned error: 503' in result.stderr)
        if not transient or attempt>len(DELAYS):
            if transient:print('pre-native read-only Git refs: persistent HTTP 503; stop without runner retry',file=sys.stderr,flush=True)
            raise subprocess.CalledProcessError(result.returncode,COMMAND,output=result.stdout,stderr=result.stderr)
        print(f'pre-native read-only Git refs: HTTP 503; retry {attempt+1}/{len(DELAYS)+1}',file=sys.stderr,flush=True)
        sleep(DELAYS[attempt-1])
    raise AssertionError('unreachable')
