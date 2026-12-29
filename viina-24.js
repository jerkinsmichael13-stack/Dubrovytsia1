(function(){
'use strict';
var G=window.EPGEO, $=function(s){return document.querySelector(s)};
var mobile=matchMedia('(max-width:860px)').matches, still=matchMedia('(prefers-reduced-motion:reduce)').matches;
var NS='http://www.w3.org/2000/svg';

/* ---------- основа карти: ліси, болота, води ---------- */
function style(){
  var src='ofm', f=function(id,layer,filter,paint,extra){var o={id:id,type:'fill',source:src,'source-layer':layer,paint:paint};if(filter)o.filter=filter;return Object.assign(o,extra||{})};
  var ln=function(id,layer,filter,paint,extra){var o=f(id,layer,filter,paint,extra);o.type='line';return o};
  var z=function(a,b){return['interpolate',['linear'],['zoom'],8,a,14,b]};
  return {version:8,glyphs:'https://tiles.openfreemap.org/fonts/{fontstack}/{range}.pbf',
  sources:{ofm:{type:'vector',url:'https://tiles.openfreemap.org/planet'},
    orig:{type:'image',url:window.EPMAP||'nd44/karta.webp',coordinates:G.corners}},
  layers:[
    {id:'bg',type:'background',paint:{'background-color':'#eeeadb'}},
    f('grass','landcover',['==',['get','class'],'grass'],{'fill-color':'#e0e2c6'}),
    f('wood','landcover',['==',['get','class'],'wood'],{'fill-color':'#c2cca8','fill-antialias':false}),
    f('wet','landcover',['==',['get','class'],'wetland'],{'fill-color':'#d3dfd0'}),
    f('wetp','landcover',['==',['get','class'],'wetland'],{'fill-pattern':'bog'}),
    f('res','landuse',['==',['get','class'],'residential'],{'fill-color':'#d8ccb2'}),
    f('water','water',null,{'fill-color':'#8fb6c4'}),
    ln('stream','waterway',['!=',['get','class'],'river'],{'line-color':'#8fb6c4','line-width':z(.3,1.4)},{minzoom:10}),
    ln('river','waterway',['==',['get','class'],'river'],{'line-color':'#7faabb','line-width':z(1.2,7)}),
    ln('road','transportation',['in',['get','class'],['literal',['primary','secondary','tertiary','trunk','minor']]],{'line-color':'#b3a68a','line-width':z(.5,3)}),
    ln('track','transportation',['in',['get','class'],['literal',['track','path']]],{'line-color':'#b3a68a','line-width':.8,'line-dasharray':[3,2]},{minzoom:11}),
    ln('rail','transportation',['==',['get','class'],'rail'],{'line-color':'#4a4438','line-width':z(1.5,4)}),
    ln('raild','transportation',['==',['get','class'],'rail'],{'line-color':'#eeeadb','line-width':z(.7,2),'line-dasharray':[4,4]}),
    f('bld','building',null,{'fill-color':'#8d8069'},{minzoom:12.5}),
    {id:'orig',type:'raster',source:'orig',layout:{visibility:'none'},paint:{'raster-opacity':.92,'raster-fade-duration':0}}
  ]};
}
function bog(){ // умовний знак болота, як на старих топокартах
  var c=document.createElement('canvas');c.width=c.height=44;var x=c.getContext('2d');x.strokeStyle='#5f8f8a';x.lineWidth=1.6;
  [[4,10],[26,32]].forEach(function(p){x.beginPath();x.moveTo(p[0],p[1]);x.lineTo(p[0]+14,p[1]);x.moveTo(p[0]+3,p[1]-4);x.lineTo(p[0]+11,p[1]-4);x.stroke()});
  return x.getImageData(0,0,44,44);
}

/* ---------- підписи сіл ---------- */
var V={ // назва:[lon,lat,dx,dy,anchor,клас]
 'Дубровиця':[26.5661,51.5709,14,6,'start','town'],
 'Золоте':[26.4808,51.6721,0,-12,'middle'],'Озерськ':[26.4198,51.7189,0,-10,'middle'],
 'Заморочення':[G.zamor[0],G.zamor[1],-9,4,'end'],'Острівці':[26.4933,51.5913,6,-8,'start'],
 'Мочулище':[26.4843,51.5887,-8,14,'end'],'Крупове':[26.4864,51.5642,0,18,'middle'],
 'Воробин':[G.worobin[0],G.worobin[1],8,4,'start'],'Селець':[26.5971,51.6196,8,4,'start'],
 'Колки':[26.6257,51.5901,8,4,'start'],'Людинь':[26.5615,51.6869,0,-10,'middle'],
 'Висоцьк':[26.6602,51.7237,9,4,'start'],'Бродець':[26.6536,51.7618,9,4,'start'],
 'Тумень':[26.6509,51.7894,0,-10,'middle'],'Бухличі':[26.7693,51.7976,0,18,'middle'],
 'Городище':[26.7013,51.7994,0,-10,'middle'],'Удрицьк':[26.7222,51.7401,9,4,'start'],
 'Городна':[26.4985,51.8711,9,4,'start'],'Річиця':[26.5564,51.7638,0,-12,'middle'],
 'Лютинськ':[26.6194,51.6564,9,4,'start']
};

/* ---------- що показано на кожному кроці ---------- */
var ll=function(a,b){return[a,b]};
var DEF=[ // радянська оборона за картою 77-го корпусу: лінія, «свій» бік
 {p:G.s_dubr_n,own:ll(26.567,51.571)},{p:G.s_dubr_s,own:ll(26.567,51.560)}
];
var NORTH=[{p:G.s_tumen,own:ll(26.70,51.765)},{p:G.s_brodets,own:ll(26.70,51.73)},{p:G.s_bukhlychi,own:ll(26.81,51.79)},
 {p:G.s_zhechytsia,own:ll(26.575,51.766)}];
var OUT=[{p:G.s_liudyn,own:ll(26.575,51.678)},{p:G.s_puznia,own:ll(26.556,51.668)}];
var ZOL=[{p:G.s_zolote_n,own:ll(26.481,51.668)},{p:G.s_zolote_s,own:ll(26.487,51.672)}];
var GER17=[G.g_pos17a,G.g_pos17b,G.g_pos17c].map(function(p){return{p:p,own:ll(26.50,51.583),side:'ger'}});

var u=function(t,at,c,dx,dy,an){return{t:t,at:at,c:c||'',dx:dx||0,dy:dy||0,an:an||'middle'}};
var STEPS=[
{key:'eve',when:'21–23 лютого',title:'Напередодні',bounds:[[26.40,51.505],[26.80,51.88]],
 def:DEF.concat(NORTH,OUT,ZOL),
 units:[u('німці',[26.4985,51.8711],'blue',-12,4,'end'),u('1107-й полк',[26.567,51.571],'red',16,30,'start'),
   u('397-ма дивізія',[26.722,51.768],'red',0,0),u('партизани',[26.4933,51.5913],'red',-10,-22,'end')],
 dots:[{at:[26.4933,51.5913],k:'part'}],
 text:['Дубровиця від січня радянська, але фронт проходить близько: Городна, Столін і станція Горинь у німців.',
  '22 лютого 328-ма стрілецька дивізія пішла з-під Сарн на Стир. Під містом лишилися один її полк, 1107-й, і одна батарея. Північніше стоїть 397-ма дивізія. В Острівцях від 13 лютого стоять партизани.',
  'Радянський штаб знав, що в Городній стоїть кавалерійський полк «Центр», і нарахував там до тисячі козаків.']},
{key:'plan',when:'21 лютого',title:'План німців',bounds:[[26.385,51.545],[26.60,51.69]],
 def:DEF.concat(ZOL),
 arrows:[{p:G.plan_e,c:'blue',dash:1},{p:G.plan_w,c:'blue',dash:1},{p:G.plan_z,c:'blue',dash:1}],
 units:[u('6.30',G.zamor,'blue',12,22,'start'),u('8.30',[26.492,51.603],'blue',14,-16,'start'),u('I дивізіон',G.plan_e[7],'blue',12,-4,'start'),
  u('III дивізіон',G.plan_w[5],'blue',-12,0,'end'),u('взвод',G.plan_z[4],'blue',8,-6,'start')],
 text:['Кавалерійський полк «Центр» мав двома лісовими дорогами вийти від Заморочення на Острівці й Мочулище. Звідти, з семи кілометрів, випустити по Дубровиці 500 снарядів і до вечора відійти.',
  'Золоте план велів обійти. Командування корпусу дозволило, якщо трапиться нагода, увірватися в саме місто.']},
{key:'zolote',when:'24 лютого, 8.00–10.20',title:'Бій за Золоте',bounds:[[26.385,51.625],[26.69,51.735]],
 def:ZOL.concat(OUT),
 arrows:[{p:G.i_north,c:'blue',w:13},{p:G.iii_north,c:'blue',w:12},{p:G.co9,c:'red',w:7,d:.45}],
 units:[u('I дивізіон',G.i_north[1],'blue',12,-4,'start'),u('III дивізіон',G.iii_north[1],'blue',-10,-6,'end'),
  u('9-та рота відходить',G.co9[5],'red',0,22),u('напад УПА',G.upa,'upa',8,-12,'start'),u('10.10 Золоте взято',[26.4808,51.6721],'blue',-14,28,'end'),
  u('10.20 бомби',[26.6602,51.7237],'fire',0,30)],
 dots:[{at:G.upa,k:'upa'},{at:[26.6602,51.7237],k:'fire'}],
 text:['День почався із Золотого, яке за планом збиралися обійти: I дивізіон атакував село і о 10.10 узяв його. III дивізіон ішов через Озерськ на Заморочення.',
  '9-та рота 1107-го полку відійшла. Дорогою на неї напали повстанці: за звітом загону УПА, не більш як десять осіб.',
  'Близько 10.20 німецькі пікірувальники бомбили Висоцьк.']},
{key:'ostr',when:'24 лютого, 13.15–14.00',title:'Острівці й Мочулище',bounds:[[26.39,51.54],[26.60,51.68]],
 def:DEF,
 arrows:[{p:G.i_ostr,c:'blue',w:10},{p:G.iii_moch,c:'blue',w:10},{p:G.part,c:'red',w:5,d:.5}],
 units:[u('I дивізіон',G.i_ostr[9],'blue',12,0,'start'),u('III дивізіон',G.iii_moch[6],'blue',-12,0,'end'),
  u('13.35',[26.4933,51.5913],'blue',10,-30,'start'),u('14.00',[26.4843,51.5887],'blue',-12,-12,'end'),
  u('міст зруйнований',G.bridge,'',-4,24,'middle'),u('партизани відходять',G.part[2],'red',0,-14),u('1107-й полк',[26.567,51.571],'red',14,34,'start')],
 dots:[{at:G.bridge,k:'x'}],
 text:['I дивізіон о 13.35 узяв Острівці з півночі, III дивізіон о 14.00 — Мочулище із заходу. Це на п’ять годин пізніше, ніж стояло на карті плану.',
  'Танки не пройшли: міст за 4 км на захід від Мочулища був зруйнований, машини грузли в болоті.',
  'Партизани відійшли з Острівців у місто й зайняли оборону разом із червоноармійцями.']},
{key:'att',when:'24 лютого, 15.11–18.00',title:'Наступ на місто',bounds:[[26.458,51.545],[26.622,51.605]],
 def:DEF.concat(GER17,[{p:G.g_krupove,own:ll(26.46,51.58),side:'ger',faint:1}]),
 arrows:[{p:G.att1,c:'blue',w:15},{p:G.cover,c:'blue',w:9,d:.3},
   {p:[[26.536,51.590],[26.5635,51.5728]],c:'fire',dash:1,d:.5},{p:[[26.536,51.590],[26.590,51.5605]],c:'fire',dash:1,d:.55}],
 units:[u('I дивізіон',G.att1[3],'blue',0,-18),u('III дивізіон прикриває',G.cover[3],'blue',12,6,'start'),u('1107-й полк',[26.5535,51.5555],'red',16,8,'start'),
  u('гармати',[26.536,51.590],'blue',0,-14),u('німці о 14.00',G.g_krupove[2],'blue',-12,0,'end'),
  u('рубіж перед наступом',G.g_pos17a[0],'blue',6,-10,'start'),u('станція горить',G.station,'fire',14,18,'start'),u('місто горить',[26.566,51.571],'fire',20,4,'start')],
 dots:[{at:[26.536,51.590],k:'gun'},{at:[26.5655,51.5705],k:'fire',r:22},{at:[26.563,51.5755],k:'fire',r:13},{at:G.station,k:'fire',r:16}],
 text:['О 15.11 I дивізіон пішов на Дубровицю, III прикривав із півдня. На радянській карті біля Острівців і Крупового на 14.00 показано до батальйону німців. 1107-й полк тримав дві дуги оборони на західному боці міста.',
  'Гармати запалили місто й станцію. О 17.45 німецький полк радирував:',
  {q:'«Противник уперто обороняє Дубровицю».'},
  'Близько 18.00 наступ зупинився. За німецьким донесенням, дійшли до західного краю міста; за журналом 47-ї армії, були за 2 км від нього.']},
{key:'night',night:1,when:'25–26 лютого',title:'Німці відходять',bounds:[[26.385,51.55],[26.625,51.70]],
 def:DEF,
 arrows:[{p:G.ret1,c:'blue',w:8},{p:G.ret2,c:'blue',w:8},
  {p:[[26.5615,51.6869],[26.533,51.681],[26.505,51.675],[26.489,51.6725]],c:'red',w:8,d:.55},
  {p:[G.worobin,[26.548,51.598],[26.522,51.593],[26.500,51.5915]],c:'red',w:8,d:.55}],
 units:[u('з Людиня на Золоте',[26.533,51.681],'red',0,-14),u('з Воробина на Острівці',[26.535,51.5955],'red',0,-14),
  u('німці відходять',G.ret1[4],'blue',12,0,'start')],
 text:['Уночі німці відійшли: о 1.00 залишили Крупове, до 6.00 їх уже не було в Мочулищі й Острівцях.',
  '25 лютого батальйони 447-го і 1107-го полків пішли на Золоте з двох боків. Уночі проти 26-го Золоте очистили. За словами жителів, німці спалили там 60% будівель і міст посеред села та забрали всю худобу.',
  {losses:1}]}
];
var LOSSES='<table class="los"><tr><td>1107-й полк, 24–25 лютого</td><td>18 убитих, 10 поранених</td></tr><tr><td>Партизанський загін імені Молотова, за командиром Хабинцем</td><td>19 убитих, 3 поранені</td></tr><tr><td>Німецький полк, за власним донесенням</td><td>2 убиті, 21 поранений, 1 зниклий</td></tr></table>'+
'<details><summary>Загиблі, яких названо на ім’я</summary><p>1107-й полк: Аврамич Сергей, Алиев Имрат, Астахов Меркурий, Конончук Георгий, Микиша Николай, Семенов Иван, Скляр Николай, Черненко Мефодий, Шахмалиев Шамиль, Шугайло Ефим (імена, як у базі «Память народа»).</p><p>Партизани: Антон Харкевич з Озер, Петро Яворович з Озер, Іван Годунко, Дем’ян Калюш, Анатолій Главинський із Дубровиці.</p></details>';

/* ---------- карта ---------- */
var map=new maplibregl.Map({container:'map',style:style(),bounds:STEPS[0].bounds,attributionControl:false,dragRotate:false,pitchWithRotate:false,minZoom:8,maxZoom:14.5});
window.__m=map;
map.addControl(new maplibregl.AttributionControl({compact:true}),'bottom-right');
map.on('styleimagemissing',function(e){if(e.id==='bog'&&!map.hasImage('bog'))map.addImage('bog',bog(),{pixelRatio:2})});
map.touchZoomRotate.disableRotation();
map.once('load',function(){var a=$('.maplibregl-ctrl-attrib');if(a){a.classList.remove('maplibregl-compact-show');a.removeAttribute('open')}});

var ov=$('#ov'), cur=0, t0=0, grow=1;
function el(n,a,p){var e=document.createElementNS(NS,n);for(var k in a)e.setAttribute(k,a[k]);(p||ov).appendChild(e);return e}
function P(c){var q=map.project([c[0],c[1]]);return[q.x,q.y]}
function css(n){return getComputedStyle($('#stage')).getPropertyValue(n).trim()}
function smooth(pts){ // Catmull-Rom
  var o=[];for(var i=0;i<pts.length-1;i++){var a=pts[i-1]||pts[i],b=pts[i],c=pts[i+1],d=pts[i+2]||c;
    for(var s=0;s<8;s++){var t=s/8,t2=t*t,t3=t2*t;o.push([0,1].map(function(k){return .5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t2+(3*b[k]-a[k]-3*c[k]+d[k])*t3)}))}}
  o.push(pts[pts.length-1]);return o;
}
function cut(pts,frac){var L=[0];for(var i=1;i<pts.length;i++)L.push(L[i-1]+Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]));
  var lim=L[L.length-1]*frac,o=[pts[0]],l=[0];for(i=1;i<pts.length;i++){if(L[i]<=lim){o.push(pts[i]);l.push(L[i])}else{var f=(lim-L[i-1])/(L[i]-L[i-1]||1);o.push([pts[i-1][0]+(pts[i][0]-pts[i-1][0])*f,pts[i-1][1]+(pts[i][1]-pts[i-1][1])*f]);l.push(lim);break}}
  return{p:o,l:l,len:lim}}
