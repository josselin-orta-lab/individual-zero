import fs from "node:fs/promises";
import {createReadStream} from "node:fs";
import path from "node:path";
import {fileURLToPath} from "node:url";
import {createHash} from "node:crypto";
async function shaFile(file,limit){
 const h=createHash("sha256");let size=0;
 for await(const b of createReadStream(file)){size+=b.length;invariant(size<=limit,"source exceeds bound");h.update(b)}
 return {size,digest:h.digest("hex")};
}
const invariant=(ok,msg)=>{if(!ok)throw new Error(msg)};
const reName=/^i3-return-v2-[1-9][0-9]*-attempt1-anchor-(primary|technical-repeat)-(corridor|rectangle)-b[35]-p[01]$/;
async function absent(p){try{await fs.lstat(p);return false}catch(e){if(e.code==="ENOENT")return true;throw e}}
export async function uploadSingle({name,source,receipt,runId,head},env,makeClient){
 const prefix="i3-return-v2-"+runId+"-attempt1-";
 const fallback=name===prefix+"fallback-raw";
 invariant(typeof name==="string"&&typeof runId==="string"&&/^[1-9][0-9]*$/.test(runId)&&(fallback||(reName.test(name)&&name.startsWith(prefix+"anchor-"))),"bad name or run");
 const file=fallback?"fallback.tar.gz":"anchor.json";
 const limit=fallback?1024**3+8*1024**2:16384;
 const zipLimit=fallback?1024**3+64*1024**2:131072;
 return uploadBound({name,source,receipt,runId,head,file,limit,zipLimit},env,makeClient);
}
export async function uploadSmoke({name,source,receipt,runId,head,kind},env,makeClient){
 invariant(typeof runId==="string"&&/^[1-9][0-9]*$/.test(runId)&&["anchor","archive"].includes(kind)
   &&name==="i3-custody-smoke-"+runId+"-attempt1-"+kind,"bad smoke binding");
 invariant(env.GITHUB_EVENT_NAME==="push","smoke push context required");
 const file=kind==="anchor"?"anchor.json":"fallback.tar.gz";
 return uploadBound({name,source,receipt,runId,head,file,limit:16384,zipLimit:131072},env,makeClient);
}
async function uploadBound({name,source,receipt,runId,head,file,limit,zipLimit},env,makeClient){
 invariant(/^[0-9a-f]{40}$/.test(head)&&env.GITHUB_ACTIONS==="true"&&env.GITHUB_REPOSITORY==="josselin-orta-lab/individual-zero"&&env.GITHUB_REF==="refs/heads/main"&&env.GITHUB_RUN_ATTEMPT==="1"&&env.GITHUB_RUN_ID===runId&&env.GITHUB_SHA===head,"wrong execution context");
 const service=new URL(env.ACTIONS_RESULTS_URL);
 invariant(service.protocol==="https:"&&service.hostname==="results-receiver.actions.githubusercontent.com"&&(!service.port||service.port==="443")&&!service.username&&!service.password&&!service.hash&&!service.search,"untrusted results endpoint");
 const root=await fs.realpath(env.RUNNER_TEMP);
 const parent=path.dirname(source);
 invariant(path.isAbsolute(source)&&path.basename(source)===file&&path.isAbsolute(receipt)&&receipt===path.join(parent,"sdk-receipt.json"),"invalid file paths");
 const actual=await fs.realpath(parent);
 invariant(actual===parent&&actual.startsWith(root+path.sep),"outside private runner temp");
 const s=await fs.lstat(source);invariant(s.isFile()&&!s.isSymbolicLink()&&s.size>0&&s.nlink===1&&s.size<=limit,"invalid source file");
 invariant(await absent(receipt),"receipt already exists");
 const before=await shaFile(source,limit);invariant(before.size===s.size,"source changed before upload");
 const client=await makeClient();
 const result=await client.uploadArtifact(name,[source],parent,{retentionDays:90,compressionLevel:0});
 invariant(Number.isSafeInteger(result.id)&&result.id>0&&Number.isSafeInteger(result.size)&&result.size>0&&result.size<=zipLimit&&typeof result.digest==="string"&&/^[0-9a-f]{64}$/.test(result.digest),"invalid SDK result");
 const after=await shaFile(source,limit),t=await fs.lstat(source);
 invariant(t.isFile()&&!t.isSymbolicLink()&&t.nlink===1&&t.ino===s.ino&&t.dev===s.dev&&after.digest===before.digest&&after.size===before.size,"staged source changed");
 const f=await fs.open(receipt,"wx",0o600);
 try{await f.writeFile(JSON.stringify({id:result.id,size:result.size,digest:result.digest})+"\n");await f.sync()}finally{await f.close()}
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 const [name,source,receipt,runId,head]=process.argv.slice(2);
 try{
  invariant(process.argv.length===7,"wrong argument count");
  await uploadSingle({name,source,receipt,runId,head},process.env,async()=>{const {DefaultArtifactClient}=await import("@actions/artifact");return new DefaultArtifactClient()})
 }catch{process.stderr.write("CUSTODY_UPLOAD_NOT_ACKNOWLEDGED\n");process.exitCode=1}
}
