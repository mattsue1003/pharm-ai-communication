// 掃 QR 即時搶答（主持端）。手機端是 play.html。
// 連線：公開 MQTT 轉送站（兩個同時連，任一個通就能用）；只傳暱稱與選項編號。
(function(){
  const box=document.getElementById('live-sets');if(!box)return;
  const SETS=JSON.parse(box.textContent);
  const BROKERS=['wss://broker.emqx.io:8084/mqtt','wss://broker.hivemq.com:8884/mqtt'];
  const COL=['mag','blue','amber','green','sky','ink'],MARK=['▲','◆','●','■','★','♥'];
  const L={room:null,sid:Math.random().toString(36).slice(2,8),seq:0,clients:[],players:new Map(),scores:new Map(),cur:null,on:false,beat:null,askN:0,rd:0};
  const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const load=src=>new Promise((ok,no)=>{if(document.querySelector('script[data-l="'+src+'"]'))return ok();const s=document.createElement('script');s.src=src;s.dataset.l=src;s.onload=ok;s.onerror=no;document.head.appendChild(s)});
  const up=()=>L.clients.some(c=>c.connected);
  const send=(sub,obj,opt)=>{const m=JSON.stringify(obj);L.clients.forEach(c=>{if(c.connected)c.publish('othdeck/v1/'+L.room+'/'+sub,m,opt||{})})};
  const widgets=[...document.querySelectorAll('[data-live]')].map(el=>({el,set:el.dataset.live,qi:0,phase:'lobby',answers:new Map(),manual:[],left:0,timer:null,scored:{}}));

  function playUrl(){const u=new URL('play.html',location.href);u.search='?r='+L.room;u.hash='';return u.href}
  function stateOf(W){
    if(!W||W.phase==='lobby')return{phase:'lobby'};
    const S=SETS[W.set],q=S.qs[W.qi],st={qid:W.qid,set:W.set,qi:W.qi,total:S.qs.length,phase:W.phase,q:{t:q.t,o:q.o||[],limit:q.limit||0,poll:q.ok==null,multi:!!q.multi,text:!!q.text}};
    if(W.phase==='q')st.left=W.left;
    if(W.phase==='reveal'){st.ok=q.ok;st.exp=q.exp||''}
    if((W.phase==='reveal'||W.phase==='end')&&!S.poll){const r=rank();st.top=r.slice(0,5).map(x=>({n:x.name,s:x.score}));st.rk={};r.forEach((x,i)=>st.rk[x.id]=i+1)}
    return st;
  }
  function pub(){if(!L.on)return;const st=stateOf(L.cur);st.sid=L.sid;st.rd=L.rd;st.seq=++L.seq;st.n=L.players.size;send('state',st,{retain:true})}
  function rank(){return[...L.scores.entries()].map(([id,s])=>({id,name:s.name,score:s.score})).sort((a,b)=>b.score-a.score)}
  function onMsg(topic,raw){let m;try{m=JSON.parse(raw)}catch(e){return}
    const k=topic.split('/').pop();if(!m||!m.id)return;const name=String(m.name||'').slice(0,12)||'匿名';
    if(k==='join'){const isNew=!L.players.has(m.id);L.players.set(m.id,name);if(isNew)widgets.forEach(W=>{if(W.phase==='lobby')lobby(W);else count(W)})}
    if(k==='ans'){L.players.set(m.id,name);const W=L.cur;if(!W||W.phase!=='q'||m.qid!==W.qid)return;
      const q=SETS[W.set].qs[W.qi];
      if(q.text){const t=String(m.txt||'').replace(/\s+/g,' ').trim().slice(0,60);if(!t)return;const mk=m.id+':'+(m.mid||t);if(W.seen.has(mk))return;W.seen.add(mk);const n=W.tcount.get(m.id)||0;if(n>=3)return;W.tcount.set(m.id,n+1);W.notes.push({t,name});W.answers.set(m.id,{a:[],name});wall(W);count(W);return}
      if(W.answers.has(m.id))return;
      if(q.multi){const arr=[...new Set((Array.isArray(m.a)?m.a:[m.a]).filter(x=>Number.isInteger(x)&&x>=0&&x<q.o.length))];if(!arr.length)return;W.answers.set(m.id,{a:arr,ms:0,name});count(W);return}
      if(!(m.a>=0&&m.a<q.o.length))return;W.answers.set(m.id,{a:m.a,ms:+m.ms||0,name});count(W)}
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
    W.phase='lobby';const S=SETS[W.set];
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
    miniQr(W);bind(W);if(q.text)wall(W);else if(S.poll)bars(W);pub();
    if(q.limit)W.timer=setInterval(()=>{W.left--;const b=W.el.querySelector('[data-left]');if(b)b.textContent=Math.max(0,W.left);if(W.left<=0){clearInterval(W.timer);W.timer=null;setTimeout(()=>{if(W.phase==='q')reveal(W)},900)}},1000);
  }
  function miniQr(W){const m=W.el.querySelector('.live-mini');if(!m)return;const q=qrcode(0,'M');q.addData(playUrl());q.make();m.innerHTML=q.createSvgTag({cellSize:4,margin:1,scalable:true})}
  function reveal(W){
    if(W.timer){clearInterval(W.timer);W.timer=null}
    const S=SETS[W.set],q=S.qs[W.qi],key=W.set+':'+W.qi;W.phase='reveal';
    if(q.ok!=null&&!W.scored[key]){W.scored[key]=1;const lim=(q.limit||20)*1000;
      W.answers.forEach((a,id)=>{const s=L.scores.get(id)||{name:a.name,score:0};s.name=a.name;if(a.a===q.ok)s.score+=500+Math.round(500*(1-Math.min(a.ms,lim)/lim));L.scores.set(id,s)})}
    W.el.querySelector('.live-q').classList.add('shown');bars(W);
    W.el.querySelectorAll('.live-opt').forEach((b,i)=>{if(q.ok!=null)b.classList.add(i===q.ok?'ok':'no')});
    const e=W.el.querySelector('.live-exp');if(q.exp){e.textContent=q.exp;e.hidden=false}
    const last=W.qi>=S.qs.length-1,p=W.el.querySelector('.live-panel');
    const top=S.poll?'':'<ol class="live-top">'+(rank().slice(0,5).map(x=>'<li><span>'+esc(x.name)+'</span><b>'+x.score+'</b></li>').join('')||'<li class="none">還沒有人得分</li>')+'</ol>';
    p.innerHTML=(S.poll?(q.text?'<div class="live-stat"><b data-notes>'+W.notes.length+'</b><span>則留言</span></div>':'<div class="live-stat"><b>'+(q.multi?W.answers.size:tally(W).reduce((a,b)=>a+b,0))+'</b><span>'+(q.multi?'人作答':'票')+'</span></div>'):'<p class="live-no">目前前五名</p>')+top+
      (S.poll?(last?'<button class="live-btn" data-a="again">'+(S.qs.length>1?'從第 1 題重來':'重新投票')+'</button>':'<button class="live-btn" data-a="next">下一題</button>'):'<button class="live-btn" data-a="'+(last?'end':'next')+'">'+(last?'看總排名':'下一題')+'</button>')+'<p class="live-tip">答對 '+(q.ok!=null?[...W.answers.values()].filter(a=>a.a===q.ok).length+'／'+W.answers.size+' 人':'')+'</p>';
    if(S.poll)p.querySelector('.live-tip').textContent=q.text?'點一下留言可以從牆上拿掉。':'點選項可以手動加 1 票（右鍵減 1）。';
    bind(W);pub();
  }
  function end(W){W.phase='end';const r=rank(),medal=['1','2','3','4','5'];
    W.el.innerHTML='<div class="live-end"><p class="live-t">總排名</p><ol class="live-top big">'+(r.slice(0,5).map((x,i)=>'<li><em>'+medal[i]+'</em><span>'+esc(x.name)+'</span><b>'+x.score+'</b></li>').join('')||'<li class="none">沒有人作答</li>')+'</ol><div class="live-row"><span class="muted">共 '+L.players.size+' 人參加。手機上會看到自己的名次。</span><button class="pill" data-a="restart">再玩一次</button></div></div>';
    bind(W);pub();
  }
  function bind(W){
    W.el.querySelectorAll('[data-a]').forEach(b=>b.addEventListener('click',()=>{b.blur();const a=b.dataset.a;
      if(a==='open')open(W);else if(a==='start'||a==='again')ask(W,0);else if(a==='reveal')reveal(W);else if(a==='next')ask(W,W.qi+1);else if(a==='end')end(W);
      else if(a==='restart'){L.rd++;L.scores.clear();W.scored={};lobby(W);L.cur=W;pub()}}));
    W.el.querySelectorAll('.live-opt').forEach(b=>{const add=d=>{const S=SETS[W.set];if(!(S.poll||W.phase==='reveal'))return;const i=+b.dataset.o;W.manual[i]=Math.max(0,(W.manual[i]||0)+d);bars(W)};
      b.addEventListener('click',()=>{b.blur();add(1)});b.addEventListener('contextmenu',e=>{e.preventDefault();add(-1)})});
  }
  widgets.forEach(lobby);
})();