function nrm(p,i){var a=p[Math.max(0,i-1)],b=p[Math.min(p.length-1,i+1)],dx=b[0]-a[0],dy=b[1]-a[1],d=Math.hypot(dx,dy)||1;return[-dy/d,dx/d]}
var path=function(p){return'M'+p.map(function(q){return q[0].toFixed(1)+' '+q[1].toFixed(1)}).join('L')};
function arrow(a,frac,k){
  var all=smooth(a.p.map(P)),c=cut(all,frac),col=a.c==='red'?css('--mred'):css('--mblue');
  if(c.len<8)return;
  if(a.c==='fire')col='#c4500c';
  if(a.dash){el('path',{d:path(c.p),fill:'none',stroke:css('--halo'),'stroke-width':6.5,'stroke-linecap':'round',opacity:.85});
    el('path',{d:path(c.p),fill:'none',stroke:col,'stroke-width':a.c==='fire'?2:3,'stroke-dasharray':a.c==='fire'?'3 6':'11 7'});
    var e=c.p[c.p.length-1],b=c.p[Math.max(0,c.p.length-5)],an=Math.atan2(e[1]-b[1],e[0]-b[0]);
    el('path',{d:path([[e[0]-12*Math.cos(an-.5),e[1]-12*Math.sin(an-.5)],e,[e[0]-12*Math.cos(an+.5),e[1]-12*Math.sin(an+.5)]]),fill:'none',stroke:col,'stroke-width':3});return}
  var w=(a.w||9)*k/2,H=Math.min(w*3.4,c.len*.6),stop=c.len-H,L=[],R=[],i,base=null,bn=null;
  for(i=0;i<c.p.length;i++){if(c.l[i]>stop){break}var n=nrm(c.p,i),hw=w*(.25+.75*c.l[i]/(stop||1));
    L.push([c.p[i][0]+n[0]*hw,c.p[i][1]+n[1]*hw]);R.push([c.p[i][0]-n[0]*hw,c.p[i][1]-n[1]*hw])}
  var j=Math.max(1,i),p0=c.p[j-1],p1=c.p[Math.min(j,c.p.length-1)],f=(stop-c.l[j-1])/((c.l[j]||c.len)-c.l[j-1]||1);
  base=[p0[0]+(p1[0]-p0[0])*f,p0[1]+(p1[1]-p0[1])*f];var tip=c.p[c.p.length-1],dx=tip[0]-base[0],dy=tip[1]-base[1],d=Math.hypot(dx,dy)||1;bn=[-dy/d,dx/d];
  L.push([base[0]+bn[0]*w,base[1]+bn[1]*w]);R.push([base[0]-bn[0]*w,base[1]-bn[1]*w]);
  var poly=L.concat([[base[0]+bn[0]*w*2.2,base[1]+bn[1]*w*2.2],tip,[base[0]-bn[0]*w*2.2,base[1]-bn[1]*w*2.2]],R.reverse());
  el('path',{d:path(poly)+'Z',fill:col,'fill-opacity':a.c==='red'?.9:.93,stroke:css('--halo'),'stroke-width':1.6,'stroke-linejoin':'round'});
}
function defence(o,k){
  var p=smooth(o.p.map(P)),own=P(o.own),col=o.side==='ger'?css('--mblue'):css('--mred'),c=cut(p,1),ticks='',next=6*k,i;
  for(i=1;i<p.length;i++){while(c.l[i]>=next){var n=nrm(p,i),s=((own[0]-p[i][0])*n[0]+(own[1]-p[i][1])*n[1])>0?-1:1;
    ticks+='M'+p[i][0].toFixed(1)+' '+p[i][1].toFixed(1)+'l'+(n[0]*s*7*k).toFixed(1)+' '+(n[1]*s*7*k).toFixed(1);next+=10*k}}
  el('path',{d:path(p),fill:'none',stroke:css('--halo'),'stroke-width':8*k,'stroke-linecap':'round'});
  el('path',{d:path(p)+ticks,fill:'none',stroke:col,opacity:o.faint?.55:1,'stroke-width':3.4*k,'stroke-linecap':'butt','stroke-linejoin':'round'});
}
function dot(o,k){var q=P(o.at);
  if(o.k==='fire'){var r=(o.r||13)*k,g=el('g',{'class':'fire-g'});el('circle',{cx:q[0],cy:q[1],r:r*1.5,fill:'url(#glow)'},g);
    el('path',{d:'M'+q[0]+' '+(q[1]-r*.8)+'c'+r*.2+' '+r*.45+' '+r*.7+' '+r*.55+' '+r*.55+' '+r*1.1+'c-'+r*.1+' '+r*.55+' -'+r*1+' '+r*.55+' -'+r*1.1+' 0c-'+r*.1+' -'+r*.4+' '+r*.2+' -'+r*.6+' '+r*.3+' -'+r*.8+'c'+r*.05+' '+r*.3+' '+r*.2+' '+r*.3+' '+r*.3+' '+r*.3+'c-'+r*.1+' -'+r*.25+' -'+r*.15+' -'+r*.4+' -'+r*.05+' -'+r*.6+'Z',fill:'#d9520f',stroke:'#fff3d6','stroke-width':1},g)}
  else if(o.k==='gun'){[-9,9].forEach(function(dx){el('path',{d:'M'+(q[0]+dx-5)+' '+(q[1]+6)+'h10M'+(q[0]+dx)+' '+(q[1]+6)+'v-13m-4 4l4 -5l4 5',stroke:css('--halo'),'stroke-width':6,fill:'none'});el('path',{d:'M'+(q[0]+dx-5)+' '+(q[1]+6)+'h10M'+(q[0]+dx)+' '+(q[1]+6)+'v-13m-4 4l4 -5l4 5',stroke:css('--mblue'),'stroke-width':2.4,fill:'none'})})}
  else if(o.k==='x'){el('path',{d:'M'+(q[0]-7)+' '+(q[1]-7)+'l14 14m0 -14l-14 14',stroke:css('--halo'),'stroke-width':7,fill:'none'});el('path',{d:'M'+(q[0]-7)+' '+(q[1]-7)+'l14 14m0 -14l-14 14',stroke:css('--mapink'),'stroke-width':3,fill:'none'})}
  else{var pts=[],i;for(i=0;i<16;i++){var a=i*Math.PI/8,rr=(i%2?5:11)*k;if(o.k==='part')rr=6*k;pts.push([q[0]+rr*Math.cos(a),q[1]+rr*Math.sin(a)])}
    el('path',{d:path(pts)+'Z',fill:o.k==='upa'?'#c38a0c':css('--mred'),stroke:css('--halo'),'stroke-width':2})}
}
var boxes=[];
function label(txt,x,y,cls,an,force){
  var t=el('text',{x:x,y:y,'class':cls,'text-anchor':an});t.textContent=txt;var b=t.getBBox(),W=ov.clientWidth,H=ov.clientHeight;
  var hit=boxes.some(function(o){return b.x<o.x+o.width&&b.x+b.width>o.x&&b.y<o.y+o.height&&b.y+b.height>o.y});
  if(!force&&(hit||b.x<2||b.y<2||b.x+b.width>W-2||b.y+b.height>H-2)){t.remove();return}
  boxes.push(b);
}
function draw(){
  var s=STEPS[cur],k=mobile?.72:Math.max(.8,Math.min(1.25,(map.getZoom()-7.5)/3.6));
  ov.textContent='';var tb=$('#tools');boxes=[{x:ov.clientWidth-tb.offsetWidth-14,y:0,width:tb.offsetWidth+14,height:tb.offsetHeight+16}];
  var defs=el('defs',{}),gr=el('radialGradient',{id:'glow'},defs);el('stop',{offset:'0','stop-color':'#ff8a1f','stop-opacity':'.75'},gr);el('stop',{offset:'1','stop-color':'#ff8a1f','stop-opacity':'0'},gr);
  (s.def||[]).forEach(function(o){defence(o,k)});
  var arr=s.arrows||[];arr.forEach(function(a){var d=a.d||0,f=Math.max(0,Math.min(1,(grow-d)/(1-d)));if(f>0)arrow(a,f,k)});
  (s.dots||[]).forEach(function(o){dot(o,k)});
  // спершу місто, потім частини, потім села: хто раніше, той не поступається місцем
  var town=P(V['Дубровиця']);
  label('Дубровиця',town[0]+V['Дубровиця'][2],town[1]+V['Дубровиця'][3]+(s.key==='att'?26:0),'town','start',true);
  (s.units||[]).forEach(function(x){var q=P(x.at),dx=x.dx*(mobile?.8:1),dy=x.dy*(mobile?.8:1);label(x.t,q[0]+dx,q[1]+dy,(x.t.match(/^\d+\.\d\d$/)?'note ':'unit ')+x.c,x.an,true)});
  Object.keys(V).forEach(function(n){if(n==='Дубровиця')return;var v=V[n],q=P(v);
    el('circle',{cx:q[0],cy:q[1],r:2.6,fill:css('--mapink'),stroke:css('--halo'),'stroke-width':1});
    label(n,q[0]+v[2],q[1]+v[3],'vil',v[4])});
}
function animate(ts){if(!t0)t0=ts;var x=Math.min(1,(ts-t0)/2600);grow=x*x*(3-2*x);draw();if(x<1)raf=requestAnimationFrame(animate)}
var raf;
function pad(){return mobile?{top:44,bottom:26,left:26,right:26}:{top:56,bottom:36,left:50,right:60}}
function go(i,instant){
  cur=Math.max(0,Math.min(STEPS.length-1,i));var s=STEPS[cur];
  $('#when').textContent=s.when;$('#title').textContent=s.title;
  $('#text').innerHTML=s.text.map(function(t){return typeof t==='string'?'<p>'+t+'</p>':t.q?'<p class="q">'+t.q+'</p>':LOSSES}).join('');
  $('#prev').disabled=!cur;$('#next').disabled=cur===STEPS.length-1;
  $('#stage').classList.toggle('night',!!s.night);
  document.querySelectorAll('#clock button').forEach(function(b){if(+b.dataset.i===cur)b.setAttribute('aria-current','step');else b.removeAttribute('aria-current')});
  if(!mobile)$('#story').scrollTop=0;
  cancelAnimationFrame(raf);t0=0;grow=0;
  var startGrow=function(){if(still){grow=1;draw()}else raf=requestAnimationFrame(animate)};
  if(instant||still){map.fitBounds(s.bounds,{padding:pad(),duration:0});startGrow()}
  else{map.fitBounds(s.bounds,{padding:pad(),duration:1300,essential:true});setTimeout(startGrow,900)}
  draw();
}
/* ---------- шкала доби ---------- */
(function(){
  var c=$('#clock'),btn=function(i,big,small,cls){var b=document.createElement('button');b.type='button';b.dataset.i=i;if(cls)b.className=cls;b.innerHTML='<b>'+big+'</b><span>'+small+'</span>';b.onclick=function(){stop();go(i)};return b};
  c.appendChild(btn(1,'21.02','план','side'));
  var day=document.createElement('div');day.id='day';var from=7,to=20,pos=function(h){return(h-from)/(to-from)*100};
  day.innerHTML='<div class="axis" style="--sun:'+pos(16.67)+'%;--dusk:'+pos(17.6)+'%"></div>';
  [[2,8.6,'8.00','Золоте'],[3,13.4,'13.15','Острівці'],[4,16.6,'15.11','місто']].forEach(function(a){var b=btn(a[0],a[2],a[3]);b.style.left=pos(a[1])+'%';day.appendChild(b)});
  c.appendChild(day);c.appendChild(btn(5,'25–26','відхід','side'));
  c.insertBefore(btn(0,'до бою','напередодні','side'),c.firstChild);
  c.style.gridTemplateColumns=mobile?'54px 48px 1fr 52px':'110px 90px 1fr 110px';
})();
var timer=null;
function stop(){clearInterval(timer);timer=null;$('#play').setAttribute('aria-pressed','false');$('#play').textContent='Показати все підряд'}
$('#play').onclick=function(){if(timer){stop();return}if(cur===STEPS.length-1)go(0);$('#play').setAttribute('aria-pressed','true');$('#play').textContent='Зупинити';
  timer=setInterval(function(){if(cur===STEPS.length-1)stop();else go(cur+1)},9000)};
