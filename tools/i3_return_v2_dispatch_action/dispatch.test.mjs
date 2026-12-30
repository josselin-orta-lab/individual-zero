import {test} from 'node:test';
import assert from 'node:assert/strict';
import {childEnvironment,run} from './dispatch.mjs';
const repo='josselin-orta-lab/individual-zero';
const env={GITHUB_ACTIONS:'true',GITHUB_REPOSITORY:repo,GITHUB_EVENT_NAME:'workflow_dispatch',GITHUB_REF:'refs/heads/main',GITHUB_RUN_ATTEMPT:'1',GITHUB_WORKFLOW_REF:repo+'/.github/workflows/i3-return-v2-launcher-preflight.yml@refs/heads/main',GITHUB_RUN_ID:'321',GITHUB_SHA:'a'.repeat(40),GITHUB_WORKSPACE:'/workspace/fixture',RUNNER_TEMP:'/runner/temp',I3_CI_RUN:'123',I3_DELTA_ARTIFACT:'456',I3_DELTA_SHA256:'d'.repeat(64),I3_CONFIRMATION:'CONSUME_FROZEN_RETURN_V2_ONCE',GITHUB_TOKEN:'fictional-write',F1L_PROTECTION_AUDIT_TOKEN:'fictional-audit',ACTIONS_RUNTIME_TOKEN:'fictional-runtime',ACTIONS_RESULTS_URL:'https://results-receiver.actions.githubusercontent.com',PATH:'/usr/bin',OTHER_SECRET:'not-to-child',PYTHONPATH:'/untrusted'};
test('trusted Python launch, fixed arguments, no ambient extra credential',()=>{
 let invocations=0;run(env,env.GITHUB_WORKSPACE,'/usr/bin/node',(exe,args,opts)=>{invocations++;assert.equal(exe,'python');assert.deepEqual(args,['-B','-P','-m','tools.i3_return_v2_dispatch_action.entry']);assert.equal(opts.shell,false);assert.equal(opts.cwd,env.GITHUB_WORKSPACE);assert.equal(opts.env.PYTHONPATH,'/workspace/fixture/src:/workspace/fixture');assert.equal(opts.env.F1L_PROTECTION_AUDIT_TOKEN,'fictional-audit');assert.equal(opts.env.OTHER_SECRET,undefined);return {status:0,signal:null}});assert.equal(invocations,1);
});
test('all wrong contexts stop before subprocess and no automatic retry',()=>{
 let attempts=0;const spawn=()=>{attempts++;return {status:1}};
 for(const mod of [{GITHUB_EVENT_NAME:'pull_request'},{GITHUB_REF:'refs/heads/other'},{GITHUB_RUN_ATTEMPT:'2'},{I3_DELTA_ARTIFACT:'abc'},{I3_CI_RUN:'321'},{I3_CONFIRMATION:'yes'},{F1L_PROTECTION_AUDIT_TOKEN:'fictional-write'},{ACTIONS_RUNTIME_TOKEN:''}])assert.throws(()=>run({...env,...mod},env.GITHUB_WORKSPACE,'/usr/bin/node',spawn));
 assert.equal(attempts,0);assert.throws(()=>run(env,env.GITHUB_WORKSPACE,'/usr/bin/node',spawn));assert.equal(attempts,1);
});
