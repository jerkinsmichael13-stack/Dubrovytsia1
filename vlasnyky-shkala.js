/* Шкала часу: стрічка їде під голкою, угорі видно рік, державу й власника. Дані — у #tJ. */
(function(){
'use strict';
var D=document,I=function(i){return D.getElementById(i);},L=I('tL');if(!L)return;
var J=JSON.parse(I('tJ').textContent),Y=I('tY'),M=I('tM'),calm=matchMedia('(prefers-reduced-motion:reduce)').matches,FIN=2026.99;
var MIS=['січень','лютий','березень','квітень','травень','червень','липень','серпень','вересень','жовтень','листопад','грудень'];
var E=function(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});};
function x(y){var s=0;for(var i=0;i<J.m.length;i++){var m=J.m[i];if(y<=m[1])return s+Math.max(0,y-m[0])*m[2];s+=(m[1]-m[0])*m[2];}return s;}
function rik(p){for(var i=0;i<J.m.length;i++){var m=J.m[i],w=(m[1]-m[0])*m[2];if(p<=w)return m[0]+Math.max(0,p)/m[2];p-=w;}return FIN;}
/* роки, коли щось змінюється: до них ведуть кнопки */
var Z=J.d.map(function(d){return d[0];}).concat(J.v.map(function(v){return v[1];})).sort(function(a,b){return a-b;}).filter(function(v,i,a){return!i||v-a[i-1]>.02;});
var now=1600,kd=null,kv=null,B=[].slice.call(D.querySelectorAll('.t-y button'));
function karta(v,dva){var p={m:'Половина Марії',a:'Половина Анни'}[v[0]]||'',im=v[8]&&!dva;
  return'<div class="t-c t-c--'+v[0]+' t-c--r'+v[7]+(im?' t-c--i':'')+'"><div>'+(p?'<em>'+p+'</em>':'')+'<b>'+E(v[4])+'</b><time>'+E(v[5])+'</time><p>'+E(v[6])+'</p>'+(v[3]==='pislia-1939'?'':'<a href="#'+v[3]+'">'+(v[10]?'Читати, документів: '+v[10]:'Читати далі')+'</a>')+'</div>'+(im?'<img src="'+v[8]+'" alt="'+E(v[9])+'">':'')+'</div>';}
function show(y){now=y;var r=Math.floor(y+1e-6);if(D.activeElement!==Y||+Y.value!==r&&!typing)Y.value=r;
  M.textContent=y>=1914&&y<1922?MIS[Math.min(11,Math.floor((y-r)*12+1e-6))]+' '+r+' року':'';
  var d=J.d.filter(function(d){return y>=d[0]&&y<d[1];})[0]||J.d[J.d.length-1];
  if(d!==kd){kd=d;var t=I('tD');t.style.setProperty('--c',d[2]);t.innerHTML='<b>'+E(d[3])+'</b><strong>'+E(d[4])+'</strong><p>'+E(d[5])+'</p>';}
  var v=J.v.filter(function(v){return y>=v[1]&&y<v[2];}).sort(function(a,b){return'wma'.indexOf(a[0])-'wma'.indexOf(b[0]);}),k=v.map(function(a){return a[3];}).join();
  if(v.length>1&&v[0][0]==='w')v=[v[0]];
  if(k!==kv){kv=k;var b=I('tV');b.className='t-v t-v--'+v.length;b.innerHTML=v.map(function(a){return karta(a,v.length>1);}).join('');}
  I('tP').style.left=((y-1005)/1022*100)+'%';
  B[0].disabled=y<=1005.01;B[1].disabled=y>=1991.7;}
var typing=false,goal=null,raf=0;
function to(y,fast,T){y=Math.max(1005,Math.min(FIN,y));goal=y;cancelAnimationFrame(raf);var p=x(y)+.6;if(fast||calm){L.scrollLeft=p;show(y);return;}
  var a=L.scrollLeft,t0=performance.now();T=T||Math.min(1100,280+Math.abs(p-a)*.35);
  (function f(t){var k=Math.min(1,(t-t0)/T);k=1-Math.pow(1-k,3);L.scrollLeft=a+(p-a)*k;if(k<1)raf=requestAnimationFrame(f);else goal=y;})(t0);}
