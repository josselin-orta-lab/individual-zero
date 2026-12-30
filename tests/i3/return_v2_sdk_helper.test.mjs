import fs from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import assert from "node:assert/strict";
import {uploadSingle} from "../../tools/i3_return_v2_sdk/helper.mjs";
const root=await fs.mkdtemp(path.join(os.tmpdir(),"i3-sdk-helper-"));
try{
 const head="a".repeat(40),runId="123456";
 const env={GITHUB_ACTIONS:"true",GITHUB_REPOSITORY:"josselin-orta-lab/individual-zero",GITHUB_REF:"refs/heads/main",GITHUB_RUN_ATTEMPT:"1",GITHUB_RUN_ID:runId,GITHUB_SHA:head,RUNNER_TEMP:root,ACTIONS_RESULTS_URL:"https://results-receiver.actions.githubusercontent.com/"};
 let calls=0;
 const name="i3-return-v2-"+runId+"-attempt1-anchor-primary-corridor-b3-p0";
 async function fixture(key){const dir=path.join(root,key);await fs.mkdir(dir);const source=path.join(dir,"anchor.json"),receipt=path.join(dir,"sdk-receipt.json");await fs.writeFile(source,"fictional anchor");return {name,source,receipt,runId,head}}
 const fake=async()=>({uploadArtifact:async(n,files,r,opts)=>{calls++;assert.equal(n,name);assert.deepEqual(files,[path.join(r,"anchor.json")]);assert.deepEqual(opts,{retentionDays:90,compressionLevel:0});return {id:99,size:121,digest:"b".repeat(64)}}});
 const first=await fixture("positive");
 await uploadSingle(first,env,fake);assert.deepEqual(JSON.parse(await fs.readFile(first.receipt,"utf8")),{id:99,size:121,digest:"b".repeat(64)});
 console.log("POSITIVE pinned contract, exactly one SDK invocation");
 async function denied(fn,label){await assert.rejects(fn);console.log("DENIED",label)}
 const before=calls;
 await denied(()=>uploadSingle(first,env,fake),"existing receipt");
 const bad=await fixture("bad");
 await denied(()=>uploadSingle(bad,{...env,GITHUB_RUN_ATTEMPT:"2"},fake),"attempt 2");
 await denied(()=>uploadSingle(bad,{...env,GITHUB_REPOSITORY:"other/repo"},fake),"wrong repository");
 await denied(()=>uploadSingle(bad,{...env,GITHUB_SHA:"c".repeat(40)},fake),"foreign SHA");
 await denied(()=>uploadSingle({...bad,name:"wrong"},env,fake),"unbound name");
 await denied(()=>uploadSingle({...bad,receipt:path.join(root,"other.json")},env,fake),"wrong path");
 await denied(()=>uploadSingle(bad,{...env,ACTIONS_RESULTS_URL:"https://example.invalid"},fake),"foreign endpoint");
 assert.equal(calls,before);
 const fail=await fixture("badack");await denied(()=>uploadSingle(fail,env,async()=>({uploadArtifact:async()=>({id:0,size:12,digest:"bad"})})),"malformed SDK response");
 await assert.rejects(fs.stat(fail.receipt));
 const mutated=await fixture("mutation");await denied(()=>uploadSingle(mutated,env,async()=>({uploadArtifact:async()=>{await fs.writeFile(mutated.source,"changed bytes");return {id:1,size:12,digest:"b".repeat(64)}}})),"source mutation");
 await assert.rejects(fs.stat(mutated.receipt));
 const f=await fixture("fallback");
 const right={...f,name:"i3-return-v2-"+runId+"-attempt1-fallback-raw",source:path.join(path.dirname(f.source),"fallback.tar.gz")};
 await fs.rename(f.source,right.source);
 let fallbackCalls=0;
 const ff=async()=>({uploadArtifact:async(n,files,r,opts)=>{fallbackCalls++;assert.equal(n,right.name);assert.deepEqual(files,[right.source]);assert.deepEqual(opts,{retentionDays:90,compressionLevel:0});return {id:100,size:131073,digest:"c".repeat(64)}}});
 await uploadSingle(right,env,ff);
 assert.deepEqual(JSON.parse(await fs.readFile(right.receipt,"utf8")),{id:100,size:131073,digest:"c".repeat(64)});
 await denied(()=>uploadSingle(right,env,ff),"repeat fallback");
 await denied(()=>uploadSingle({...bad,name:right.name},env,ff),"fallback with anchor filename");
 await denied(()=>uploadSingle({...right,name},env,fake),"anchor with fallback filename");
 assert.equal(fallbackCalls,1);
 console.log("PASS 2 positive 12 negatives, NO_REAL_UPLOAD");
}finally{await fs.rm(root,{recursive:true,force:true})}
