/* 車の時計に出てくる車たち。
   718・CX-30・FTR は持ち主の愛車の写真を切り抜いたもの。ほかの11台は、このアプリのために作った実在しない車。
   img/名前.png が車体、-w0・-w1 が後ろ・前のホイール、-b0・-b1 が速く回っているときのホイール、-s が選ぶ画面用。snd/名前.mp3 がエンジン音 */
(function(){
var BASE=(function(){var s=document.getElementsByTagName('script'),u=s[s.length-1].src;return u.slice(0,u.lastIndexOf('/')+1);})();
var V='?v=1';
/* 名前:[後輪[x,y,半径],前輪[x,y,半径],タイヤの半径]。1120×380 の枠の中の位置 */
/* バイクは枠の形が違うので、追加の情報を持つ。h:枠の高さ g:接地の高さ e:ホイールの横のつぶれ w:横画面での大きさ under:ホイールが車体の後ろ */
var GEO={"ftr":[[198.6,550.0,178],[950.3,568.0,160],178,{"h":740,"g":728,"e":[0.992,0.912],"w":0.68,"under":1}],"cx30":[[212.0,294.7,56],[838.3,291.7,59],80.5],"718":[[175.3,281.3,70.0],[864.7,278.3,77.0],91],"apex":[[226,276,72],[886,280,69],92],"coast":[[232.0,290.0,54.0],[884.0,290.0,54.0],78],"breeze":[[242.0,292.0,52.0],[872.0,292.0,52.0],76],"endure":[[214.0,288.0,56.0],[884.0,292.0,54.0],80],"rally":[[250.0,288.0,52.0],[880.0,288.0,52.0],80],"wedge":[[244.0,286.0,54.0],[892.0,292.0,50.0],82],"tourer":[[232.0,280.0,68.0],[892.0,280.0,68.0],88],"mini":[[312.0,296.0,50.0],[800.0,296.0,50.0],72],"muscle":[[232.0,284.0,56.0],[896.0,288.0,54.0],84],"cigar":[[250.0,276.0,62.0],[880.0,282.0,60.0],92],"volt":[[228.0,274.0,78.0],[890.0,274.0,78.0],94]};
function img(n,c,s){return '<img class="'+c+'" alt="" src="'+BASE+'img/'+n+'.png'+V+'" style="position:absolute;'+s+'">';}
/* 箱（横1120：縦380）の中に車を置く */
function make(box,id){
 var g=GEO[id],o=g[3]||{},H=o.h||380,wh='',h='<div class="cb" style="position:absolute;left:0;top:0;width:100%;height:100%">'+img(id,'','left:0;top:0;width:100%;height:100%')+'</div>',i,w;
 for(i=0;i<2;i++){w=g[i];var s='left:'+(w[0]-w[2])/11.2+'%;top:'+(w[1]-w[2])/H*100+'%;width:'+w[2]/5.6+'%;height:'+w[2]*200/H+'%;';wh+=img(id+'-w'+i,'cw',s)+img(id+'-b'+i,'cf',s+'opacity:0;');}
 box.innerHTML=o.under?wh+h:h+wh;
 var b=box.querySelector('.cb'),ws=box.querySelectorAll('.cw'),fs=box.querySelectorAll('.cf'),blur=-1;
 function set(e,m){e.style.webkitTransform=m;e.style.transform=m;}
 return {
  asp:H/1120,ground:(o.g||368)/H,wide:o.w||1, /* 枠の縦横の比、接地の高さ、横画面での大きさ */
  tire:g[2]/1120, /* 車の長さを1としたときのタイヤの半径 */
  /* a:ホイールの角度(ラジアン) f:速さのぼけ 0〜1 */
  roll:function(a,f){var d=(a*180/Math.PI%360).toFixed(1),i;f=Math.round(Math.max(0,Math.min(1,f))*20)/20;
   for(i=0;i<2;i++){set(ws[i],(o.e?'scaleX('+o.e[i]+') ':'')+'rotate('+d+'deg)');if(f!==blur){fs[i].style.opacity=f;if(o.e)set(fs[i],'scaleX('+o.e[i]+')');}}blur=f;},
  /* 車体の傾き（度）と上下（%） */
  body:function(r,y){set(b,'translateY('+y.toFixed(2)+'%) rotate('+r.toFixed(2)+'deg)');}
 };
}
function thumb(box,id){box.innerHTML='<img alt="" src="'+BASE+'img/'+id+'-s.png'+V+'" style="display:block;width:100%">';}
function dice(box){box.innerHTML='<svg viewBox="0 0 112 38"><g transform="translate(40 20) rotate(-14)"><rect x="-14" y="-14" width="28" height="28" rx="5.500" fill="#3f7bff"/><circle cx="-7" cy="-7" r="3" fill="#fff"/><circle r="3" fill="#fff"/><circle cx="7" cy="7" r="3" fill="#fff"/></g><g transform="translate(73 21) rotate(13)"><rect x="-14" y="-14" width="28" height="28" rx="5.500" fill="#ff4a4a"/><circle cx="-7" cy="-7" r="3" fill="#fff"/><circle cx="7" cy="-7" r="3" fill="#fff"/><circle cx="-7" cy="7" r="3" fill="#fff"/><circle cx="7" cy="7" r="3" fill="#fff"/></g></svg>';}
var bag=[];
function pick(prev){
 var i,j,t,l=window.CARS.list;
 if(!bag.length){for(i=0;i<l.length;i++)bag.push(l[i][0]);for(i=bag.length-1;i>0;i--){j=Math.floor(Math.random()*(i+1));t=bag[i];bag[i]=bag[j];bag[j]=t;}if(bag[bag.length-1]===prev)bag.unshift(bag.pop());}
 return bag.pop();
}
window.CARS={make:make,thumb:thumb,dice:dice,pick:pick,has:function(id){return !!GEO[id];},sound:function(id){return BASE+'snd/'+id+'.mp3'+V;},list:[
 ['718','718 Boxster'],['cx30','CX-30'],['ftr','FTR 1200 S'],['apex','Apex 8'],['coast','Coast GT'],['breeze','Breeze'],['endure','Endurance'],['rally','Rally 8'],['wedge','Wedge 12'],
 ['tourer','Grand Tourer'],['mini','Pocket Sport'],['muscle','Big Block'],['cigar','Grand Prix'],['volt','Volt Concept']]};
})();
