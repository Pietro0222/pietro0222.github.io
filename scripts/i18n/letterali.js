// Elenca le stringhe (letterali e parti di template) del codice di HOLOMAP con la loro posizione nel file.
// cmp=true: la stringa e' usata per confronti o come chiave (===, switch, startsWith/includes/indexOf, chiavi di oggetti, .get/.has):
// va lasciata com'e' finche' anche i dati non sono tradotti, altrimenti la mappa smette di riconoscerli.
// Uso: node letterali.js <index.html>   -> JSON su stdout
const acorn=require('acorn'),walk=require('acorn-walk'),fs=require('fs');
const html=fs.readFileSync(process.argv[2],'utf8');const out=[];
const re=/<script([^>]*)>([\s\S]*?)<\/script>/g;let m;
const CMP_OPS=new Set(['==','===','!=','!==']),CMP_FN=new Set(['startsWith','endsWith','includes','indexOf','lastIndexOf','get','has','set','delete','localeCompare','split']);
function isCmp(anc){const n=anc[anc.length-1],p=anc[anc.length-2],g=anc[anc.length-3];if(!p)return false;
  if(p.type==='BinaryExpression'&&CMP_OPS.has(p.operator))return true;
  if(p.type==='SwitchCase'&&p.test===n)return true;
  if(p.type==='Property'&&p.key===n)return true;
  if(p.type==='MemberExpression'&&p.property===n&&p.computed)return true;
  if(p.type==='CallExpression'&&p.arguments.includes(n)&&p.callee.type==='MemberExpression'&&p.callee.property&&CMP_FN.has(p.callee.property.name))return true;
  if(p.type==='ArrayExpression'&&g&&g.type==='CallExpression'&&g.callee.type==='MemberExpression'&&g.callee.property&&g.callee.property.name==='includes'&&g.callee.object===p)return true;
  if(p.type==='ArrayExpression'&&g&&g.type==='NewExpression'&&g.callee.name==='Set')return true;
  return false}
while((m=re.exec(html))){
  const attrs=m[1],code=m[2],base=m.index+('<script'+attrs+'>').length;
  if(/ld\+json/.test(attrs)||/three\.js r128/.test(code.slice(0,200)))continue;
  let ast;try{ast=acorn.parse(code,{ecmaVersion:2022,sourceType:'script',allowReturnOutsideFunction:true})}catch(e){console.error('parse',base,e.message);process.exit(2)}
  walk.fullAncestor(ast,(n,st,anc)=>{
    if(n.type==='Literal'&&typeof n.value==='string')out.push({s:base+n.start,e:base+n.end,q:code[n.start],val:n.value,cmp:isCmp(anc)});
    if(n.type==='TemplateElement')out.push({s:base+n.start,e:base+n.end,q:'`',val:n.value.cooked,cmp:false});
    // le chiavi letterali degli oggetti ({'Luna':...}) non vengono visitate da acorn-walk: aggiunte qui come confronti
    if(n.type==='ObjectExpression')for(const p of n.properties)if(p.type==='Property'&&!p.computed&&p.key.type==='Literal'&&typeof p.key.value==='string')
      out.push({s:base+p.key.start,e:base+p.key.end,q:code[p.key.start],val:p.key.value,cmp:true});
  });
}
process.stdout.write(JSON.stringify(out));
