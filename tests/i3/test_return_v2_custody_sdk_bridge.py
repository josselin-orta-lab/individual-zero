"""Isolated Return V2 custody controls; no native or network writes."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import shutil,json,os
from tools.i3_return_v2_custody_sdk_bridge import SDKBridge

class CustodyTests(unittest.TestCase):
    def test_isolated_controls(self):
        if shutil.which("node") is None: self.skipTest("Node runtime unavailable")
        node=Path(shutil.which("node")).resolve()
        head="a"*40;run_id=123
        name=f"i3-return-v2-{run_id}-attempt1-anchor-primary-corridor-b3-p0"
        helper_text='''import fs from "node:fs/promises";
        const [name,source,ack,run,head]=process.argv.slice(2);
        if(process.env.GITHUB_TOKEN||process.env.F1L_PROTECTION_AUDIT_TOKEN||process.env.UNRELATED_SECRET||process.env.NODE_OPTIONS)process.exit(5);
        if(process.env.ACTIONS_RUNTIME_TOKEN!=="fictional-token")process.exit(6);
        if(!source.startsWith(process.env.RUNNER_TEMP+"/"))process.exit(7);
        await fs.writeFile(ack,JSON.stringify({id:42,size:123,digest:"b".repeat(64)}),{flag:"wx"});
        '''
        with TemporaryDirectory() as d:
            p=Path(d);source=p/"anchor.json";source.write_bytes(b"synthetic anchor")
            helper=p/"helper.mjs";lock=p/"package-lock.json";lock.write_text("{}")
            env={"GITHUB_ACTIONS":"true","GITHUB_REPOSITORY":"josselin-orta-lab/individual-zero","GITHUB_REF":"refs/heads/main","GITHUB_RUN_ATTEMPT":"1","GITHUB_RUN_ID":str(run_id),"GITHUB_SHA":head,"RUNNER_TEMP":d,"ACTIONS_RUNTIME_TOKEN":"fictional-token","ACTIONS_RESULTS_URL":"https://results-receiver.actions.githubusercontent.com/","GITHUB_TOKEN":"fictional-write-token","F1L_PROTECTION_AUDIT_TOKEN":"fictional-admin","UNRELATED_SECRET":"fictional-other","NODE_OPTIONS":"unexpected"}
            def bridge(code=helper_text,timeout=5,phase="anchor"):
                helper.write_text(code)
                return SDKBridge(node,helper,sha256(helper.read_bytes()).hexdigest(),sha256(lock.read_bytes()).hexdigest(),env,run_id=run_id,head=head,timeout=timeout,phase=phase)
            def denied(fn,label):
                try:fn()
                except PermissionError:print("DENIED",label)
                else:raise AssertionError(label)
            b=bridge();a=b(name,source);assert a["id"]==42
            print("POS actual Node subprocess, isolated env and ACK")
            denied(lambda:b(name,source),"duplicate SDK call")
            for label,script in [("nonzero","process.exit(1)"),("missing receipt","process.exit(0)"),("bad receipt",helper_text.replace("id:42","id:0")),("duplicate fields",helper_text.replace("JSON.stringify({id:42,size:123,digest:\"b\".repeat(64)})","'{\"id\":42,\"id\":43,\"size\":123,\"digest\":\"'+'b'.repeat(64)+'\"}'")),("mutation",helper_text+'await fs.writeFile(source,"changed");')]:
                b=bridge(script)
                denied(lambda:b(name,source),label);assert b.stopped
                denied(lambda:b(name,source),"stopped after "+label)
            b=bridge("setTimeout(()=>{},5000)",timeout=1);denied(lambda:b(name,source),"timeout")
            b=bridge();helper.write_text("changed");denied(lambda:b(name,source),"helper pin changed")
            b=bridge();lock.write_text("changed");denied(lambda:b(name,source),"lock pin changed")
            for url in ("https://example.invalid","https://results-receiver.actions.githubusercontent.com.example.invalid","http://results-receiver.actions.githubusercontent.com","https://evil@results-receiver.actions.githubusercontent.com"):
                helper.write_text(helper_text);lock.write_text("{}")
                denied(lambda:SDKBridge(node,helper,sha256(helper.read_bytes()).hexdigest(),sha256(lock.read_bytes()).hexdigest(),{**env,"ACTIONS_RESULTS_URL":url},run_id=run_id,head=head),"foreign endpoint")
            alt=p/"fallback.tar.gz";alt.write_bytes(b"synthetic fallback")
            fn=f"i3-return-v2-{run_id}-attempt1-fallback-raw"
            b=bridge(phase="fallback");assert b(fn,alt)["id"]==42
            denied(lambda:b(fn,alt),"fallback repeat")
            b=bridge();denied(lambda:b(fn,alt),"anchor cannot fallback")
            b=bridge(phase="fallback");denied(lambda:b(name,source),"fallback cannot anchor")
            print("PASS 2 positives; 21 refusals; real subprocess, no SDK upload")
    def test_actual_sdk_helper_contract(self):
        if shutil.which("node") is None:self.skipTest("Node runtime unavailable")
        import subprocess
        test=Path(__file__).with_name("return_v2_sdk_helper.test.mjs")
        subprocess.run(["node",str(test)],check=True,timeout=30)
