"""Return V2 custody callbacks; only the admitted launcher may supply a receipt.

Importing this module never launches, reserves, uploads, or publishes.
The fallback is an explicit separately tested adapter, never a retry.
"""
from pathlib import Path
from hashlib import sha256
import io, json, tarfile
from tools import i3_return_v2_operational_manifest as frozen
from tools import i3_return_v2_custody_packet as packet
from tools.i3_return_v2_custody_release import RawPublisher, ASSETS, SHA1, need
from tools.i3_return_v2_custody_http import NarrowRawWriter, ReleaseRead

def restore_local_packet(out, external):
    """Read back all original bytes from the stopped archive, never extract."""
    raw_path=out/'ORIGINALS.tar.gz'
    need(raw_path.is_file() and not raw_path.is_symlink() and 0<raw_path.stat().st_size<=packet.LIMIT_TOTAL,'raw archive path or bound')
    raw=raw_path.read_bytes()
    receipt=packet._strict((out/'RAW_SHA256.json').read_bytes())
    need(receipt.get('status')=='LOCAL_SNAPSHOT_READBACK_ONLY' and receipt.get('originals_sha256')==packet.H(raw)
         and receipt.get('originals_bytes')==len(raw),'raw archive no longer matches local receipt')
    observed={};selected={};total=0
    selected_names={'SNAPSHOT_INVENTORY.json','ANCHORS.json','RUN_BINDING.json','REMOTE_RECEIPT.json',*external}
    with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz') as archive:
        for member in archive:
            name=member.name
            need(member.isfile() and name not in observed and (packet.allowed(name) or name in {'SNAPSHOT_INVENTORY.json','ANCHORS.json'})
                 and 0<=member.size<=packet.LIMIT_FILE,'unexpected raw member')
            total+=member.size;need(total<=packet.LIMIT_TOTAL and len(observed)<packet.LIMIT_MEMBERS+4,'raw package bound')
            b=archive.extractfile(member).read()
            need(len(b)==member.size,'truncated raw member')
            observed[name]={'bytes':len(b),'sha256':packet.H(b)}
            if name in selected_names:selected[name]=b
    inv=packet._strict(selected['SNAPSHOT_INVENTORY.json'])
    need(inv.get('unclassified')==[] and observed.pop('SNAPSHOT_INVENTORY.json')=={'bytes':len(selected['SNAPSHOT_INVENTORY.json']),'sha256':receipt['inventory_sha256']}
         and inv['data_files']==observed,'raw inventory differs')
    need(all(selected.get(n)==b for n,b in external.items()),'frozen input bytes differ in raw archive')
    need(selected['ANCHORS.json']==(out/'ANCHORS.json').read_bytes(),'anchor inventory differs')
    return {'ORIGINALS.tar.gz':raw,'RAW_SHA256.json':(out/'RAW_SHA256.json').read_bytes(),
            'RUN_BINDING.json':selected['RUN_BINDING.json'],'REMOTE_RECEIPT.json':selected['REMOTE_RECEIPT.json'],
            'ANCHORS.json':selected['ANCHORS.json']}

class ReturnCustody:
    """One trusted in-process preserve_raw callback, supplied to launch_once.

    The real launcher consumes its separately issued raw permit before invoking
    this callback. Do not construct a receipt from a later remote observation.
    """
    def __init__(self,*,root,output,evidence_bundle,run_id,launcher_commit,
                 release_api,writer_factory,fallback,journal):
        self.root=Path(root);self.output=Path(output)
        need(self.root.is_absolute() and self.output.is_absolute() and self.root!=self.output
             and self.root not in self.output.parents and not self.output.exists(),'custody path')
        need(type(run_id) is int and run_id>0 and type(launcher_commit) is str and SHA1.fullmatch(launcher_commit) and callable(writer_factory) and callable(fallback) and callable(journal),'custody context')
        self.run_id=run_id;self.launcher_commit=launcher_commit
        self.m=frozen.read_manifest(frozen.MANIFEST.read_bytes())
        from i3.lab.perception_return_dev_allocation import allocation_bytes
        self.allocation=allocation_bytes()
        evidence=Path(evidence_bundle)
        verification=frozen.verify(evidence)
        need(verification.get('input_evidence')=='BYTES_RECHECKED'
             and verification.get('launch_authority')=='NONE','frozen input not rechecked')
        self.external=packet.external_inputs(frozen.MANIFEST.read_bytes(),self.allocation,evidence.read_bytes())
        need(packet._strict(self.external['INPUT_SHA256.json'])['bundle_status']=='EXACT_BYTES_ONLY_RECHECK_REQUIRED',
             'exact input bundle not retained')
        self.expected={'manifest_sha256':frozen.MANIFEST_SHA256,'allocation_sha256':self.m['allocation']['sha256'],
             'batch_sha256':self.m['local_reservation']['commitment_sha256'],'source_commit':self.m['source']['engine_and_native_transport_commit']}
        self.release_api,self.writer_factory,self.fallback,self.journal=release_api,writer_factory,fallback,journal
        self.called=False;self.fallback_called=False
    def _fallback(self,reason):
        need(not self.fallback_called,'fallback already attempted')
        self.fallback_called=True
        self.fallback(self.root,self.output,reason)
    def __call__(self,root,receipt,custody):
        need(not self.called,'preservation already attempted')
        self.called=True
        try:
            need(Path(root)==self.root and custody==self.m['custody'],'custody scope differs')
            result=packet.snapshot(self.root,self.output,writer_stopped=True,external=self.external,run_id=self.run_id)
            if receipt is None:
                self._fallback('NO_CONFIRMED_RAW_PERMIT')
                return
            need(result['status']=='LOCAL_SNAPSHOT_READBACK_ONLY','unclassified snapshot cannot publish')
            assets=restore_local_packet(self.output,self.external)
            need(assets['REMOTE_RECEIPT.json']==packet.canonical(receipt),'launcher receipt differs from snapshot')
            claim=receipt['claim']
            need(claim['all_unit_claims']==frozen._json(self.allocation)['units']
                 and claim['run_id']==self.run_id and claim['run_attempt']==1 and claim['launcher_commit']==self.launcher_commit,'claim roster or runtime differs')
            pub=RawPublisher(self.release_api,self.writer_factory(receipt['commit']),self.journal,
                lambda _:self._fallback('RAW_PUBLICATION_STOPPED'),self.expected)
            return pub.run(assets)
        except BaseException:
            if not self.fallback_called:self._fallback('RAW_PRESERVATION_STOPPED')
            raise
