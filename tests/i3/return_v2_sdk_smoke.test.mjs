import fs from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import assert from "node:assert/strict";
import {uploadSingle,uploadSmoke} from "../../tools/i3_return_v2_sdk/helper.mjs";
const root=await fs.mkdtemp(path.join(os.tmpdir(),"i3-smoke-contract-"));
try {
 const runId="123",head="a".repeat(40);
 const env={GITHUB_EVENT_NAME:"push",GITHUB_ACTIONS:"true",GITHUB_REPOSITORY:"josselin-orta-lab/individual-zero",GITHUB_REF:"refs/heads/main",GITHUB_RUN_ATTEMPT:"1",GITHUB_RUN_ID:runId,GITHUB_SHA:head,RUNNER_TEMP:root,ACTIONS_RESULTS_URL:"https://results-receiver.actions.githubusercontent.com/"};
 let calls=0;
 const fake=async()=>({uploadArtifact:async(n,files,r,opts)=>{calls++;assert.ok(n.startsWith("i3-custody-smoke-"));return {id:99,size:121,digest:"b".repeat(64)}}});
 const folder=path.join(root,"anchor");await fs.mkdir(folder);const source=path.join(folder,"anchor.json"),receipt=path.join(folder,"sdk-receipt.json");
 await fs.writeFile(source,"fictional smoke");
 const input={name:"i3-custody-smoke-"+runId+"-attempt1-anchor",source,receipt,runId,head,kind:"anchor"};
 await assert.rejects(()=>uploadSingle(input,env,fake));
 await assert.rejects(()=>uploadSmoke({...input,name:"i3-return-v2-123-attempt1-anchor-primary-corridor-b3-p0"},env,fake));
 await assert.rejects(()=>uploadSmoke(input,{...env,GITHUB_EVENT_NAME:"pull_request"},fake));
 await assert.rejects(()=>uploadSmoke(input,{...env,GITHUB_RUN_ATTEMPT:"2"},fake));
 assert.equal(calls,0);
 await uploadSmoke(input,env,fake);assert.equal(calls,1);
 await assert.rejects(()=>uploadSmoke(input,env,fake));assert.equal(calls,1);
 console.log("SMOKE_SCOPE_PASS 1 positive 5 refusals, NO_REAL_UPLOAD");
}finally{await fs.rm(root,{recursive:true,force:true})}
