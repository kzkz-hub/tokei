/* 時計とカレンダーに出てくる動物たち。
   どの動物も「座る（rest）」と「跳ぶ（leap）」の2つの姿を同じ点の並びで持ち、間を滑らかにつなぐ。
   古い iPad の Safari でも動くよう、昔ながらの書き方にしている */
(function(){
var INK='#17120f',uid=0;
/* うさぎ（家のうさぎ） */
var RAB={
 body:[[56,128,52,86,84,56,128,56,166,56,198,76,204,108,208,134,198,158,174,166,142,172,100,174,82,170,64,164,58,146,56,128],
       [60,116,58,84,96,58,142,58,180,58,212,66,224,88,232,108,216,126,186,130,152,136,110,142,88,140,70,138,62,130,60,116]],
 hind:[[114,106,140,112,150,140,136,164,143,165,149,169,149,175,149,184,140,184,128,184,110,185,92,185,78,183,54,174,62,106,114,106],
       [120,90,136,110,124,130,104,136,70,150,42,161,14,162,-1,161,-1,147,10,143,34,135,50,124,62,112,76,94,100,84,120,90]],
 fore:[[184,108,200,120,200,148,198,166,209,167,211,184,199,184,190,185,180,185,175,182,170,160,164,116,184,108],
       [196,98,216,102,238,114,264,126,275,132,272,145,259,144,232,142,204,136,182,128,172,116,180,98,196,98]]
};
var FUR='#94867d',FAR='#74685f',TAN='#cda578',ORG='#cf9355',CRM='#f6ead6',PNK='#e3a3a0';
var EAR='M-24 -28C-42 -52 -46 -80 -32 -86C-15 -88 -4 -58 -2 -33Z',EARIN='M-21 -36C-33 -54 -37 -73 -30 -78C-20 -76 -12 -56 -10 -38Z',
 HEAD='M-37 6C-37 -22 -15 -39 8 -37C28 -35 43 -18 50 2C55 16 47 28 30 32C8 37 -37 37 -37 6Z';
var RABSVG='<svg viewBox="0 -12 300 200"><defs><clipPath id="@"><path class="pcb"/></clipPath></defs><g class="rb" stroke-linejoin="round">'+
 /* 外側の黒い縁 */
 '<g class="pk" fill="#000" stroke="#000" stroke-width="12"><path class="k1" transform="translate(14 -3)"/><path class="k2" transform="translate(13 -3)"/><circle class="k3" r="12"/><path class="k4"/><path class="k5"/><path class="k6"/>'+
 '<g class="hd"><path class="e2" d="'+EAR+'"/><path class="e1" d="'+EAR+'"/><path d="'+HEAD+'"/></g></g>'+
 '<path class="f1" transform="translate(14 -3)" fill="'+FAR+'"/><path class="f2" transform="translate(13 -3)" fill="'+FAR+'"/>'+
 '<circle class="f3" r="12" fill="'+CRM+'"/><path class="f4" fill="'+FUR+'"/>'+
 '<g clip-path="url(#@)"><ellipse class="bl" rx="62" ry="16" fill="'+TAN+'"/><ellipse class="ch" rx="26" ry="34" fill="'+TAN+'"/><ellipse class="np" rx="30" ry="22" fill="'+ORG+'"/></g>'+
 '<path class="f5" fill="'+FUR+'" stroke="#74685f" stroke-width="2"/><path class="f6" fill="'+TAN+'"/>'+
 '<ellipse class="t1" rx="15" ry="7.5" fill="'+CRM+'"/><ellipse class="t2" rx="11" ry="7" fill="'+CRM+'"/>'+
 '<g class="hd"><g class="e2"><path d="'+EAR+'" fill="'+FAR+'"/></g><g class="e1"><path d="'+EAR+'" fill="'+FUR+'"/><path d="'+EARIN+'" fill="'+PNK+'"/></g>'+
 '<path d="'+HEAD+'" fill="'+FUR+'"/><path d="M8 34C16 22 36 24 51 12C52 24 44 29 30 32C22 34 14 35 8 34Z" fill="'+CRM+'"/>'+
 '<path d="M34 -20C43 -10 50 0 51 8C48 16 38 18 32 12C27 4 28 -10 34 -20Z" fill="'+TAN+'"/>'+
 '<ellipse cx="11" cy="-7" rx="14" ry="13" fill="'+TAN+'"/><g class="ey"><circle cx="12" cy="-7" r="9" fill="#17120f"/><circle cx="15" cy="-10.5" r="2.8" fill="#fff"/><circle cx="9.5" cy="-4" r="1.3" fill="#fff"/></g>'+
 '<ellipse class="ns" cx="49.5" cy="4" rx="3.6" ry="3" fill="#c9767a"/>'+
 '<g stroke="#f6ead6" stroke-width="1.2" stroke-linecap="round" fill="none"><path d="M36 14C28 17 20 24 14 32M38 17C33 21 28 29 25 38M35 11C26 12 16 16 8 21"/></g></g>'+
 '</g></svg>';

/* 数字だけを抜き出して、2つ（鳥の翼は3つ）の形の間をつなぐ */
function cut(p){return {w:p.split(/-?\d+\.?\d*/),n:(p.match(/-?\d+\.?\d*/g)||[]).map(Number)};}
function mix(A,B,k){var o=[],i;for(i=0;i<A.length;i++)o.push(A[i]+(B[i]-A[i])*k);return o;}
function join(w,n){var o=w[0],i;for(i=0;i<n.length;i++)o+=n[i].toFixed(1)+w[i+1];return o;}
function E(x,y,rx,ry,f,r){return '<ellipse cx="'+x+'" cy="'+y+'" rx="'+rx+'" ry="'+ry+'" fill="'+f+'"'+(r?' transform="rotate('+r+' '+x+' '+y+')"':'')+'/>';}
function P(d,f){return '<path d="'+d+'" fill="'+f+'"/>';}
function L(d,c,w){return '<path d="'+d+'" fill="none" stroke="'+c+'" stroke-width="'+w+'" stroke-linecap="round" stroke-linejoin="round"/>';}
function eye(x,y,r,iris){return '<g class="ey" data-y="'+y+'">'+(iris?'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+iris+'"/>':'')+'<circle cx="'+x+'" cy="'+y+'" r="'+(iris?r*0.68:r)+'" fill="'+INK+'"/><circle cx="'+(x+r*0.32)+'" cy="'+(y-r*0.38)+'" r="'+r*0.31+'" fill="#fff"/></g>';}
/* 楕円を4つの曲線で */
function oval(x,y,a,b){var c=0.55;return 'M'+(x-a)+' '+y+'C'+(x-a)+' '+(y-b*c)+' '+(x-a*c)+' '+(y-b)+' '+x+' '+(y-b)+'C'+(x+a*c)+' '+(y-b)+' '+(x+a)+' '+(y-b*c)+' '+(x+a)+' '+y+'C'+(x+a)+' '+(y+b*c)+' '+(x+a*c)+' '+(y+b)+' '+x+' '+(y+b)+'C'+(x-a*c)+' '+(y+b)+' '+(x-a)+' '+(y+b*c)+' '+(x-a)+' '+y+'Z';}
function rot(p,cx,cy,deg,dx,dy){var a=deg*Math.PI/180,q=cut(p),i,n=q.n,x,y;for(i=0;i<n.length;i+=2){x=n[i]-cx;y=n[i+1]-cy;n[i]=cx+x*Math.cos(a)-y*Math.sin(a)+(dx||0);n[i+1]=cy+x*Math.sin(a)+y*Math.cos(a)+(dy||0);}return join(q.w,n);}

/* ---- 座る四つ足（犬・猫）の型 ---- */
var Q={
 body:['M176 80C148 94 112 118 96 150C86 172 100 186 126 186C160 186 192 178 208 150C220 124 220 94 212 76C202 68 186 72 176 80Z',
       'M194 66C160 64 110 66 78 78C56 88 58 122 82 130C120 140 176 146 214 132C238 118 244 92 236 74C226 62 210 62 194 66Z'],
 hind:['M104 140C112 114 146 112 156 138C162 156 156 168 152 172C166 169 178 174 176 186C150 187 124 187 112 185C96 176 96 156 104 140Z',
       'M70 96C82 76 112 80 114 104C112 122 92 134 76 140C56 150 38 160 20 168C6 168 4 154 18 146C40 134 58 116 70 96Z'],
 fore:['M182 120C196 112 216 120 213 142C211 156 209 166 209 171C219 171 226 176 225 186C212 187 198 187 190 186C189 164 178 142 182 120Z',
       'M202 98C218 90 236 98 242 109C254 116 264 119 273 121C284 118 292 126 287 137C276 141 262 139 252 137C230 131 204 120 202 98Z']
};
function quad(o){
 var h=o.hindFill||o.fur;
 return [
  o.tail,
  {a:Q.hind[0],b:Q.hind[1],f:o.far,tr:'translate(13 -3)'},{a:Q.fore[0],b:Q.fore[1],f:o.farFore||o.far,tr:'translate(-13 -3)'},
  {a:Q.body[0],b:Q.body[1],f:o.fur,clip:1}
 ].concat(o.marks||[],[
  {a:Q.hind[0],b:Q.hind[1],f:h,s:o.line,w:2},{a:Q.fore[0],b:Q.fore[1],f:o.foreFill||o.fur}
 ],o.socks?[
  {a:'M150 172C166 169 178 174 176 186C168 187 158 187 150 186Z',b:'M38 158C32 162 26 165 20 168C6 168 4 154 18 146C24 142 28 141 32 138Z',f:o.socks,flat:1},
  {a:'M209 168C219 170 226 176 225 186C212 187 198 187 190 186C190 180 190 174 189 168Z',b:'M264 119C268 120 270 121 273 121C284 118 292 126 287 137C276 141 264 139 256 138Z',f:o.socks,flat:1}
 ]:[]);
}
/* ---- 立つ四つ足（ダックス・ぶた）の足 ---- */
function legs(a,b,c,w,f,far,toe){
 function g(p,q,f,t,n){return {a:p,b:q,s:f,w:w,line:1,tr:t,g:n};}
 return {far:[g(a[0],a[1],far,'translate(15 -3)',1),g(b[0],b[1],far,'translate(-15 -3)',2)],near:[g(a[0],a[1],f,'',2),g(b[0],b[1],f,'',1)]};
}

/* ---- 頭 ---- */
var CATH='M-38 4C-41 -22 -20 -37 5 -37C30 -37 46 -21 47 0C48 21 30 33 4 33C-20 33 -36 23 -38 4Z',
 CATE='M-32 -14C-36 -34 -34 -54 -28 -62C-14 -56 0 -44 6 -33Z',CATI='M-25 -24C-28 -36 -27 -46 -24 -51C-15 -46 -7 -40 -3 -33Z';
function cat(o){
 return {x:[208,232],y:[64,66],out:[CATH],ear:CATE,ear2:'M4 -34C10 -46 20 -56 30 -60C38 -50 42 -34 40 -20Z',ex:0.01,earF:o.ear||o.fur,ear2F:o.ear2||o.far,earI:'#eaa9a4',
  g:P(CATH,o.fur)+(o.face||'')+
   '<path d="M20 12C24 4 40 2 46 8C48 20 38 30 22 31C10 31 10 18 20 12Z" fill="'+o.muz+'"/>'+
   eye(5,-3,9.5,o.iris)+eye(35,-4,7.6,o.iris)+
   P('M29 6C32 4.500 37 4.500 39 6C38 10 36 11 34 11.500C32 11 30 10 29 6Z','#d9777a')+L('M34 12C33 17 27 19 23 16M34 12C35 17 40 18 43 15','#6b4a44',2)+
   L('M12 14L-16 9M12 19L-15 20',o.whis||'#fff',1.3)};
}
var SHH='M-38 4C-42 -22 -20 -37 4 -36C24 -35 34 -23 40 -9C52 -8 62 -2 63 8C63 19 50 25 36 27C12 36 -34 32 -38 4Z';
var BUD='M-32 2C-32 -20 -17 -34 3 -34C22 -34 33 -20 33 -2C33 20 20 34 0 34C-20 34 -32 20 -32 2Z';

/* ---- 鳥の型 ---- */
var B={
 body:'M192 74C168 84 144 108 134 138C128 160 148 173 172 172C204 170 226 144 228 112C230 88 216 68 192 74Z',
 wing:'M184 98C160 104 128 132 104 166C136 168 180 154 200 126C206 110 198 96 184 98Z',
 up:'M196 108C186 78 150 26 98 -6C92 40 112 92 158 128C178 134 198 126 196 108Z',
 down:'M200 104C186 128 150 170 104 196C94 160 116 118 160 92C180 84 202 88 200 104Z'
};
function bird(o){
 function r(p){return rot(p,180,120,24,0,-22);}
 var foot=['M164 166L166 184M156 185L176 185','M136 124L118 128M112 122L116 136'],foot2=['M184 166L186 184M176 185L196 185','M150 130L132 138M126 132L130 146'];
 return [
  {a:B.wing,b:B.up,c:B.down,f:o.wing2,tr:'translate(16 -4)'},
  {a:o.tail,b:r(o.tail),f:o.tailF},
  {a:foot[0],b:foot[1],s:o.leg,w:5,line:1},{a:foot2[0],b:foot2[1],s:o.leg,w:5,line:1},
  {a:B.body,b:r(B.body),f:o.body,clip:1}
 ].concat(o.marks||[],[{a:B.wing,b:B.up,c:B.down,f:o.wing}],o.bars||[]);
}
/* 体の線にそった、とげの列 */
function spikes(p,n,h,lean){
 var c=p,o='M',i,t,u,x,y,dx,dy,l;
 for(i=0;i<=n*2;i++){
  t=i/(n*2);u=1-t;
  x=u*u*u*c[0]+3*u*u*t*c[2]+3*u*t*t*c[4]+t*t*t*c[6];y=u*u*u*c[1]+3*u*u*t*c[3]+3*u*t*t*c[5]+t*t*t*c[7];
  if(i%2){dx=u*u*(c[2]-c[0])+2*u*t*(c[4]-c[2])+t*t*(c[6]-c[4]);dy=u*u*(c[3]-c[1])+2*u*t*(c[5]-c[3])+t*t*(c[7]-c[5]);l=Math.sqrt(dx*dx+dy*dy)||1;x+=(dy/l-lean*dx/l)*h;y+=(-dx/l-lean*dy/l)*h;}
  o+=(i?'L':'')+x.toFixed(1)+' '+y.toFixed(1);
 }
 return o;
}

var D={};
/* ==== 犬 ==== */
D.shiba=function(){var F='#d98a45',R='#a9652c',C='#fbeedb';return {p:quad({fur:F,far:R,line:R,socks:C,
  tail:{a:'M106 158C78 146 72 108 96 100C116 96 120 120 104 122',b:'M80 96C52 90 42 56 64 46C84 42 90 64 74 68',s:F,w:21,line:1},
  marks:[{a:'M104 152C80 142 80 112 97 108',b:'M78 90C56 82 52 58 66 53',s:C,w:7,line:1,flat:1},
   {a:oval(208,128,22,46),b:oval(232,118,26,24),f:C,flat:1,in:1},{a:oval(170,182,50,14),b:oval(160,138,66,14),f:C,flat:1,in:1}]}),
 h:{x:[202,226],y:[62,64],out:[SHH],ear:'M-30 -16C-32 -36 -28 -54 -22 -60C-8 -54 4 -42 8 -32Z',ear2:'M4 -33C10 -46 18 -55 27 -59C35 -50 38 -34 35 -20Z',ex:0.01,earF:F,ear2F:R,earI:'#f0c9a4',ei:'M-23 -25C-24 -36 -22 -45 -19 -49C-11 -44 -4 -38 0 -32Z',
  g:P(SHH,F)+P('M-14 32C-24 18 -8 6 10 8C24 8 30 -4 40 -9C52 -8 62 -2 63 8C63 19 50 25 36 27C20 33 0 35 -14 32Z',C)+E(9,-19,5.500,3.500,C,-20)+E(31,-19,4,3,C,20)+
   eye(10,-6,6.500)+eye(32,-7,5.200)+E(57,0,7,5.500,INK)+L('M55 6C54 13 46 17 36 14','#6b4a34',2.400)}};};
D.poodle=function(){var F='#c47a45',R='#96562c',H='#d8935c';
 function puff(l,f,flat){var o=[],i,c;for(i=0;i<l.length;i++){c=l[i];o.push({a:oval(c[0],c[1],c[2],c[2]),b:oval(c[3],c[4],c[5]||c[2],c[5]||c[2]),f:f,flat:flat});}return o;}
 return {p:[{a:'M108 150C92 138 84 126 82 114',b:'M82 96C64 84 56 72 52 60',s:F,w:9,line:1}].concat(
  puff([[80,106,17,50,52]],F),
  [{a:Q.hind[0],b:Q.hind[1],f:R,tr:'translate(13 -3)'},{a:Q.fore[0],b:Q.fore[1],f:R,tr:'translate(-13 -3)'}],
  puff([[112,142,22,84,96],[132,118,24,116,88],[156,98,26,152,86],[184,96,28,192,88],[206,118,24,222,104],[120,166,22,92,118],[196,146,24,196,116],[160,150,34,150,110,32]],F),
  puff([[134,126,9,118,92],[166,112,9,162,90],[190,128,9,204,104],[176,146,8,176,112],[146,150,8,138,112]],H,1),
  [{a:Q.hind[0],b:Q.hind[1],f:F,s:R,w:2},{a:Q.fore[0],b:Q.fore[1],f:F}],
  puff([[160,176,13,28,156],[206,174,13,270,128]],F),puff([[166,172,5,30,150],[211,170,5,274,124]],H,1)),
 h:{x:[202,226],y:[62,62],out:[oval(0,-30,30,24),oval(-24,-8,24,26),oval(8,0,34,30),oval(40,12,23,15)],ear:'M-26 -14C-44 -10 -52 18 -44 36C-34 48 -12 44 -10 26C-8 8 -12 -14 -26 -14Z',ex:34,earF:R,ear2F:R,front:1,far2:1,
  g:E(0,-30,30,24,F)+E(-24,-8,24,26,F)+E(8,0,34,30,F)+E(-12,-38,9,7,H)+E(12,-38,9,7,H)+E(0,-24,8,6,H)+E(40,12,23,15,H)+
   eye(12,-4,7.500)+eye(36,-5,6)+E(56,5,7,5.500,INK)+L('M54 12C51 19 44 21 37 18','#6b3f22',2.400)}};};
D.dachs=function(){var F='#a4562c',R='#743819',C='#d9995c';
 var l=legs(['M78 150L74 178L82 180','M62 116L30 134L22 134'],['M198 150L198 178L208 180','M206 118L250 134L260 132'],0,21,F,R);
 return {walk:{one:1500,w:15,a:13},p:[{a:'M50 122C34 112 22 96 16 78',b:'M40 90C24 78 14 60 10 42',s:F,w:9,line:1}].concat(l.far,[
  {a:'M36 134C36 110 60 104 124 106C176 106 200 96 216 104C232 118 230 148 206 160C160 168 100 168 62 164C44 160 36 152 36 134Z',b:'M26 104C28 80 56 76 120 78C172 78 198 68 216 76C234 90 232 118 208 130C160 138 96 138 54 134C34 130 26 122 26 104Z',f:F,clip:1},
  {a:oval(130,166,80,10),b:oval(124,137,80,10),f:C,flat:1,in:1},{a:oval(222,140,18,24),b:oval(224,110,18,24),f:C,flat:1,in:1}],l.near,[
  {a:'M75 177L82 180',b:'M29 134L22 134',s:C,w:19,line:1,flat:1,g:2,all:1},{a:'M199 177L208 180',b:'M251 134L260 132',s:C,w:19,line:1,flat:1,g:1,all:1}]),
 h:{x:[218,228],y:[80,58],out:['M-32 2C-34 -22 -14 -34 6 -32C24 -31 34 -18 46 -8C62 -4 76 0 76 10C74 20 56 24 36 24C8 32 -30 28 -32 2Z'],ear:'M-10 -24C-32 -24 -44 6 -38 32C-32 46 -10 42 -6 22C-4 4 2 -20 -10 -24Z',front:1,earF:R,
  g:P('M-32 2C-34 -22 -14 -34 6 -32C24 -31 34 -18 46 -8C62 -4 76 0 76 10C74 20 56 24 36 24C8 32 -30 28 -32 2Z',F)+P('M22 24C24 10 40 4 74 5C78 16 58 23 36 24C30 26 26 26 22 24Z',C)+E(16,-20,5,3.200,C,-15)+
   eye(17,-8,6.800)+E(70,1,7,5.500,INK)+L('M68 9C62 15 48 16 36 14','#5b2c12',2.400)}};};
/* ==== 猫 ==== */
var CT={a:'M106 174C72 190 36 180 40 148C42 132 56 130 60 142',b:'M78 94C50 88 26 74 16 48C10 32 22 26 28 38'};
function ctail(f){return {a:CT.a,b:CT.b,s:f,w:17,line:1};}
function band(a,b,f,w){return {a:a,b:b,s:f,w:w||6,line:1,flat:1,in:1};}
D.tabby=function(){var F='#e8984a',R='#b96a26',S='#c4691f',C='#fdf1dd';return {p:quad({fur:F,far:R,line:R,socks:C,tail:ctail(F),
  marks:[{a:CT.a,b:CT.b,s:S,w:17,line:1,flat:1,dash:'7 13',butt:1},
   band('M150 84C152 98 160 110 168 118','M150 58C150 74 154 86 160 96',S),band('M128 98C132 112 140 122 150 130','M126 60C126 76 130 88 136 98',S),band('M108 116C114 128 122 136 132 142','M102 64C102 80 106 92 112 100',S),
   {a:oval(210,126,16,40),b:oval(236,112,18,24),f:C,flat:1,in:1}]}),
 h:cat({fur:F,far:R,muz:C,iris:'#a9c94a',face:L('M4 -36L6 -22M15 -36L15 -23M-7 -34L-3 -22',S,4.500)+L('M-37 2L-22 4M-35 13L-21 13',S,4.500)})};};
D.hachi=function(){var F='#45454f',R='#2f2f38',C='#ffffff';return {p:quad({fur:F,far:R,line:'#70707e',socks:C,tail:ctail(F),
  marks:[{a:oval(212,124,24,48),b:oval(238,112,26,28),f:C,flat:1,in:1},{a:oval(176,186,50,12),b:oval(170,138,60,12),f:C,flat:1,in:1}]}),
 h:cat({fur:F,far:R,muz:C,iris:'#f2c230',whis:'#d8d8e0',face:P('M20 -34C22 -20 14 4 -4 14C-10 26 -2 32 6 33C30 33 48 21 47 0C46 -8 44 -14 40 -20C32 -12 24 -20 20 -34Z',C)})};};
D.mike=function(){var F='#fffaf0',R='#d8cdbb',O='#e8984a',K='#4a4340';return {p:quad({fur:F,far:R,line:'#cbbfab',tail:ctail(K),
  marks:[{a:oval(122,122,26,24),b:oval(98,78,30,22),f:O,flat:1,in:1},{a:oval(168,90,22,20),b:oval(164,66,26,18),f:K,flat:1,in:1},{a:oval(102,168,18,18),b:oval(66,112,16,18),f:K,flat:1,in:1}]}),
 h:cat({fur:F,far:R,muz:'#ffffff',ear:K,ear2:O,iris:'#8fc06a',whis:'#b9ab97',face:P('M-38 4C-41 -22 -20 -37 2 -37C4 -26 0 -14 -12 -8C-22 -2 -30 2 -38 4Z',K)+P('M22 -33C36 -28 46 -14 47 0C40 2 28 -4 24 -14C22 -22 20 -28 22 -33Z',O)})};};
/* ==== ぶた ==== */
D.pig=function(){var F='#f4a9b0',R='#cf7f8a',S='#e88994';
 var l=legs(['M100 150L98 176','M84 124L46 144'],['M190 150L192 176','M202 122L248 136'],0,25,F,R);
 return {walk:{one:1500,w:13,a:13},p:[{a:'M66 118C44 118 40 96 54 94C66 94 64 110 50 108C40 106 34 98 32 90',b:'M58 92C36 92 32 70 46 68C58 68 56 84 42 82C32 80 26 72 24 64',s:S,w:7,line:1}].concat(l.far,[
  {a:'M58 126C58 90 98 72 146 74C198 74 228 94 228 126C228 156 196 168 146 168C96 168 58 160 58 126Z',b:'M48 98C50 64 96 50 146 52C200 54 234 74 236 104C234 132 198 144 146 142C94 142 48 130 48 98Z',f:F,clip:1},
  {a:oval(140,166,70,12),b:oval(140,141,70,12),f:'#fbc9cc',flat:1,in:1}],l.near,[
  {a:'M98 178L98 180',b:'M44 145L42 146',s:'#8f5058',w:22,line:1,flat:1,g:2,all:1},{a:'M192 178L192 180',b:'M250 137L252 138',s:'#8f5058',w:22,line:1,flat:1,g:1,all:1}]),
 h:{x:[212,226],y:[92,72],out:['M-40 2C-42 -26 -18 -42 8 -40C32 -39 46 -20 47 2C47 26 28 40 4 39C-22 39 -39 26 -40 2Z',oval(46,10,17,18)],ear:'M-26 -26C-34 -46 -26 -60 -14 -58C2 -54 8 -42 8 -32C-4 -20 -18 -18 -26 -26Z',ex:26,earF:S,ear2F:R,front:1,
  g:P('M-40 2C-42 -26 -18 -42 8 -40C32 -39 46 -20 47 2C47 26 28 40 4 39C-22 39 -39 26 -40 2Z',F)+E(-12,14,11,8,'#f38b98')+eye(6,-6,7)+eye(33,-8,5.600)+E(46,10,17,18,S)+E(42,8,3.200,5.500,'#a4505c')+E(53,8,3.200,5.500,'#a4505c')+L('M8 27C14 32 24 33 30 29','#a4505c',2.600)}};};
/* ==== イグアナ ==== */
D.iguana=function(){var F='#6fbf4a',R='#478a30',C='#b9e07a',K='#e8a33c';
 var b0='M96 128C120 104 160 98 200 104C222 112 224 140 206 152C170 166 124 168 98 160C84 150 84 140 96 128Z',b1='M80 88C106 70 152 66 200 72C226 80 228 108 208 120C168 132 116 132 84 122C68 112 68 100 80 88Z';
 var h=['M112 144C132 134 148 146 142 160L128 172L150 180','M92 104C100 120 84 134 70 136L50 142L30 152'],g=['M192 142C206 144 208 158 200 166L196 176L218 180','M206 106C220 112 232 114 240 112L254 116L276 112'];
 function leg(a,f,t,n){return {a:a[0],b:a[1],s:f,w:16,line:1,tr:t,g:n};}
 return {walk:{one:2400,w:7,a:13},p:[leg(h,R,'translate(18 -4)',1),leg(g,R,'translate(-20 -4)',2),
  {a:spikes([64,156,100,118,150,92,204,92],11,15,0.5),b:spikes([50,82,96,62,150,56,206,60],11,15,0.5),f:K},
  {a:'M106 122C78 142 44 172 2 176C-6 178 -4 184 4 185C50 190 96 178 118 160Z',b:'M90 84C62 74 34 50 8 16C2 12 -4 18 0 24C22 74 60 108 98 122Z',f:F},
  {a:b0,b:b1,f:F,clip:1},{a:oval(156,164,70,14),b:oval(150,130,76,14),f:C,flat:1,in:1},
  {a:'M78 146L88 166M58 160L64 178M38 169L42 183M130 108L136 136M154 102L160 132M178 102L182 132',b:'M66 72L64 98M46 52L40 76M28 34L20 52M118 74L122 100M144 70L148 98M172 70L176 98',s:R,w:6,line:1,flat:1},
  leg(h,F,'',2),leg(g,F,'',1)],
 h:{x:[222,232],y:[94,66],out:['M-30 0C-30 -22 -8 -30 12 -26C34 -24 56 -14 60 0C60 14 40 20 14 22C-10 24 -30 18 -30 0Z','M-4 18C6 40 24 42 34 16Z'],
  g:P('M-4 18C6 40 24 42 34 16Z',C)+P('M-30 0C-30 -22 -8 -30 12 -26C34 -24 56 -14 60 0C60 14 40 20 14 22C-10 24 -30 18 -30 0Z',F)+E(-8,10,9,9,C)+E(-8,10,4.500,4.500,R)+
   eye(16,-9,8.500,'#f6c344')+E(53,-5,2.200,1.800,R)+L('M58 6C44 10 28 11 12 9',R,2.600)}};};
/* ==== 鳥 ==== */
D.budgie=function(){var F='#5fcf5a',Y='#ffe45c';return {p:bird({body:F,wing:'#d9e85a',wing2:'#8fb83f',leg:'#d79aa0',tailF:'#2f7fd0',tail:'M146 128C116 146 72 170 34 186C46 190 64 190 78 188C112 182 142 172 160 160Z',
  bars:[{a:'M180 108L190 122M162 118L174 136M144 132L156 150M126 148L134 160',b:'M184 104L166 116M168 78L146 96M146 48L126 66M122 20L108 34',c:'M184 108L166 100M164 132L142 118M144 154L122 140M122 174L108 162',s:'#3b4a35',w:5,line:1,flat:1}]}),
 h:{x:[204,228],y:[66,74],out:[BUD,'M26 -10C40 -10 44 6 34 18C28 14 24 2 26 -10Z'],g:P(BUD,Y)+L('M-30 -8C-22 -10 -16 -10 -12 -8M-31 2C-23 0 -17 0 -13 2M-29 12C-22 10 -17 10 -13 12M-22 -22C-16 -22 -12 -20 -8 -17','#4a5638',3.200)+
   E(10,19,8,6,'#4f78e8')+'<circle cx="2" cy="26" r="2.600" fill="#222"/><circle cx="14" cy="29" r="2.600" fill="#222"/>'+P('M26 -10C40 -10 44 6 34 18C28 14 24 2 26 -10Z','#e8b04a')+E(28,-9,6,4.500,'#6f9be8')+eye(12,-7,7)}};};
D.cocka=function(){var F='#9c9ca4',R='#77777f',Y='#ffe27a';return {p:bird({body:F,wing:'#84848d',wing2:'#66666e',leg:'#b98f86',tailF:'#6d6d76',tail:'M146 128C116 146 66 172 24 188C38 192 58 191 74 189C110 182 142 172 160 160Z',
  bars:[{a:'M184 108C166 114 146 132 132 150C152 146 176 136 190 122Z',b:'M184 106C172 84 148 56 122 34C126 62 142 92 168 116Z',c:'M186 106C168 128 146 152 122 170C122 146 142 118 168 102Z',f:'#f4f4f6',flat:1}]}),
 h:{x:[204,228],y:[66,74],out:[BUD,'M26 -8C40 -8 43 8 34 19C28 14 24 2 26 -8Z','M6 -30C0 -50 -14 -66 -34 -72C-28 -58 -24 -44 -14 -26Z'],
  g:P('M6 -30C0 -50 -14 -66 -34 -72C-28 -58 -24 -44 -14 -26Z',Y)+L('M-2 -34C-8 -48 -16 -58 -26 -65','#d9b23f',2.600)+P(BUD,Y)+E(-3,12,11,10,'#f0803c')+P('M26 -8C40 -8 43 8 34 19C28 14 24 2 26 -8Z','#8d8790')+eye(12,-7,7)}};};
D.buncho=function(){var F='#8fa0b4',R='#6d7d92',K='#2e2f38';return {p:bird({body:F,wing:'#7c8da3',wing2:'#5d6c80',leg:'#f0a0a0',tailF:'#33343e',tail:'M146 134C122 146 96 160 70 176C80 184 92 186 102 184C126 178 146 170 160 160Z',
  marks:[{a:oval(176,164,46,26),b:rot(oval(176,164,46,26),180,120,24,0,-22),f:'#e6c3c4',flat:1,in:1}]}),
 h:{x:[204,228],y:[66,74],out:[BUD,'M22 -16C42 -16 58 -4 60 6C50 14 34 18 24 16Z'],g:P(BUD,K)+E(0,11,21,14,'#fff')+P('M22 -16C42 -16 58 -4 60 6C50 14 34 18 24 16Z','#ef5a63')+L('M58 5C48 5 36 4 27 2','#b93441',2)+
   '<circle cx="10" cy="-8" r="9.500" fill="#ef6a70"/>'+eye(10,-8,6.800)}};};
/* ==== そのほか ==== */
D.hamster=function(){var F='#e2a765',R='#b77d3f',C='#fff6e6',N='#eeb0a8';return {walk:{one:1500,w:21,a:9},p:[
  {a:'M106 178L98 182',b:'M96 140L74 154',s:N,w:11,line:1,tr:'translate(16 -2)',g:1,all:1},{a:'M192 176L200 183',b:'M214 128L240 134',s:N,w:11,line:1,tr:'translate(-10 -2)',g:2,all:1},
  {a:oval(70,158,8,7),b:oval(58,112,8,7),f:N},
  {a:'M72 136C74 96 112 74 158 76C206 78 226 106 224 140C222 172 196 184 150 184C100 184 70 172 72 136Z',b:'M62 104C66 66 110 48 158 50C208 52 234 78 232 110C228 140 196 150 150 150C98 150 58 138 62 104Z',f:F,clip:1},
  {a:oval(166,176,70,32),b:oval(164,146,74,32),f:C,flat:1,in:1},
  {a:'M106 180L124 184',b:'M96 142L68 158',s:N,w:12,line:1,g:2,all:1},{a:'M196 150L212 156',b:'M216 122L246 130',s:N,w:11,line:1,g:1,all:1,to:[-6,27]}],
 h:{x:[190,208],y:[96,74],out:['M-44 6C-46 -22 -22 -40 6 -39C34 -38 50 -18 50 4C52 28 34 42 8 42C-20 42 -42 32 -44 6Z'],ear:'M-28 -24C-40 -40 -30 -56 -16 -52C-2 -48 2 -36 -4 -28Z',ex:36,earF:F,ear2F:R,earI:N,ei:'M-24 -29C-31 -39 -25 -48 -17 -45C-9 -42 -6 -35 -10 -30Z',
  g:P('M-44 6C-46 -22 -22 -40 6 -39C34 -38 50 -18 50 4C52 28 34 42 8 42C-20 42 -42 32 -44 6Z',F)+P('M50 6C52 28 34 42 8 42C-10 42 -24 36 -26 24C-24 10 -6 8 10 12C24 12 40 8 50 6Z',C)+E(-10,20,9,6.500,'#f8c4b4')+
   eye(8,-7,8.500)+eye(38,-7,6.800)+E(43,6,4.500,3.500,'#d9777a')+L('M42 10C41 16 34 18 30 15','#8a5a48',2)+L('M24 14L2 10M24 19L4 21','#c9a27c',1.300)}};};
D.hedge=function(){var F='#8a6a50',S='#6b4e3a',T='#c9a884',C='#f5e2c8',N='#d8a48e';
 var a=[70,176,52,76,176,44,214,110],b=[58,146,44,44,176,16,222,82];
 return {walk:{one:1500,w:16,a:10},p:[{a:'M104 178L98 183',b:'M96 142L70 156',s:N,w:12,line:1,tr:'translate(16 -2)',g:1,all:1},{a:'M190 176L196 183',b:'M212 128L240 136',s:N,w:12,line:1,tr:'translate(-12 -2)',g:2,all:1},
  {a:'M84 166C96 120 200 108 226 134C232 160 206 184 160 184C120 186 84 184 84 166Z',b:'M72 136C86 88 204 78 234 104C238 132 208 150 158 152C116 154 72 154 72 136Z',f:C},
  {a:spikes(a,15,20,0.35)+'L196 166L84 178Z',b:spikes(b,15,20,0.35)+'L202 136L74 148Z',f:S},
  {a:spikes([82,172,74,96,170,68,204,122],12,15,0.35)+'L190 160L92 174Z',b:spikes([70,142,64,64,172,40,210,94],12,15,0.35)+'L196 130L82 144Z',f:F,flat:1},
  {a:'M100 136L90 124M120 114L112 101M146 102L140 88M172 104L170 90M118 146L108 136M142 130L134 118M168 128L164 114',b:'M90 106L80 94M112 84L104 71M142 72L136 58M172 74L170 60M108 116L98 106M136 100L128 88M166 98L162 84',s:T,w:4,line:1,flat:1},
  {a:'M108 180L122 184',b:'M96 144L66 160',s:N,w:13,line:1,g:2,all:1},{a:'M186 176L202 184',b:'M212 130L246 138',s:N,w:13,line:1,g:1,all:1}],
 h:{x:[214,226],y:[136,106],out:['M-28 2C-28 -20 -10 -30 8 -26C28 -22 44 -4 60 6C58 18 40 24 14 26C-12 28 -28 20 -28 2Z'],ear:'M-20 -14C-30 -26 -22 -38 -12 -36C-2 -34 2 -24 -4 -16Z',earF:N,front:1,
  g:P('M-28 2C-28 -20 -10 -30 8 -26C28 -22 44 -4 60 6C58 18 40 24 14 26C-12 28 -28 20 -28 2Z',C)+E(4,13,8,5.500,'#f0b7a0')+eye(16,-6,7.500)+E(58,6,6.500,5.500,INK)+L('M52 14C44 19 36 19 30 16','#7a5642',2.200)}};};
D.turtle=function(){var F='#8fbf5c',R='#5f8f3c',S='#9a6b3a',K='#6e4722',Y='#d9a85a';
 return {walk:{one:3200,w:5.2,a:15},p:[{a:'M66 164L46 176',b:'M56 128L34 134',s:F,w:10,line:1},{a:'M102 164L92 178',b:'M84 128L44 146',s:R,w:25,line:1,tr:'translate(18 -2)',g:1},{a:'M196 164L206 178',b:'M212 126L252 142',s:R,w:25,line:1,tr:'translate(-16 -2)',g:2},
  {a:'M206 156C224 150 230 130 228 112',b:'M206 118C226 112 238 100 238 88',s:F,w:30,line:1},
  {a:'M60 160C62 98 104 72 144 72C188 72 224 100 226 160C220 172 68 172 60 160Z',b:'M48 124C52 62 100 38 144 38C192 38 232 64 234 124C226 138 58 138 48 124Z',f:S,clip:1},
  {a:'M144 70L118 98L130 130L160 130L172 98ZM118 98L84 100M130 130L108 168M160 130L182 168M172 98L206 102',b:'M144 36L116 64L128 96L162 96L174 64ZM116 64L78 66M128 96L104 134M162 96L188 134M174 64L212 68',s:K,w:6,line:1,flat:1,in:1},
  {a:oval(145,102,14,12),b:oval(145,68,14,12),f:Y,flat:1},{a:oval(94,130,14,14),b:oval(84,96,14,14),f:Y,flat:1},{a:oval(196,130,14,14),b:oval(202,96,14,14),f:Y,flat:1},
  {a:'M64 162C100 170 186 170 222 162',b:'M52 127C94 136 192 136 230 127',s:Y,w:12,line:1,flat:1},
  {a:'M98 166L88 179',b:'M80 130L38 150',s:F,w:26,line:1,g:2},{a:'M196 166L208 179',b:'M214 130L258 146',s:F,w:26,line:1,g:1}],
 h:{x:[236,246],y:[100,70],out:['M-28 2C-28 -20 -10 -29 10 -28C32 -27 44 -12 44 2C44 18 28 26 8 26C-14 26 -28 18 -28 2Z'],
  g:P('M-28 2C-28 -20 -10 -29 10 -28C32 -27 44 -12 44 2C44 18 28 26 8 26C-14 26 -28 18 -28 2Z',F)+E(-2,12,8,5.500,'#f0a080')+eye(10,-6,8)+eye(33,-7,6)+L('M42 8C34 15 24 16 14 13','#3f6426',2.600)}};};

/* ---- 組み立て ---- */
function build(id,u){
 var d=D[id](),p=d.p,h=d.h,out='',col='',i,q,body='',st;
 function part(q,n,black){
  var t=q.tr?' transform="'+q.tr+'"':'';
  if(q.line)st=black?'fill="none" stroke="#000" stroke-width="'+(q.w+12)+'"':'fill="none" stroke="'+q.s+'" stroke-width="'+q.w+'"'+(q.dash?' stroke-dasharray="'+q.dash+'"':'');
  else st=black?'fill="#000" stroke="#000" stroke-width="12"':'fill="'+q.f+'"'+(q.s?' stroke="'+q.s+'" stroke-width="'+q.w+'"':'');
  return '<path class="p'+n+'" '+st+' stroke-linecap="'+(q.butt?'butt':'round')+'"'+t+'/>';
 }
 for(i=0;i<p.length;i++){
  q=p[i];if(q.clip)body='<path class="p'+i+'"/>';
  if(!q.flat)out+=part(q,i,true);
  col+=q.in?'<g clip-path="url(#'+u+')">'+part(q,i)+'</g>':part(q,i);
 }
 var e=h.ear,o='',near='',far='';
 for(i=0;i<h.out.length;i++)o+='<path d="'+h.out[i]+'"/>';
 if(e){
  var X='<g transform="translate('+(h.ex||0)+' -1)">';
  near='<g class="e1">'+P(e,h.earF)+(h.earI?P(h.ei||CATI,h.earI):'')+'</g>';
  if(h.ex)far=X+'<g class="e2">'+P(h.ear2||e,h.ear2F)+'</g></g>';
  o+='<g class="e1"><path d="'+e+'"/></g>'+(h.ex?X+'<g class="e2"><path d="'+(h.ear2||e)+'"/></g></g>':'');
 }
 return {d:d,svg:'<svg viewBox="0 -12 300 200"><defs><clipPath id="'+u+'">'+body+'</clipPath></defs><g class="rb" stroke-linejoin="round"><g>'+out+'<g class="hd" fill="#000" stroke="#000" stroke-width="12">'+o+'</g></g>'+col+
  '<g class="hd">'+(h.front?far+h.g+near:far+near+h.g)+'</g></g></svg>'};
}
function each(b,c,f){var a=b.querySelectorAll('.'+c),i;for(i=0;i<a.length;i++)f(a[i]);}
function rabbit(box,u){
 box.innerHTML=RABSVG.replace(/@/g,u);
 var c={};
 function $(n){return c[n]||(c[n]=box.querySelector('.'+n));}
 function shape(n,k){var a=RAB[n][0],b=RAB[n][1],d='M',i;for(i=0;i<a.length;i+=2){if(i)d+=(i-2)%6===0?'C':' ';d+=(a[i]+(b[i]-a[i])*k).toFixed(1)+' '+(a[i+1]+(b[i+1]-a[i+1])*k).toFixed(1);}return d+'Z';}
 return function(k,nod,wig,blink){
  function m(a,b){return (a+(b-a)*k).toFixed(1);}
  function at(id,x0,y0,x1,y1){var e=$(id);e.setAttribute('cx',m(x0,x1));e.setAttribute('cy',m(y0,y1));}
  function d(l,v){for(var i=0;i<l.length;i++)$(l[i]).setAttribute('d',v);}
  d(['k1','f1','k5','f5'],shape('hind',k));d(['k2','f2','k6','f6'],shape('fore',k));d(['k4','f4','pcb'],shape('body',k));
  at('k3',52,150,54,102);at('f3',52,150,54,102);at('bl',130,176,150,142);at('ch',196,134,212,116);at('np',178,82,196,74);at('t1',134,177,14,153);at('t2',197,177,261,136);
  var hd='translate('+m(214,234)+' '+(82-4*k+nod).toFixed(1)+') rotate('+(nod*1.5+6*k).toFixed(1)+')';
  each(box,'hd',function(e){e.setAttribute('transform',hd);});
  each(box,'e1',function(e){e.setAttribute('transform','rotate('+(-34*k+wig).toFixed(1)+' -12 -30)');});
  each(box,'e2',function(e){e.setAttribute('transform','translate(13 -2) rotate('+(14-34*k-wig*0.6).toFixed(1)+' -12 -30)');});
  $('ey').setAttribute('transform','translate(0 -7) scale(1 '+(blink?0.12:1)+') translate(0 7)');
  $('ns').setAttribute('cy',(4+nod*0.5).toFixed(1));
 };
}
/* 歩く動物（カメ）は、step に足の進み具合、amp に歩幅（0〜1）を渡すと、足を交互に運ぶ */
/* 箱の中に動物を描いて、姿勢を変える関数を返す。k:0座る〜1跳ぶ ／ nod:首 ／ wig:耳 ／ blink:まばたき */
function make(box,id){
 var u='pet'+(++uid),pose,walk=null;
 if(!D[id])pose=rabbit(box,u);
 else{
  var b=build(id,u),ps=[],i,q,h=b.d.h,birdy=false;box.innerHTML=b.svg;walk=b.d.walk||null;
  for(i=0;i<b.d.p.length;i++){q=b.d.p[i];var A=cut(q.a),B2=cut(q.b);if(q.c)birdy=true;ps.push({w:A.w,a:A.n,b:B2.n,c:q.c?cut(q.c).n:null,g:q.g,all:q.all,to:q.to||[0,0],e:box.querySelectorAll('.p'+i)});}
  var hd=box.querySelectorAll('.hd'),e1=box.querySelectorAll('.e1'),e2=box.querySelectorAll('.e2'),ey=box.querySelectorAll('.ey');
  var all=function(l,t){for(var i=0;i<l.length;i++)l[i].setAttribute('transform',t);};
  pose=function(k,nod,wig,blink,step,amp){
   var i,j,q,t,n,s,fl=birdy&&k?0.5-0.5*Math.cos(new Date().getTime()/75):0;
   for(i=0;i<ps.length;i++){q=ps[i];n=mix(q.a,q.c?mix(q.b,q.c,fl):q.b,k);
    if(q.g&&amp){
     /* 足先ほど大きく動かす。a:歩幅 */
     var hi=n[1],lo=n[1],z,v,ax;for(j=3;j<n.length;j+=2)lo=Math.max(lo,n[j]);
     s=step+q.g*Math.PI;ax=Math.sin(s)*walk.a+q.to[0];
     for(j=0;j<n.length;j+=2){v=q.all?1:Math.max(0,(n[j+1]-hi)/(lo-hi||1));z=Math.max(0,Math.cos(s))*walk.a*0.7;n[j]+=ax*v*amp;n[j+1]+=(q.to[1]-z)*v*amp;}
    }
    t=join(q.w,n);for(j=0;j<q.e.length;j++)q.e[j].setAttribute('d',t);}
   all(hd,'translate('+(h.x[0]+(h.x[1]-h.x[0])*k).toFixed(1)+' '+(h.y[0]+(h.y[1]-h.y[0])*k+nod).toFixed(1)+') rotate('+(nod*1.5+4*k).toFixed(1)+')');
   if(h.ear){all(e1,'rotate('+((h.front?26:-14)*k+wig*0.8).toFixed(1)+' -14 -24)');all(e2,'rotate('+((h.front?-16:-14)*k*(h.ear2?0.5:1)-wig*0.5).toFixed(1)+(h.ear2?' 20 -26)':' -14 -24)'));}
   for(i=0;i<ey.length;i++){t=ey[i].getAttribute('data-y');ey[i].setAttribute('transform','translate(0 '+t+') scale(1 '+(blink?0.12:1)+') translate(0 '+(-t)+')');}
  };
 }
 var rb=box.querySelector('.rb');pose(0,0,0,false);
 return {walk:walk,pose:pose,root:function(t){rb.setAttribute('transform',t);}};
}
window.PETS={make:make,list:[
 ['rabbit','Rabbit'],['shiba','Shiba'],['poodle','Poodle'],['dachs','Dachshund'],
 ['tabby','Orange cat'],['hachi','Tuxedo cat'],['mike','Calico cat'],['pig','Pig'],
 ['iguana','Iguana'],['budgie','Budgie'],['cocka','Cockatiel'],['buncho','Java sparrow'],
 ['hamster','Hamster'],['hedge','Hedgehog'],['turtle','Turtle']]};
})();
