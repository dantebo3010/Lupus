import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import vm from 'node:vm'
const html=readFileSync(new URL('../src/index.html',import.meta.url),'utf8')
const elements={}
const canvas={clientWidth:360,getContext:()=>new Proxy({},{get:()=>()=>{}})}
const document={
  getElementById:id=>elements[id]??={insertAdjacentHTML(_,s){
    const [,key,value]=s.match(/range" id="(\w+)".*value="([.\d]+)"/)
    elements[key]={value}
  }},
  querySelectorAll:()=>[canvas,canvas],
  createElement:()=>({click(){elements.download=decodeURIComponent(this.href)}})
}
const ctx=vm.createContext({document,window:{},devicePixelRatio:1,getComputedStyle:()=>({color:'black'})})
for(const [,js] of html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g))vm.runInContext(js,ctx)
const p=vm.runInContext('Object.fromEntries(fields.map(([k,,v])=>[k,v]))',ctx)
const run=(changes={},steps)=>ctx.simulate({...p,...changes},steps)
assert.equal(run().length,31)
assert(run({wolves:0,elk:p.capacity}).every(([,e,w])=>e===p.capacity&&w===0))
assert(run({elk:0}).every(([t,e,w])=>e===0&&Math.abs(w-p.wolves*Math.exp(-p.loss*t))<1e-8))
const fine=run({},104)
for(const [t,e,w] of run()){
  assert(Math.abs(e/fine[t][1]-1)<.01)
  assert(Math.abs(w/fine[t][2]-1)<.01)
}
elements.wolves.value=0
elements.controls.oninput()
elements.save.onclick()
assert.equal(elements.download.split('\n').length,32)
assert(elements.download.split('\n').slice(1).every(row=>{
 const [,e,w,b]=row.split(',')
 return e===b&&w==='0'
}))
elements.reset.onclick()
assert.equal(elements.wolves.value,p.wolves)

// Use the simulator's own JS and the production Python stepper for every year.
const {execFileSync} = await import('node:child_process')
const cases = [p, {...p, wolves:0}, {...p, elk:0},
               {...p, elk:2400, wolves:37, growth:.09, capacity:9800, kills:17, loss:.29}]
const python = execFileSync('python3', ['-c', `
import json, sys
from src.model import advance
results = []
for p in json.load(sys.stdin):
    state = p['elk'], p['wolves']
    params = p['growth'], p['capacity'], p['kills'], p['loss']
    trajectory = [state]
    for _ in range(30):
        state = advance(state, params)
        trajectory.append(state)
    results.append(trajectory)
print(json.dumps(results, allow_nan=False))
`], {input:JSON.stringify(cases), cwd:new URL('../', import.meta.url)})
const trajectories = JSON.parse(python)
for (const [i, params] of cases.entries()) {
  for (const [year, elk, wolves] of run(params)) {
    for (const [species, actual] of [elk, wolves].entries()) {
      const expected = trajectories[i][year][species]
      assert(Math.abs(actual-expected) <= 1e-9*Math.max(1,expected),
             `Simulator mismatch in case ${i}, year ${year}, species ${species}`)
    }
  }
}
console.log('Simulator controls, CSV and 30-year Python comparisons passed')
