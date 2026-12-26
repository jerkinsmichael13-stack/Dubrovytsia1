/* Головна «Князі й власники»: рядок імен показує, де ви на лінії. */
(function(){
'use strict';
var D=document,$=function(s,r){return[].slice.call((r||D).querySelectorAll(s));},calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
var nav=D.querySelector('.g-j');if(!nav)return;
var ol=nav.querySelector('ol'),L=$('a',nav).map(function(a){return{a:a,t:D.getElementById(a.hash.slice(1))};}),cur=null,wait=false;
function mark(){wait=false;var y=nav.getBoundingClientRect().bottom+90,c=null;L.forEach(function(l){if(l.t.getBoundingClientRect().top<=y)c=l;});
  if(c===cur)return;if(cur)cur.a.removeAttribute('aria-current');cur=c;if(c){c.a.setAttribute('aria-current','true');ol.scrollTo({left:c.a.offsetLeft-ol.offsetLeft-20,behavior:calm?'auto':'smooth'});}}
addEventListener('scroll',function(){if(!wait){wait=true;requestAnimationFrame(mark);}},{passive:true});mark();
/* давні адреси #ep-plateri; рік #rik=1590 розбирає vlasnyky-shkala.js */
function hash(){var h=decodeURIComponent(location.hash.slice(1)),e={udilni:'udil',holshanski:'yurii-semenovych',dubrovytski:'yurii','dvi-polovyny':'podil',zastavy:'podil','dolskyi-vyshnevetski':'dolskyi',bzhostovski:'bzhostovski',plateri:'plateri'}[h.replace(/^ep-/,'')];
  if(/^ep-/.test(h)&&e)D.getElementById(e).scrollIntoView();}
hash();addEventListener('hashchange',hash);
})();
