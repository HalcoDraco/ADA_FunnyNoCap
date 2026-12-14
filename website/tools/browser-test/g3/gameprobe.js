(async()=>{const sl=ms=>new Promise(r=>setTimeout(r,ms));const out={};
const games=[['s00','#s00 astro-island'],['s07','#s07 .bang, #s07 [class*=bang]'],['s08','#s08 [class*=game]']];
for(const [id,sel] of games){const T=[];let root=document.querySelector(sel);if(!root){out[id]={missing:sel};continue}
root=root.closest('astro-island')||root;root.scrollIntoView({block:'center'});await sl(1500);
for(let round=0;round<9;round++){const opt=[...root.querySelectorAll('.option')].find(o=>o.offsetParent&&o.getAttribute('aria-disabled')!=='true');if(!opt){T.push('noopt');break}
 const ansBefore=[...root.querySelectorAll('[aria-live]')].map(e=>e.textContent.trim()).join('|');
 opt.focus();opt.click();await sl(450);const a=document.activeElement;
 const live=[...root.querySelectorAll('[aria-live]')].map(e=>e.textContent.trim()).filter(Boolean);
 const st={r:round,liveBefore:!!ansBefore,focusKept:a===opt,dis:opt.getAttribute('aria-disabled'),live:live.length};
 const nxt=[...root.querySelectorAll('button')].find(b=>b.offsetParent&&/^(Next|See your score)/.test(b.textContent.trim()));
 if(!nxt){st.end=(document.activeElement.className||document.activeElement.tagName).toString().slice(0,30);T.push(st);break}
 nxt.focus();nxt.click();await sl(450);const b=document.activeElement;st.afterNext=(b.className||b.tagName).toString().split(' ')[0]+(b.matches('.option')?'(option)':'');
 if(b.matches('.score,[tabindex="-1"]')){st.end=st.afterNext;T.push(st);break}T.push(st)}
out[id]=T}
return out})()
