/* Головна «Князі й власники»: рядок років показує, де ви на лінії; рік у полі веде до власника. */
(function(){
'use strict';
var D=document,$=function(s,r){return[].slice.call((r||D).querySelectorAll(s));},calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
var nav=D.querySelector('.g-j');if(!nav)return;
var ol=nav.querySelector('ol'),L=$('a',nav).map(function(a){return{a:a,t:D.getElementById(a.hash.slice(1))};}),cur=null,wait=false;
function mark(){wait=false;var y=nav.getBoundingClientRect().bottom+90,c=null;L.forEach(function(l){if(l.t.getBoundingClientRect().top<=y)c=l;});
  if(c===cur)return;if(cur)cur.a.removeAttribute('aria-current');cur=c;if(c){c.a.setAttribute('aria-current','true');ol.scrollTo({left:c.a.offsetLeft-ol.offsetLeft-20,behavior:calm?'auto':'smooth'});}}
addEventListener('scroll',function(){if(!wait){wait=true;requestAnimationFrame(mark);}},{passive:true});mark();
var R=$('.g-r[data-a]');
function go(e,push){e.scrollIntoView({behavior:calm?'auto':'smooth'});}
function year(y){y=Math.max(1005,Math.min(1939,y));var f=R.filter(function(r){return y>=+r.dataset.a&&(y<+r.dataset.b||y===1939&&+r.dataset.b===1939);})[0];if(f){go(f);try{history.replaceState(null,'','#rik='+y);}catch(e){}}}
var f=nav.querySelector('form'),i=f.querySelector('input');
f.addEventListener('submit',function(e){e.preventDefault();if(i.value)year(+i.value);});i.addEventListener('change',function(){if(i.value)year(+i.value);});
/* давні адреси: #rik=1590 і #ep-plateri */
function hash(){var h=decodeURIComponent(location.hash.slice(1)),m=/^rik=(\d+)$/.exec(h),e={udilni:'udil',holshanski:'yurii-semenovych',dubrovytski:'yurii','dvi-polovyny':'podil',zastavy:'podil','dolskyi-vyshnevetski':'dolskyi',bzhostovski:'bzhostovski',plateri:'plateri'}[h.replace(/^ep-/,'')];
  if(m)year(+m[1]);else if(/^ep-/.test(h)&&e)D.getElementById(e).scrollIntoView();}
hash();addEventListener('hashchange',hash);
})();
