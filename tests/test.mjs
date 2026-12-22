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
console.log('Passed')
