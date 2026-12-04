(function(){
const tpl=document.getElementById('tpl');const root=document.getElementById('root');const comp=new Component();
function get(ctx,path){path=path.trim();if(path==='true')return true;if(path==='false')return false;return path.split('.').reduce((o,k)=>o==null?undefined:o[k],ctx);}
function interp(str,ctx){const w=str.match(/^\s*\{\{\s*([^}]+?)\s*\}\}\s*$/);if(w)return get(ctx,w[1]);return str.replace(/\{\{\s*([^}]+?)\s*\}\}/g,(m,p)=>{const v=get(ctx,p);return v==null?'':v;});}
function build(node,ctx,out){
 if(node.nodeType===3){out.appendChild(document.createTextNode(interp(node.nodeValue,ctx)));return;}
 if(node.nodeType!==1)return;
 const tag=node.tagName.toLowerCase();
 if(tag==='sc-for'){const list=interp(node.getAttribute('list'),ctx)||[];const as=node.getAttribute('as');list.forEach((it,i)=>{const c=Object.assign({},ctx,{[as]:it,$index:i});node.childNodes.forEach(ch=>build(ch,c,out));});return;}
 if(tag==='sc-if'){if(interp(node.getAttribute('value'),ctx))node.childNodes.forEach(ch=>build(ch,ctx,out));return;}
 const el=document.createElement(tag);
 for(const a of node.attributes){if(a.name.startsWith('hint-'))continue;
  if(a.name==='onclick'){const fn=interp(a.value,ctx);if(typeof fn==='function')el.addEventListener('click',e=>{e.preventDefault();fn();});continue;}
  el.setAttribute(a.name,interp(a.value,ctx));}
 node.childNodes.forEach(ch=>build(ch,ctx,el));out.appendChild(el);}
window.render=function(){const keep={};root.querySelectorAll('input,select').forEach(i=>{if(i.id)keep[i.id]=i.value;});const ctx=comp.renderVals();const frag=document.createDocumentFragment();tpl.content.childNodes.forEach(n=>build(n,ctx,frag));root.replaceChildren(frag);for(const k in keep){const e=document.getElementById(k);if(e)e.value=keep[k];}};
render();
})();
