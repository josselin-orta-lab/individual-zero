import fs from "node:fs/promises";
import path from "node:path";
import {gzipSync} from "node:zlib";
import {uploadSmoke} from "./helper.mjs";
const need=(ok,msg)=>{if(!ok)throw new Error(msg)};
const allowed=new Set(["ACTIONS_RUNTIME_TOKEN","ACTIONS_RESULTS_URL","GITHUB_RETENTION_DAYS",
 "GITHUB_SERVER_URL","GITHUB_WORKSPACE","GITHUB_ACTIONS","GITHUB_REPOSITORY",
 "GITHUB_REF","GITHUB_RUN_ATTEMPT","GITHUB_RUN_ID","GITHUB_SHA","RUNNER_TEMP","GITHUB_EVENT_NAME",
 "PATH","HOME","TMPDIR","LANG","LC_ALL"]);
const env=Object.fromEntries(Object.entries(process.env).filter(([k])=>allowed.has(k)));
const runId=env.GITHUB_RUN_ID,head=env.GITHUB_SHA;
need(env.GITHUB_EVENT_NAME==="push"&&env.GITHUB_REF==="refs/heads/main"&&env.GITHUB_RUN_ATTEMPT==="1"
  &&/^[1-9][0-9]*$/.test(runId)&&/^[0-9a-f]{40}$/.test(head)
  &&env.GITHUB_REPOSITORY==="josselin-orta-lab/individual-zero"&&env.GITHUB_ACTIONS==="true","bad smoke run");
need(typeof env.ACTIONS_RUNTIME_TOKEN==="string"&&env.ACTIONS_RUNTIME_TOKEN.length>0,"runtime credential absent");
// This is an isolated local JavaScript action process, not a workflow env export.
for(const key of Object.keys(process.env))if(!allowed.has(key))delete process.env[key];
process.env.ACTIONS_ARTIFACT_UPLOAD_CONCURRENCY="1";
process.env.ACTIONS_ARTIFACT_UPLOAD_TIMEOUT_MS="30000";
const {DefaultArtifactClient}=await import("@actions/artifact");
const temp=await fs.realpath(env.RUNNER_TEMP),root=path.join(temp,"i3-custody-smoke-"+runId);
await fs.mkdir(root,{mode:0o700});
const canonical=Buffer.from(JSON.stringify({schema:"i3-custody-smoke/v1",run_id:runId,head,authority:"NONE",native:"NOT_RUN"})+"\n");
function archive(body){
 const header=Buffer.alloc(512), put=(v,start,len)=>header.write(v,start,len,"ascii");
 put("SMOKE.json",0,100);put("0000600\0",100,8);put("0000000\0",108,8);put("0000000\0",116,8);
 put(body.length.toString(8).padStart(11,"0")+"\0",124,12);put("00000000000\0",136,12);
 header.fill(32,148,156);put("0",156,1);put("ustar\0",257,6);put("00",263,2);
 const checksum=header.reduce((a,b)=>a+b,0);put(checksum.toString(8).padStart(6,"0")+"\0 ",148,8);
 return gzipSync(Buffer.concat([header,body,Buffer.alloc((512-body.length%512)%512+1024)]),{level:0});
}
const contents=[["anchor","anchor.json",canonical],["archive","fallback.tar.gz",archive(canonical)]];
for(const [kind,file,body] of contents){
 const dir=path.join(root,kind);await fs.mkdir(dir,{mode:0o700});
 const source=path.join(dir,file),receipt=path.join(dir,"sdk-receipt.json");
 await fs.writeFile(source,body,{flag:"wx",mode:0o600});
 await uploadSmoke({name:"i3-custody-smoke-"+runId+"-attempt1-"+kind,source,receipt,runId,head,kind},env,async()=>new DefaultArtifactClient());
}
console.log("SMOKE_TWO_ARTIFACTS_ACKNOWLEDGED_NO_NATIVE");
