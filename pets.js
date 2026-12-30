/* 時計とカレンダーに出てくる動物たち。
   毛や羽を1本ずつ描いた絵を、姿勢ごとのコマにして pets/ に置いてある（名前.png がコマの一覧、名前-s.png が選ぶ画面用の小さな絵）。
   コマの並び：0 座る 1 まばたき 2・3 首 4・5 耳 6〜 跳ぶ／歩く（鳥は 4〜8 が羽ばたき）
   古い iPad の Safari でも動くよう、昔ながらの書き方にしている */
(function(){
var BASE=(function(){var s=document.getElementsByTagName('script'),u=s[s.length-1].src;return u.slice(0,u.lastIndexOf('/')+1)+'pets/';})();
var V='.png?v=1',X=-10,Y=-31,W=320,H=235.294,uid=0;
/* one:1歩の時間 w:足の速さ。歩く動物だけ */
var WALK={dachs:{one:1500,w:15},pig:{one:1500,w:13},iguana:{one:2400,w:7},hamster:{one:1500,w:21},hedge:{one:1500,w:16},turtle:{one:3200,w:5.2},
 corgi:{one:1500,w:15},ferret:{one:1500,w:17},guinea:{one:1500,w:18},sheep:{one:1500,w:12},duck:{one:1500,w:13},penguin:{one:1500,w:12}},
 BIRD={budgie:1,cocka:1,buncho:1,love:1,owl:1};
function frame(id,k,nod,wig,blink,step,amp){
 if(BIRD[id]){if(k>0.3)return 4+Math.round((0.5-0.5*Math.cos(new Date().getTime()/75))*4);}
 else if(WALK[id]){if(amp>0.3)return 6+((Math.floor(step/(Math.PI*2)*10+0.5)%10)+10)%10;}
 else if(k>0.08)return 5+Math.max(1,Math.min(6,Math.round(k*6)));
 if(blink)return 1;
 if(!BIRD[id]&&Math.abs(wig)>4)return wig>0?4:5;
 return nod>0.45?2:nod<-0.45?3:0;
}
/* 箱の中に動物を置いて、姿勢を変える関数を返す。k:0座る〜1跳ぶ ／ nod:首 ／ wig:耳 ／ blink:まばたき ／ step:足の進み ／ amp:歩幅 */
function make(box,id){
 var u='pet'+(++uid),c=BIRD[id]?3:4,r=WALK[id]?4:3,at=-1;
 box.innerHTML='<svg viewBox="0 -12 300 200" xmlns:xlink="http://www.w3.org/1999/xlink"><defs><clipPath id="'+u+'"><rect x="'+X+'" y="'+Y+'" width="'+W+'" height="'+H+'"/></clipPath></defs>'+
  '<g class="rb"><g clip-path="url(#'+u+')"><image class="im" x="'+X+'" y="'+Y+'" width="'+W*c+'" height="'+H*r+'" preserveAspectRatio="none" xlink:href="'+BASE+id+V+'"/></g></g></svg>';
 var im=box.querySelector('.im'),rb=box.querySelector('.rb');
 function pose(k,nod,wig,blink,step,amp){
  var f=frame(id,k||0,nod||0,wig||0,blink,step||0,amp||0);if(f===at)return;at=f;
  im.setAttribute('x',X-W*(f%c));im.setAttribute('y',Y-H*Math.floor(f/c));
 }
 pose(0,0,0,false);
 return {walk:WALK[id]||null,fly:!!BIRD[id],pose:pose,root:function(t){rb.setAttribute('transform',t);}};
}
/* 選ぶ画面の小さな絵 */
function thumb(box,id){
 box.innerHTML='<svg viewBox="0 -12 300 200" xmlns:xlink="http://www.w3.org/1999/xlink"><image x="'+X+'" y="'+Y+'" width="'+W+'" height="'+H+'" preserveAspectRatio="none" xlink:href="'+BASE+id+'-s'+V+'"/></svg>';
}
/* 「ランダム」の印（さいころ） */
function dice(box){
 function die(x,y,r,f,dots){var o='<g transform="translate('+x+' '+y+') rotate('+r+')"><rect x="-44" y="-44" width="88" height="88" rx="17" fill="'+f+'"/>',i;
  for(i=0;i<dots.length;i+=2)o+='<circle cx="'+dots[i]*23+'" cy="'+dots[i+1]*23+'" r="9.500" fill="#fff"/>';return o+'</g>';}
 box.innerHTML='<svg viewBox="0 -12 300 200">'+die(104,86,-14,'#3f7bff',[-1,-1,1,1,0,0])+die(202,104,13,'#ff4a4a',[-1,-1,1,-1,-1,1,1,1,0,0])+'</svg>';
}
/* ランダム：30種類をよく混ぜて順に出す。ひと回りするまで同じ動物は出ない */
var bag=[];
function pick(prev){
 var i,j,t,l=window.PETS.list;
 if(!bag.length){for(i=0;i<l.length;i++)bag.push(l[i][0]);for(i=bag.length-1;i>0;i--){j=Math.floor(Math.random()*(i+1));t=bag[i];bag[i]=bag[j];bag[j]=t;}if(bag[bag.length-1]===prev)bag.unshift(bag.pop());}
 return bag.pop();
}
/* 次に出る動物の絵を先に読み込んでおく */
function preload(id){var m=new Image();m.src=BASE+id+V;return m;}
window.PETS={make:make,thumb:thumb,dice:dice,pick:pick,preload:preload,list:[
 ['rabbit','Rabbit'],
 ['shiba','Shiba'],['poodle','Poodle'],['dachs','Dachshund'],['chihua','Chihuahua'],['corgi','Corgi'],['golden','Golden'],['french','French bulldog'],
 ['tabby','Orange cat'],['hachi','Tuxedo cat'],['mike','Calico cat'],['kuro','Black cat'],['kiji','Brown tabby'],['siam','Siamese'],
 ['budgie','Budgie'],['cocka','Cockatiel'],['buncho','Java sparrow'],['love','Lovebird'],['owl','Owl'],['duck','Duck'],['penguin','Penguin'],
 ['hamster','Hamster'],['guinea','Guinea pig'],['hedge','Hedgehog'],['ferret','Ferret'],['pig','Pig'],['sheep','Sheep'],
 ['iguana','Iguana'],['turtle','Turtle'],['frog','Frog']]};
})();
