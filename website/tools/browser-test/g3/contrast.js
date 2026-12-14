(()=>{const parse=c=>{let m=c.match(/^rgba?\(([^)]+)\)/);if(m){const v=m[1].split(/[ ,/]+/).filter(Boolean).map(Number);return [v[0],v[1],v[2],v[3]??1]}m=c.match(/^color\(srgb ([^)]+)\)/);if(m){const v=m[1].split(/[ /]+/).map(Number);return [v[0]*255,v[1]*255,v[2]*255,v[3]??1]}return null};
const lum=([r,g,b])=>{const f=x=>{x/=255;return x<=.03928?x/12.92:((x+.055)/1.055)**2.4};return .2126*f(r)+.7152*f(g)+.0722*f(b)};
const cr=(a,b)=>{const A=lum(a),B=lum(b);return (Math.max(A,B)+.05)/(Math.min(A,B)+.05)};
const blend=(f,b)=>[0,1,2].map(i=>f[i]*f[3]+b[i]*(1-f[3])).concat(1);
let unparsed=0;
const bgOf=el=>{const st=[];let e=el;while(e&&e.nodeType===1){const c=parse(getComputedStyle(e).backgroundColor);if(c===null&&getComputedStyle(e).backgroundColor!=='transparent')unparsed++;if(c&&c[3]>0){st.push(c);if(c[3]>=1)break}e=e.parentElement}let base=st.length&&st[st.length-1][3]>=1?st.pop():(parse(getComputedStyle(document.documentElement).backgroundColor)||[255,255,255,1]);while(st.length)base=blend(st.pop(),base);return base};
const opac=el=>{let o=1,e=el;while(e&&e.nodeType===1){o*=+getComputedStyle(e).opacity;e=e.parentElement}return o};
const fails=[];let n=0;const seen=new Set();
const w=document.createTreeWalker(document.querySelector('main')||document.body,NodeFilter.SHOW_TEXT);
while(w.nextNode()){const t=w.currentNode;if(!t.textContent.trim())continue;const el=t.parentElement;if(seen.has(el))continue;seen.add(el);
 if(el.closest('.sr-only,[aria-hidden=true] .sr-only,svg,nav,[hidden]'))continue;if(el.checkVisibility&&!el.checkVisibility({checkVisibilityCSS:true}))continue;
 const r=el.getBoundingClientRect();if(!r.width||!r.height)continue;const cs=getComputedStyle(el);let fg=parse(cs.color);if(!fg){unparsed++;continue}
 const bg=bgOf(el);const o=opac(el);fg=[fg[0],fg[1],fg[2],fg[3]*o];const c=cr(blend(fg,bg),bg);n++;
 const fs=parseFloat(cs.fontSize),fw=+cs.fontWeight;const need=(fs>=24||(fs>=18.66&&fw>=700))?3:4.5;
 if(c<need-0.02)fails.push((el.closest('section')?.id||el.closest('footer')?'footer':'?')+' '+el.tagName.toLowerCase()+'.'+(el.className.baseVal??el.className).toString().split(' ')[0]+' "'+t.textContent.trim().slice(0,28)+'" '+c.toFixed(2)+' '+fs+'px'+(o<1?' op'+o.toFixed(2):''))}
return {checked:n,fails:fails.length,unparsed,examples:fails.slice(0,20)}})()