var w8=false;L.addEventListener('scroll',function(){if(w8)return;w8=true;requestAnimationFrame(function(){w8=false;var y=rik(L.scrollLeft);show(goal!==null&&Math.abs(x(goal)-L.scrollLeft)<1.5?goal:y);});},{passive:true});
/* мишею стрічку тягнуть, пальцем вона гортається сама */
var dr=null,moved=0,vel=0,lt=0;
L.addEventListener('pointerdown',function(e){cancelAnimationFrame(raf);goal=null;if(e.pointerType!=='mouse'||e.button)return;dr={x:e.clientX,s:L.scrollLeft};moved=0;vel=0;lt=e.timeStamp;});
addEventListener('pointermove',function(e){if(!dr)return;var d=e.clientX-dr.x;if(Math.abs(d)>4)L.classList.add('dr');moved=Math.max(moved,Math.abs(d));var s=dr.s-d,dt=Math.max(1,e.timeStamp-lt);vel=.7*vel+.3*(s-L.scrollLeft)/dt;lt=e.timeStamp;L.scrollLeft=s;});
addEventListener('pointerup',function(e){if(!dr)return;dr=null;L.classList.remove('dr');if(calm||e.timeStamp-lt>70)return;(function f(){vel*=.94;if(Math.abs(vel)<.02)return;L.scrollLeft+=vel*16;raf=requestAnimationFrame(f);})();});
L.addEventListener('dragstart',function(e){e.preventDefault();});
L.addEventListener('click',function(e){if(moved>5){e.preventDefault();moved=0;return;}if(e.target.closest('a'))return;to(rik(e.clientX-L.getBoundingClientRect().left-L.clientWidth/2+L.scrollLeft));},true);
L.addEventListener('keydown',function(e){var k={ArrowLeft:-1,ArrowRight:1,PageUp:-10,PageDown:10}[e.key];if(e.key==='Home')to(1005);else if(e.key==='End')to(FIN);else if(k)to(Math.floor((goal===null?now:goal)+1e-6)+k,true);else return;e.preventDefault();});
B.forEach(function(b){b.addEventListener('click',function(){var k=+b.dataset.k,y=goal===null?now:goal,n=k>0?Z.filter(function(z){return z>y+.02;})[0]:Z.filter(function(z){return z<y-.02;}).pop();if(n!==undefined)to(n);});});
Y.addEventListener('input',function(){typing=true;var v=+Y.value;if(v>=1005&&v<=2026)to(v+(v===2026?.5:.5*(v<1914||v>1921)));});
Y.addEventListener('blur',function(){typing=false;Y.value=Math.floor(now+1e-6);});Y.addEventListener('focus',function(){Y.select();});
Y.form.addEventListener('submit',function(e){e.preventDefault();Y.blur();});
/* смужка з усіма роками */
var O=I('tO'),od=false;function po(e){var r=O.getBoundingClientRect();to(1005+Math.max(0,Math.min(1,(e.clientX-r.left)/r.width))*1022,true);}
O.addEventListener('pointerdown',function(e){od=true;O.setPointerCapture(e.pointerId);cancelAnimationFrame(raf);po(e);});O.addEventListener('pointermove',function(e){if(od)po(e);});['pointerup','pointercancel'].forEach(function(t){O.addEventListener(t,function(){od=false;});});
addEventListener('resize',function(){to(now,true);});
function hash(){var m=/^#rik=(\d+)$/.exec(location.hash);if(m){to(+m[1]+.5,true);I('shkala').scrollIntoView();return true;}}
addEventListener('hashchange',hash);
if(!hash()){to(calm?1600.5:1552,true);if(!calm&&'IntersectionObserver'in window){var o=new IntersectionObserver(function(e){if(e[0].isIntersecting){o.disconnect();if(goal===1552)to(1600.5,false,2200);}},{threshold:.35});o.observe(L);}}
})();