$('#prev').onclick=function(){stop();go(cur-1)};$('#next').onclick=function(){stop();go(cur+1)};
document.addEventListener('keydown',function(e){if(e.target.closest('input,textarea,#map'))return;if(e.key==='ArrowRight'){stop();go(cur+1)}if(e.key==='ArrowLeft'){stop();go(cur-1)}});
$('#t-orig').onclick=function(){var on=this.getAttribute('aria-pressed')!=='true';this.setAttribute('aria-pressed',on);map.setLayoutProperty('orig','visibility',on?'visible':'none')};
(function(){
  var k=$('#key'),sv=function(s){return'<svg width="38" height="16" viewBox="0 0 38 16">'+s+'</svg>'};
  k.innerHTML=[
   [sv('<path d="M2 6h34M8 6v7M18 6v7M28 6v7" stroke="#a3231a" stroke-width="3" fill="none"/>'),'оборона Червоної армії'],
   [sv('<path d="M2 6h24v-4l10 6-10 6v-4H2z" fill="#16366a"/>'),'рух німців'],
   [sv('<path d="M2 6h24v-4l10 6-10 6v-4H2z" fill="#a3231a"/>'),'рух червоноармійців і партизанів'],
   [sv('<path d="M2 8h34" stroke="#16366a" stroke-width="3" stroke-dasharray="8 5"/>'),'маршрут за німецьким планом'],
   [sv('<circle cx="19" cy="8" r="6" fill="#d9520f"/>'),'пожежа, бомбування'],
   [sv('<path d="M6 5h10M8 2h6M22 13h10M24 10h6" stroke="#5f8f8a" stroke-width="1.6"/>'),'болото']
  ].map(function(r){return'<div>'+r[0]+'<span>'+r[1]+'</span></div>'}).join('');
  $('#t-key').onclick=function(){var o=k.hidden;k.hidden=!o;this.setAttribute('aria-expanded',o)};
})();
map.on('move',draw);map.on('resize',draw);
addEventListener('resize',function(){mobile=matchMedia('(max-width:860px)').matches;map.resize();map.fitBounds(STEPS[cur].bounds,{padding:pad(),duration:0})});
var q=/step=(\d)/.exec(location.hash);
(document.fonts&&document.fonts.ready||Promise.resolve()).then(function(){go(q?+q[1]:0,true)});
})();
