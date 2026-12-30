import path from "node:path";
import fs from "node:fs";
import {spawnSync} from "node:child_process";
import {fileURLToPath} from "node:url";
const need=(ok,msg)=>{if(!ok)throw new Error(msg)};
const FIXED_REPO="josselin-orta-lab/individual-zero";
const WORKFLOW=FIXED_REPO+"/.github/workflows/i3-return-v2-launcher-preflight.yml@refs/heads/main";
const AUTH="CONSUME_FROZEN_RETURN_V2_ONCE";
const KEYS=["GITHUB_ACTIONS","GITHUB_REPOSITORY","GITHUB_EVENT_NAME","GITHUB_REF","GITHUB_RUN_ATTEMPT","GITHUB_WORKFLOW_REF","GITHUB_RUN_ID","GITHUB_SHA","GITHUB_WORKSPACE","RUNNER_TEMP","ImageOS","ImageVersion","ACTIONS_RUNTIME_TOKEN","ACTIONS_RESULTS_URL","GITHUB_RETENTION_DAYS","GITHUB_SERVER_URL","GITHUB_TOKEN","F1L_PROTECTION_AUDIT_TOKEN","I3_CI_RUN","I3_DELTA_ARTIFACT","I3_DELTA_SHA256","I3_CONFIRMATION","PATH","HOME","TMPDIR","LANG","LC_ALL"];
export function childEnvironment(env,workspace,node){
  need(env.GITHUB_ACTIONS==="true"&&env.GITHUB_REPOSITORY===FIXED_REPO&&env.GITHUB_EVENT_NAME==="workflow_dispatch"&&env.GITHUB_REF==="refs/heads/main"&&env.GITHUB_RUN_ATTEMPT==="1"&&env.GITHUB_WORKFLOW_REF===WORKFLOW,"foreign dispatch");
  const pos=x=>typeof x==="string"&&/^[1-9][0-9]*$/.test(x);
  need(pos(env.GITHUB_RUN_ID)&&pos(env.I3_CI_RUN)&&env.I3_CI_RUN!==env.GITHUB_RUN_ID&&pos(env.I3_DELTA_ARTIFACT)&&/^[a-f0-9]{64}$/.test(env.I3_DELTA_SHA256)&&/^[a-f0-9]{40}$/.test(env.GITHUB_SHA)&&env.I3_CONFIRMATION===AUTH,"invalid exact dispatch input");
  let credentials=[env.GITHUB_TOKEN,env.F1L_PROTECTION_AUDIT_TOKEN,env.ACTIONS_RUNTIME_TOKEN];
  need(credentials.every(t=>typeof t==="string"&&t.length>0&&!/[\r\n]/.test(t))&&new Set(credentials).size===3,"distinct credentials required");
  need(path.isAbsolute(workspace)&&workspace===env.GITHUB_WORKSPACE&&path.isAbsolute(node),"workspace or node differs");
  const result=Object.fromEntries(KEYS.filter(k=>Object.hasOwn(env,k)).map(k=>[k,env[k]]));
  result.PYTHONPATH=path.join(workspace,"src")+path.delimiter+workspace;
  result.I3_DISPATCH_NODE=node;
  return result;
}
export function run(env,workspace,node,spawn=spawnSync){
  const child=childEnvironment(env,workspace,node);
  // No shell, no user-selected script, no environment dump; Python strips
  // credential variables immediately while keeping an explicit trusted copy.
  const result=spawn("python",["-B","-P","-m","tools.i3_return_v2_dispatch_action.entry"],{cwd:workspace,env:child,stdio:["ignore","inherit","inherit"],shell:false,timeout:50*60*1000});
  need(result.status===0&&!result.signal&&!result.error,"dispatcher stopped; reconcile before any future request");
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
  try{
    const actual=fs.realpathSync(process.env.GITHUB_WORKSPACE||"");
    const node=fs.realpathSync(process.execPath);
    run(process.env,actual,node);
  }catch{process.stderr.write("I3_RETURN_V2_DISPATCH_STOP_NO_RETRY\n");process.exitCode=1;}
}
