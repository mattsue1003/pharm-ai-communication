// 掃 QR 即時搶答（主持端）。手機端是 play.html。
// 連線：公開 MQTT 轉送站（兩個同時連，任一個通就能用）；只傳暱稱與選項編號。
(function(){
  const box=document.getElementById('live-sets');if(!box)return;
  const SETS=JSON.parse(box.textContent);
  const BROKERS=['wss://broker.emqx.io:8084/mqtt','wss://broker.hivemq.com:8884/mqtt'];
  const COL=['mag','blue','amber','green','sky','ink'],MARK=['▲','◆','●','■','★','♥'];
  const L={room:null,sid:Math.random().toString(36).slice(2,8),seq:0,clients:[],players:new Map(),log:[],scores:new Map(),cur:null,on:false,beat:null,askN:0,rd:0};
  const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const load=src=>new Promise((ok,no)=>{if(document.querySelector('script[data-l="'+src+'"]'))return ok();const s=document.createElement('script');s.src=src;s.dataset.l=src;s.onload=ok;s.onerror=no;document.head.appendChild(s)});
  const up=()=>L.clients.some(c=>c.connected);
  const send=(sub,obj,opt)=>{const m=JSON.stringify(obj);L.clients.forEach(c=>{if(c.connected)c.publish('othdeck/v1/'+L.room+'/'+sub,m,opt||{})})};
  const widgets=[...document.querySelectorAll('[data-live]')].map(el=>({el,set:el.dataset.live,qi:0,phase:'lobby',answers:new Map(),manual:[],left:0,timer:null,scored:{}}));

  // ── 背景音樂（YouTube 播放器，每題播、公布答案停，兩首輪流）──
  const MU={vol:(()=>{try{const v=localStorage.getItem('quiz-vol');return v==null?70:+v}catch(e){return 70}})(),on:true,p:null,ready:null,cur:null,pos:{},play:false,el:null,W:null,trk:0};
  function ytApi(){if(MU.ready)return MU.ready;MU.ready=new Promise(ok=>{if(window.YT&&YT.Player)return ok();const pv=window.onYouTubeIframeAPIReady;window.onYouTubeIframeAPIReady=()=>{if(pv)pv();ok()};load('https://www.youtube.com/iframe_api').catch(()=>{})});return MU.ready}
  function muBox(W){if(MU.el)return;const d=document.createElement('div');d.className='live-music';d.innerHTML='<div class="lm-v"><div id="lm-player"></div></div><div class="lm-side"><div class="lm-h" style="display:flex"><b>'+(SETS[W.set].poll?'調查音樂':'搶答音樂')+'</b><span data-mn></span></div><div class="lm-b" style="flex-direction:row"><button data-m="tog">關閉</button><button data-m="next">換一首</button></div><div class="lm-vol"><span>音量</span><input type="range" min="0" max="100" step="5" aria-label="音量"><b></b></div></div>';document.body.appendChild(d);MU.el=d;
    const rg=d.querySelector('.lm-vol input'),rb=d.querySelector('.lm-vol b');rg.value=MU.vol;rb.textContent=MU.vol;
    rg.addEventListener('input',()=>{MU.vol=+rg.value;rb.textContent=MU.vol;try{localStorage.setItem('quiz-vol',MU.vol)}catch(e){}if(MU.p&&MU.p.setVolume)MU.p.setVolume(MU.vol)});rg.addEventListener('change',()=>rg.blur());
    ['keydown','keyup'].forEach(t=>d.addEventListener(t,e=>{if(e.target===rg)e.stopPropagation()}));
    d.querySelector('[data-m="tog"]').onclick=e=>{e.currentTarget.blur();MU.on=!MU.on;e.currentTarget.textContent=MU.on?'關閉':'開啟';if(!MU.on)muStop();else if(MU.W&&MU.W.phase==='q')muPlay(MU.W);pub()};
    d.querySelector('[data-m="next"]').onclick=e=>{e.currentTarget.blur();const M=SETS[MU.W.set].music;MU.trk=(MU.trk+1)%M.length;if(MU.play)muPlay(MU.W,true);else muName();pub()};
    setInterval(()=>{const s=MU.W&&MU.W.el.closest('.slide');const sh=!!(s&&s.offsetParent&&isCur(s));if(sh){const bp=document.querySelector('.bgm-pan.show');if(bp&&!d.classList.contains('show'))bp.classList.remove('show')}d.classList.toggle('show',!!(s&&s.offsetParent&&getComputedStyle(s).visibility!=='hidden'&&s.getBoundingClientRect().width>0&&isCur(s)))},400)}
  function isCur(s){const r=s.getBoundingClientRect();return r.left<innerWidth*.5&&r.right>innerWidth*.5&&r.top<innerHeight*.6&&r.bottom>innerHeight*.4}
  function muName(){const M=SETS[MU.W.set].music;const lb=MU.el&&MU.el.querySelector('.lm-h b');if(lb)lb.textContent=SETS[MU.W.set].poll?'調查音樂':'搶答音樂';const n=MU.el&&MU.el.querySelector('[data-mn]');if(n)n.textContent=M[MU.trk].name}
  async function muPlay(W,force){MU.W=W;const M=SETS[W.set].music;if(!M||!M.length||!MU.on)return;muBox(W);muName();await ytApi();
    const id=M[MU.trk].id;let at=MU.pos[id]||0;if(window.deckBgm)deckBgm.duck();
    if(!MU.p){MU.p=new YT.Player('lm-player',{width:240,height:135,videoId:id,playerVars:{start:Math.floor(at),playsinline:1,rel:0,controls:1},events:{onReady:e=>{e.target.setVolume(MU.vol);if(MU.want)e.target.playVideo()}}});MU.cur=id;MU.want=true;MU.play=true;return}
    MU.want=true;MU.play=true;
    if(MU.cur!==id||force){MU.cur=id;MU.p.loadVideoById({videoId:id,startSeconds:at})}else MU.p.playVideo()}
  function muStop(){MU.want=false;if(window.deckBgm)deckBgm.unduck();if(!MU.play)return;MU.play=false;if(MU.p&&MU.p.getCurrentTime){const t=MU.p.getCurrentTime(),d=MU.p.getDuration()||0;MU.pos[MU.cur]=(d&&t>d-30)?0:t;MU.p.pauseVideo()}}
  function muState(){if(!MU.W)return null;const M=SETS[MU.W.set].music;if(!M||!M.length)return null;const id=MU.cur||M[MU.trk].id;let at=MU.pos[id]||0;try{if(MU.p&&MU.p.getCurrentTime)at=MU.p.getCurrentTime()}catch(e){}return{id,at:Math.round(at),play:MU.on&&MU.play}}
  function playUrl(){const u=new URL('play.html',location.href);u.search='?r='+L.room;u.hash='';return u.href}
  function stateOf(W){
    if(!W||W.phase==='lobby')return{phase:'lobby'};
    const S=SETS[W.set],q=S.qs[W.qi],st={qid:W.qid,set:W.set,qi:W.qi,total:S.qs.length,phase:W.phase,q:{t:q.t,o:q.o||[],limit:q.limit||0,poll:q.ok==null,multi:!!q.multi,text:!!q.text}};
    if(W.phase==='q')st.left=W.left;
    if(W.phase==='reveal'){st.ok=q.ok;st.exp=q.exp||''}
    if((W.phase==='reveal'||W.phase==='end')&&!S.poll){const r=rank();st.top=r.slice(0,5).map(x=>({n:x.name,s:x.score}));st.rk={};r.forEach((x,i)=>st.rk[x.id]=i+1)}
    return st;
  }
  function pub(){if(!L.on)return;const st=stateOf(L.cur);st.sid=L.sid;st.rd=L.rd;const mu=muState();if(mu&&L.cur===MU.W)st.mu=mu;st.seq=++L.seq;st.n=L.players.size;send('state',st,{retain:true})}
  function logA(W,q,id,name,ans,ms,ok){L.log.push({t:new Date().toLocaleTimeString('zh-TW',{hour12:false}),set:SETS[W.set].title||W.set,no:W.qi+1,q:q.t,name,id,ans,ok,ms});try{localStorage.setItem('live-log-'+L.room,JSON.stringify(L.log.slice(-5000)))}catch(e){}}
  function csvDl(){const c=v=>{v=v==null?'':String(v);return /[",\n]/.test(v)?'"'+v.replace(/"/g,'""')+'"':v};
    const rows=[['時間','活動','題號','題目','名字','作答','答對','作答秒數']];L.log.forEach(r=>rows.push([r.t,r.set,r.no,r.q,r.name,r.ans,r.ok==null?'':(r.ok?'對':'錯'),r.ms?(r.ms/1000).toFixed(1):'']));
    const rk=rank();if(rk.length){rows.push([]);rows.push(['搶答總排名','','名次','','名字','總分']);rk.forEach((x,i)=>rows.push(['','',i+1,'',x.name,x.score]))}
    const blob=new Blob(['\ufeff'+rows.map(r=>r.map(c).join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'});
    const a=document.createElement('a');a.href=URL.createObjectURL(blob);const d=new Date();a.download='作答紀錄_'+(d.getMonth()+1)+'-'+d.getDate()+'_'+d.getHours()+'點'+String(d.getMinutes()).padStart(2,'0')+'.csv';document.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},500)}
  function rank(){return[...L.scores.entries()].map(([id,s])=>({id,name:s.name,score:s.score})).sort((a,b)=>b.score-a.score)}
  function onMsg(topic,raw){let m;try{m=JSON.parse(raw)}catch(e){return}
    const k=topic.split('/').pop();if(!m||!m.id)return;const name=String(m.name||'').slice(0,12)||'匿名';
    if(k==='join'){const isNew=!L.players.has(m.id);L.players.set(m.id,name);if(isNew)widgets.forEach(W=>{if(W.phase==='lobby')lobby(W);else count(W)})}
    if(k==='ans'){L.players.set(m.id,name);const W=L.cur;if(!W||W.phase!=='q'||m.qid!==W.qid)return;
      const q=SETS[W.set].qs[W.qi];
      if(q.text){const t=String(m.txt||'').replace(/\s+/g,' ').trim().slice(0,60);if(!t)return;const mk=m.id+':'+(m.mid||t);if(W.seen.has(mk))return;W.seen.add(mk);const n=W.tcount.get(m.id)||0;if(n>=3)return;W.tcount.set(m.id,n+1);W.notes.push({t,name});logA(W,q,m.id,name,t,0,null);W.answers.set(m.id,{a:[],name});wall(W);count(W);return}
      if(W.answers.has(m.id))return;
      if(q.multi){const arr=[...new Set((Array.isArray(m.a)?m.a:[m.a]).filter(x=>Number.isInteger(x)&&x>=0&&x<q.o.length))];if(!arr.length)return;W.answers.set(m.id,{a:arr,ms:0,name});logA(W,q,m.id,name,arr.map(i=>q.o[i]).join('、'),0,null);count(W);return}
      if(!(m.a>=0&&m.a<q.o.length))return;W.answers.set(m.id,{a:m.a,ms:+m.ms||0,name});logA(W,q,m.id,name,q.o[m.a],+m.ms||0,q.ok==null?null:m.a===q.ok);count(W)}
  }
  async function open(W){
    W.el.innerHTML='<p class="live-msg">連線中…</p>';
    try{await load('lib/mqtt.min.js');await load('lib/qrcode.js')}catch(e){W.el.innerHTML='<p class="live-msg">元件載入失敗，請重新整理再試。</p>';return}
    if(!L.on){let r=null;try{r=sessionStorage.getItem('live-room')}catch(e){}
      L.room=r||String(1000+Math.floor(Math.random()*9000));try{sessionStorage.setItem('live-room',L.room)}catch(e){}
      L.clients=BROKERS.map((u,i)=>{const c=mqtt.connect(u,{clientId:'h'+L.sid+i,reconnectPeriod:3000,connectTimeout:8000});
        c.on('connect',()=>{c.subscribe(['othdeck/v1/'+L.room+'/join','othdeck/v1/'+L.room+'/ans'],{qos:1});pub();widgets.forEach(dot)});
        c.on('close',()=>widgets.forEach(dot));c.on('message',(t,p)=>onMsg(t,p.toString()));c.on('error',()=>{});return c});
      L.on=true;L.beat=setInterval(pub,2000)}
    widgets.forEach(X=>{if(X.phase==='lobby')lobby(X)});
  }
  function dot(W){const d=W.el.querySelector('.live-dot');if(d){d.classList.toggle('ok',up());d.title=up()?'已連線':'連線中斷，重連中'}}
  function count(W){const c=W.el.querySelector('[data-cnt]');if(c)c.textContent=W.answers.size;const n=W.el.querySelector('[data-n]');if(n)n.textContent=L.players.size;
    if(W.phase==='q'&&SETS[W.set].poll)bars(W)}
  function tally(W){const q=SETS[W.set].qs[W.qi],c=(q.o||[]).map((_,i)=>W.manual[i]||0);W.answers.forEach(a=>(Array.isArray(a.a)?a.a:[a.a]).forEach(i=>{if(c[i]!=null)c[i]++}));return c}
  function wall(W){const el=W.el.querySelector('.live-wall');if(!el)return;
    el.innerHTML=W.notes.map((n,i)=>'<button class="live-note" data-i="'+i+'" style="--c:var(--'+COL[i%5]+')"><span>'+esc(n.t)+'</span><small>'+esc(n.name)+'</small></button>').reverse().join('')||'<p class="live-msg">等待第一則留言…</p>';
    el.querySelectorAll('.live-note').forEach(b=>b.addEventListener('click',()=>{W.notes.splice(+b.dataset.i,1);wall(W);const c=W.el.querySelector('[data-notes]');if(c)c.textContent=W.notes.length}));
    const c=W.el.querySelector('[data-notes]');if(c)c.textContent=W.notes.length}
  function bars(W){if(SETS[W.set].qs[W.qi].text)return;const c=tally(W),max=Math.max(1,...c);W.el.querySelectorAll('.live-opt').forEach((b,i)=>{b.querySelector('u').textContent=c[i];b.style.setProperty('--w',(c[i]/max*100)+'%')})}

  function lobby(W){
    if(MU.W===W)muStop();W.phase='lobby';const S=SETS[W.set];
    if(!L.on){W.el.innerHTML='<div class="live-start"><div><b>'+esc(S.title)+'</b><p>'+esc(S.intro)+'</p></div><button class="live-btn" data-a="open">開啟手機作答</button><p class="live-tip">按下後會出現 QR code。學員用手機掃描、輸入暱稱就能作答，不用安裝、不用註冊。</p></div>';bind(W);return}
    const q=qrcode(0,'M');q.addData(playUrl());q.make();
    const names=[...L.players.values()].slice(-18).map(n=>'<i>'+esc(n)+'</i>').join('');
    W.el.innerHTML='<div class="live-lobby"><div class="live-qr">'+q.createSvgTag({cellSize:8,margin:2,scalable:true})+'<span>房號 <b>'+L.room+'</b></span></div>'+
      '<div class="live-side"><div class="live-steps"><p><em>1</em>手機相機掃左邊的 QR code</p><p><em>2</em>輸入暱稱，按「加入」</p><p><em>3</em>看到「等待開始」就準備好了</p></div>'+
      '<div class="live-join"><span class="live-dot'+(up()?' ok':'')+'"></span><b data-n>'+L.players.size+'</b><span>人已加入</span><div class="live-names">'+names+'</div></div>'+
      '<div class="live-row"><button class="live-btn" data-a="start">'+(S.poll?(S.qs.length>1?'開始調查':'開始投票'):'開始第 1 題')+'</button><a class="pill" href="'+playUrl()+'" target="_blank" rel="noopener">開啟作答頁 ↗</a></div></div></div>';
    bind(W);
  }
  function ask(W,qi){
    widgets.forEach(X=>{if(X!==W&&X.timer){clearInterval(X.timer);X.timer=null}});
    L.cur=W;W.qi=qi;W.qid=++L.askN;W.phase='q';W.answers=new Map();W.manual=[];W.notes=[];W.tcount=new Map();W.seen=new Set();const S=SETS[W.set],q=S.qs[qi];W.left=q.limit||0;
    const opts=(q.o||[]).map((t,i)=>'<button class="live-opt" style="--c:var(--'+COL[i]+')" data-o="'+i+'"><em>'+MARK[i]+'</em><span>'+esc(t)+'</span><u></u></button>').join('');
    W.el.innerHTML='<div class="live-q'+(S.poll?' lp':'')+(S.qs.length>1?' mq':'')+'"><div class="live-main"><p class="live-no">'+(S.poll?'即時調查'+(S.qs.length>1?'　'+(qi+1)+'／'+S.qs.length:'')+(q.multi?'　可複選':'')+(q.text?'　手機打一句話':''):'第 '+(qi+1)+'／'+S.qs.length+' 題')+'</p><p class="live-t">'+esc(q.t)+'</p>'+(q.text?'<div class="live-wall"></div>':'<div class="live-opts n'+q.o.length+'">'+opts+'</div>')+'<p class="live-exp" hidden></p></div>'+
      '<div class="live-panel">'+(q.limit?'<div class="live-clock"><b data-left>'+W.left+'</b><span>秒</span></div>':'')+'<div class="live-stat"><span class="live-dot'+(up()?' ok':'')+'"></span><b data-cnt>0</b><span>／<i data-n>'+L.players.size+'</i> 人已作答</span></div>'+
      '<div class="live-mini"></div><button class="live-btn" data-a="reveal">'+(q.text?'結束收件':S.poll?'結束投票':'公布答案')+'</button><p class="live-tip">'+(q.text?'每人最多 3 則、每則 60 字。點一下留言可以從牆上拿掉。':S.poll?'沒掃 QR 的人可以在聊天室打數字，講師點選項幫忙加 1 票。':'房號 '+L.room)+'</p></div></div>';
    miniQr(W);bind(W);if(q.text)wall(W);else if(S.poll)bars(W);
    if(S.music&&S.music.length){MU.trk=qi%S.music.length;muPlay(W)}else if(MU.play)muStop();
    pub();
    if(q.limit)W.timer=setInterval(()=>{W.left--;const b=W.el.querySelector('[data-left]');if(b)b.textContent=Math.max(0,W.left);if(W.left<=0){clearInterval(W.timer);W.timer=null;setTimeout(()=>{if(W.phase==='q')reveal(W)},900)}},1000);
  }
  function miniQr(W){const m=W.el.querySelector('.live-mini');if(!m)return;const q=qrcode(0,'M');q.addData(playUrl());q.make();m.innerHTML=q.createSvgTag({cellSize:4,margin:1,scalable:true})}
  function reveal(W){
    if(W.timer){clearInterval(W.timer);W.timer=null}
    if(MU.W===W)muStop();
    const S=SETS[W.set],q=S.qs[W.qi],key=W.set+':'+W.qi;W.phase='reveal';
    if(q.ok!=null&&!W.scored[key]){W.scored[key]=1;const lim=(q.limit||20)*1000;
      W.answers.forEach((a,id)=>{const s=L.scores.get(id)||{name:a.name,score:0};s.name=a.name;if(a.a===q.ok)s.score+=500+Math.round(500*(1-Math.min(a.ms,lim)/lim));L.scores.set(id,s)})}
    W.el.querySelector('.live-q').classList.add('shown');bars(W);
    W.el.querySelectorAll('.live-opt').forEach((b,i)=>{if(q.ok!=null)b.classList.add(i===q.ok?'ok':'no')});
    const e=W.el.querySelector('.live-exp');if(q.exp){e.textContent=q.exp;e.hidden=false}
    const last=W.qi>=S.qs.length-1,p=W.el.querySelector('.live-panel');
    const top=S.poll?'':'<ol class="live-top">'+(rank().slice(0,5).map(x=>'<li><span>'+esc(x.name)+'</span><b>'+x.score+'</b></li>').join('')||'<li class="none">還沒有人得分</li>')+'</ol>';
    p.innerHTML=(S.poll?(q.text?'<div class="live-stat"><b data-notes>'+W.notes.length+'</b><span>則留言</span></div>':'<div class="live-stat"><b>'+(q.multi?W.answers.size:tally(W).reduce((a,b)=>a+b,0))+'</b><span>'+(q.multi?'人作答':'票')+'</span></div>'):'<p class="live-no">目前前五名</p>')+top+
      (S.poll?(last?'<button class="live-btn" data-a="again">'+(S.qs.length>1?'從第 1 題重來':'重新投票')+'</button>':'<button class="live-btn" data-a="next">下一題</button>'):'<button class="live-btn" data-a="'+(last?'end':'next')+'">'+(last?'看總排名':'下一題')+'</button>')+'<button class="live-dl" data-a="dl">下載作答（Excel）</button><p class="live-tip">答對 '+(q.ok!=null?[...W.answers.values()].filter(a=>a.a===q.ok).length+'／'+W.answers.size+' 人':'')+'</p>';
    if(S.poll)p.querySelector('.live-tip').textContent=q.text?'點一下留言可以從牆上拿掉。':'點選項可以手動加 1 票（右鍵減 1）。';
    bind(W);pub();
  }
  function end(W){if(MU.W===W)muStop();W.phase='end';const r=rank(),medal=['1','2','3','4','5'];
    W.el.innerHTML='<div class="live-end"><p class="live-t">總排名</p><ol class="live-top big">'+(r.slice(0,5).map((x,i)=>'<li><em>'+medal[i]+'</em><span>'+esc(x.name)+'</span><b>'+x.score+'</b></li>').join('')||'<li class="none">沒有人作答</li>')+'</ol><div class="live-row"><span class="muted">共 '+L.players.size+' 人參加。手機上會看到自己的名次。</span><button class="pill" data-a="dl">下載作答（Excel）</button><button class="pill" data-a="restart">再玩一次</button></div></div>';
    bind(W);pub();
  }
  function bind(W){
    W.el.querySelectorAll('[data-a]').forEach(b=>b.addEventListener('click',()=>{b.blur();const a=b.dataset.a;
      if(a==='open')open(W);else if(a==='start'||a==='again')ask(W,0);else if(a==='reveal')reveal(W);else if(a==='next')ask(W,W.qi+1);else if(a==='end')end(W);else if(a==='dl')csvDl();
      else if(a==='restart'){L.rd++;L.scores.clear();W.scored={};lobby(W);L.cur=W;pub()}}));
    W.el.querySelectorAll('.live-opt').forEach(b=>{const add=d=>{const S=SETS[W.set];if(!(S.poll||W.phase==='reveal'))return;const i=+b.dataset.o;W.manual[i]=Math.max(0,(W.manual[i]||0)+d);bars(W)};
      b.addEventListener('click',()=>{b.blur();add(1)});b.addEventListener('contextmenu',e=>{e.preventDefault();add(-1)})});
  }
  widgets.forEach(lobby);
})();
