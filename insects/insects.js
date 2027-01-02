/* 昆虫の時計（Insect Clock）に出てくる50種類の昆虫。
   絵は tools/petgen の道具で描いたコマ（img/名前.png が一覧、-s が選ぶ画面用）。
   コマの並び：0 とまる 1〜3 少し動く 4・5 触角 6〜 跳ぶ／歩く（飛ぶ虫は 4〜8 が羽ばたき）
   古い iPad の Safari でも動くよう、昔ながらの書き方にしている */
(function(){
var BASE=(function(){var s=document.getElementsByTagName('script'),u=s[s.length-1].src;return u.slice(0,u.lastIndexOf('/')+1)+'img/';})();
var V='.png?v=1',X=-10,Y=-31,W=320,H=235.294,uid=0;
/* one:1歩の時間 w:足の速さ。歩く動物だけ */
var WALK={kabuto:{one:2000,w:9},hercules:{one:2200,w:8},caucasus:{one:2100,w:9},nokogiri:{one:1900,w:10},miyama:{one:1900,w:10},ookuwa:{one:2000,w:9},giraffe:{one:2000,w:9},kamikiri:{one:1800,w:11},hanmyou:{one:1400,w:19},zou:{one:2600,w:7},gengoro:{one:1800,w:12},goliath:{one:2200,w:8},kamakiri:{one:2300,w:7},hanakama:{one:2400,w:7},ari:{one:1400,w:20},nanafushi:{one:3000,w:5}},
 /* 羽ばたきの速さ。0 は目に見えないほど速い（コマを交互に出す） */
 BIRD={kanabun:0,kogane:0,tamamushi:0,tentou:0,kiiro:0,hotaru:0,ageha:95,monshiro:95,monki:95,morpho:95,monarch:95,omurasaki:95,aosuji:95,shijimi:95,kujaku:95,luna:95,sukashiba:0,akatombo:0,oniyanma:0,shiokara:0,ginyanma:0,itotombo:0,minmin:0,abura:0,kuma:0,higurashi:0,mitsubachi:0,kumabachi:0},
 /* 鳴く虫・羽音のする虫 */
 VOICE={abura:1,caucasus:1,hercules:1,higurashi:1,kabuto:1,kamikiri:1,kanabun:1,kirigirisu:1,kogane:1,koorogi:1,kuma:1,kumabachi:1,kutsuwa:1,minmin:1,mitsubachi:1,shouryou:1,suzumushi:1,tamamushi:1,tonosama:1};
function frame(id,k,nod,wig,blink,step,amp){
 if(id in BIRD){if(k>0.3)return BIRD[id]?4+Math.round((0.5-0.5*Math.cos(new Date().getTime()/BIRD[id]))*4):[4,7,5,8][Math.floor(new Date().getTime()/34)%4];}
 else if(WALK[id]){if(amp>0.3)return 6+((Math.floor(step/(Math.PI*2)*10+0.5)%10)+10)%10;}
 else if(k>0.08)return 5+Math.max(1,Math.min(6,Math.round(k*6)));
 if(blink)return 1;
 if(!(id in BIRD)&&Math.abs(wig)>4)return wig>0?4:5;
 return nod>0.45?2:nod<-0.45?3:0;
}
/* 箱の中に虫を置いて、姿勢を変える関数を返す。k:0座る〜1跳ぶ ／ nod:首 ／ wig:耳 ／ blink:まばたき ／ step:足の進み ／ amp:歩幅 */
function make(box,id){
 var u='pet'+(++uid),c=id in BIRD?3:4,r=WALK[id]?4:3,at=-1;
 box.innerHTML='<svg viewBox="0 -12 300 200" xmlns:xlink="http://www.w3.org/1999/xlink"><defs><clipPath id="'+u+'"><rect x="'+X+'" y="'+Y+'" width="'+W+'" height="'+H+'"/></clipPath></defs>'+
  '<g class="rb"><g clip-path="url(#'+u+')"><image class="im" x="'+X+'" y="'+Y+'" width="'+W*c+'" height="'+H*r+'" preserveAspectRatio="none" xlink:href="'+BASE+id+V+'"/></g></g></svg>';
 var im=box.querySelector('.im'),rb=box.querySelector('.rb');
 function pose(k,nod,wig,blink,step,amp){
  var f=frame(id,k||0,nod||0,wig||0,blink,step||0,amp||0);if(f===at)return;at=f;
  im.setAttribute('x',X-W*(f%c));im.setAttribute('y',Y-H*Math.floor(f/c));
 }
 pose(0,0,0,false);
 return {walk:WALK[id]||null,fly:id in BIRD,pose:pose,root:function(t){rb.setAttribute('transform',t);}};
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
/* ランダム：50種類をよく混ぜて順に出す。ひと回りするまで同じ虫は出ない */
var bag=[];
function pick(prev){
 var i,j,t,l=window.BUGS.list;
 if(!bag.length){for(i=0;i<l.length;i++)bag.push(l[i][0]);for(i=bag.length-1;i>0;i--){j=Math.floor(Math.random()*(i+1));t=bag[i];bag[i]=bag[j];bag[j]=t;}if(bag[bag.length-1]===prev)bag.unshift(bag.pop());}
 return bag.pop();
}
/* 次に出る虫の絵を先に読み込んでおく */
function preload(id){var m=new Image();m.src=BASE+id+V;return m;}
window.BUGS={make:make,thumb:thumb,dice:dice,pick:pick,preload:preload,voice:function(id){return !!VOICE[id];},has:function(id){return id in WALK||id in BIRD||id==='tonosama'||id==='shouryou'||id==='kirigirisu'||id==='kutsuwa'||id==='koorogi'||id==='suzumushi';},list:[
 ['kabuto','Rhino beetle','カブトムシ'],
 ['hercules','Hercules beetle','ヘラクレスオオカブト'],
 ['caucasus','Caucasus beetle','コーカサスオオカブト'],
 ['nokogiri','Saw stag beetle','ノコギリクワガタ'],
 ['miyama','Miyama stag','ミヤマクワガタ'],
 ['ookuwa','Giant stag beetle','オオクワガタ'],
 ['giraffe','Giraffe stag','ギラファノコギリクワガタ'],
 ['kanabun','Drone beetle','カナブン'],
 ['kogane','Scarab beetle','コガネムシ'],
 ['tamamushi','Jewel beetle','タマムシ'],
 ['tentou','Ladybug','ナナホシテントウ'],
 ['kiiro','Yellow ladybug','キイロテントウ'],
 ['kamikiri','Longhorn beetle','ゴマダラカミキリ'],
 ['hanmyou','Tiger beetle','ハンミョウ'],
 ['hotaru','Firefly','ゲンジボタル'],
 ['zou','Weevil','ゾウムシ'],
 ['gengoro','Diving beetle','ゲンゴロウ'],
 ['goliath','Goliath beetle','ゴライアスハナムグリ'],
 ['ageha','Swallowtail','ナミアゲハ'],
 ['monshiro','Cabbage white','モンシロチョウ'],
 ['monki','Clouded yellow','モンキチョウ'],
 ['morpho','Blue morpho','モルフォチョウ'],
 ['monarch','Monarch','オオカバマダラ'],
 ['omurasaki','Purple emperor','オオムラサキ'],
 ['aosuji','Bluebottle','アオスジアゲハ'],
 ['shijimi','Blue','ヤマトシジミ'],
 ['kujaku','Peacock butterfly','クジャクチョウ'],
 ['luna','Luna moth','オオミズアオ'],
 ['sukashiba','Hawk moth','オオスカシバ'],
 ['akatombo','Red dragonfly','アキアカネ'],
 ['oniyanma','Golden-ringed dragonfly','オニヤンマ'],
 ['shiokara','Skimmer dragonfly','シオカラトンボ'],
 ['ginyanma','Emperor dragonfly','ギンヤンマ'],
 ['itotombo','Damselfly','イトトンボ'],
 ['tonosama','Migratory locust','トノサマバッタ'],
 ['shouryou','Long-headed locust','ショウリョウバッタ'],
 ['kirigirisu','Katydid','キリギリス'],
 ['kutsuwa','Giant katydid','クツワムシ'],
 ['koorogi','Field cricket','エンマコオロギ'],
 ['suzumushi','Bell cricket','スズムシ'],
 ['kamakiri','Praying mantis','オオカマキリ'],
 ['hanakama','Orchid mantis','ハナカマキリ'],
 ['minmin','Robust cicada','ミンミンゼミ'],
 ['abura','Large brown cicada','アブラゼミ'],
 ['kuma','Bear cicada','クマゼミ'],
 ['higurashi','Evening cicada','ヒグラシ'],
 ['mitsubachi','Honey bee','ミツバチ'],
 ['kumabachi','Carpenter bee','クマバチ'],
 ['ari','Carpenter ant','クロオオアリ'],
 ['nanafushi','Stick insect','ナナフシ']]};
})();
