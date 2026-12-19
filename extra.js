// 藥師版新增互動：投票、測驗、排序、配對、翻開卡、量尺、計時
(function(){
  const $$=(s,r=document)=>[...r.querySelectorAll(s)];
  const done=b=>{try{b.blur()}catch(e){}};
  // 投票
  $$('[data-poll]').forEach(p=>{
    const bs=$$('button',p);
    const draw=()=>{const max=Math.max(1,...bs.map(b=>+b.dataset.v||0));bs.forEach(b=>{const v=+b.dataset.v||0;b.querySelector('b').textContent=v;b.querySelector('i').style.setProperty('--h',(v/max*100)+'%')})};
    bs.forEach(b=>{b.addEventListener('click',()=>{b.dataset.v=(+b.dataset.v||0)+1;draw();done(b)});
      b.addEventListener('contextmenu',e=>{e.preventDefault();b.dataset.v=Math.max(0,(+b.dataset.v||0)-1);draw()})});
    const r=p.parentElement.querySelector('[data-pollreset]');if(r)r.addEventListener('click',()=>{bs.forEach(b=>b.dataset.v=0);draw();done(r)});
  });
  // 測驗
  $$('[data-quiz]').forEach(q=>$$('.opts button',q).forEach(b=>b.addEventListener('click',()=>{
    if(b.hasAttribute('data-ok')){b.classList.add('ok');q.querySelector('.exp').hidden=false}else b.classList.add('no');done(b)})));
  // 排序
  $$('[data-sort]').forEach(g=>{
    const pool=g.querySelector('.pool'),slots=g.querySelector('.slots'),n=pool.children.length;let next=1;
    $$('button',pool).forEach(b=>b.addEventListener('click',()=>{
      if(+b.dataset.n!==next){b.classList.remove('shake');void b.offsetWidth;b.classList.add('shake');done(b);return}
      const ph=slots.querySelector('.ph');if(ph)ph.remove();
      const li=document.createElement('li');li.innerHTML='<i>'+next+'</i><span>'+b.innerHTML+'</span>';slots.appendChild(li);b.remove();next++;
      if(next>n){pool.innerHTML='<p style="margin:auto;font-size:24px;font-weight:900;text-align:center">全部排對了！</p>'}
    }));
  });
  // 配對
  $$('[data-match]').forEach(g=>{let sel=null;
    $$('.l button',g).forEach(b=>b.addEventListener('click',()=>{if(b.classList.contains('ok'))return;$$('.l button',g).forEach(x=>x.classList.remove('sel'));b.classList.add('sel');sel=b;done(b)}));
    $$('.r button',g).forEach(b=>b.addEventListener('click',()=>{done(b);if(!sel||b.classList.contains('ok'))return;
      if(b.dataset.k===sel.dataset.k){b.classList.add('ok');sel.classList.remove('sel');sel.classList.add('ok');sel=null}
      else{b.classList.remove('shake');void b.offsetWidth;b.classList.add('shake')}}));
  });
  // 翻開卡
  $$('.flip').forEach(b=>b.addEventListener('click',()=>{b.classList.toggle('open');done(b)}));
  // 量尺
  $$('[data-scale]').forEach(s=>{const i=s.querySelector('input'),o=s.querySelector('output'),a=s.parentElement.querySelector('[data-ask]');
    const draw=()=>{const v=+i.value;o.textContent=v;
      a.textContent=v===0?'接著問：「如果要從 0 分變成 1 分，需要發生什麼事？」':'接著問：「為什麼是 '+v+' 分，而不是 '+Math.max(0,v-2)+' 分？」'};
    i.addEventListener('input',draw);draw()});
  // 計時
  $$('.timer').forEach(t=>{const total=+t.dataset.sec,out=t.querySelector('b'),btn=t.querySelector('button'),rs=t.querySelector('[data-r]');let left=total,id=null;
    const draw=()=>{out.textContent=Math.floor(left/60)+':'+String(left%60).padStart(2,'0');t.classList.toggle('end',left===0)};
    const stop=()=>{clearInterval(id);id=null;btn.textContent='開始'};
    btn.addEventListener('click',()=>{done(btn);if(id){stop();return}if(left===0)left=total;btn.textContent='暫停';
      id=setInterval(()=>{left--;draw();if(left<=0)stop()},1000)});
    rs.addEventListener('click',()=>{stop();left=total;draw();done(rs)});draw()});
})();

// ── 用滿畫面：每頁自動放大到不超出為止；文字方塊再各自放大 ──
(function(){
  const stage=document.querySelector('.stage'),bar=document.querySelector('header.bar');
  const slides=[...document.querySelectorAll('.slide')];
  // 導覽鈕移到頁首
  const prev=document.getElementById('prev'),next=document.getElementById('next'),ctas=document.querySelector('.ctas'),prog=document.getElementById('prog');
  if(bar&&prev&&next){const ref=prog?prog.nextSibling:null;bar.insertBefore(prev,prog||null);bar.insertBefore(next,ref);if(ctas)bar.appendChild(ctas)}
  const ZMAX=1.6,KMAX=1.4,GSEL='.box,.note,.vs>div,.steps';
  const MEDIA='img,iframe,svg,canvas,.frame';
  let busy=false;const done=new WeakMap();
  const meta=new WeakMap();
  function info(e){let m=meta.get(e);if(!m){const c=getComputedStyle(e);m={pt:parseFloat(c.paddingTop)+parseFloat(c.borderTopWidth),pb:parseFloat(c.paddingBottom)+parseFloat(c.borderBottomWidth),abs:c.position==='absolute'||c.position==='fixed',inl:c.display.startsWith('inline')||c.display==='contents',scr:c.overflowY==='auto'||c.overflowY==='scroll'};meta.set(e,m)}return m}
  function bad(e){ // 內容超出自己的框（含內距）
    const h=e.clientHeight;if(!h)return false;
    if(e.scrollHeight>h+2||e.scrollWidth>e.clientWidth+2)return true;
    const m=info(e);if(m.inl||m.scr||!e.children.length)return false;
    const r=e.getBoundingClientRect(),k=r.height/(e.offsetHeight||r.height),top=r.top+m.pt*k-1.5,bot=r.bottom-m.pb*k+1.5;
    for(const c of e.children){const n=info(c);if(n.abs||n.inl)continue;const q=c.getBoundingClientRect();if(!q.height)continue;if(q.top<top||q.bottom>bot)return true}
    return false}
  function over(s,ex){
    if(s.scrollHeight>s.clientHeight+1||s.scrollWidth>s.clientWidth+1)return true;
    for(const e of s.querySelectorAll('*')){if(ex.has(e)||e.closest('.live-wall'))continue;if(bad(e))return true}
    return false}
  function fit(s){
    if(document.body.classList.contains('scroll')||!s.offsetParent)return;
    busy=true;
    s.style.setProperty('--z',1);s.querySelectorAll('.fitk').forEach(e=>{e.classList.remove('fitk');e.style.removeProperty('--k')});
    s.querySelectorAll('.prompt').forEach(e=>{e.style.fontSize=''});
    const ex=new Set();
    for(const e of s.querySelectorAll('*')){if(bad(e))ex.add(e)}
    const base0=s.scrollHeight>s.clientHeight+1;
    if(!base0){
      const med=[...s.querySelectorAll(MEDIA)].map(e=>{const r=e.getBoundingClientRect();return[e,r.width,r.height]}).filter(m=>m[1]>40&&m[2]>40);
      const shrink=s.querySelector('.frame,iframe')?.92:.8;
      const ok=()=>!over(s,ex)&&med.every(([e,w,h])=>{const r=e.getBoundingClientRect();return r.width>=w*shrink&&r.height>=h*shrink});
      const search=(set,max)=>{let lo=1,hi=max;set(hi);if(ok())return hi;for(let i=0;i<7;i++){const m=(lo+hi)/2;set(m);ok()?lo=m:hi=m}set(lo);return lo};
      search(v=>s.style.setProperty('--z',v.toFixed(3)),ZMAX);
      // 提示詞方塊：字級放大到框的上限
      const ps=[...s.querySelectorAll('.prompt')].map(e=>[e,parseFloat(getComputedStyle(e).fontSize)]);
      if(ps.length)search(v=>ps.forEach(([e,f])=>{e.style.fontSize=(f*v).toFixed(2)+'px'}),1.7);
      // 第二輪：同一組方塊的字一起放大
      const groups=new Map();
      s.querySelectorAll(GSEL).forEach(b=>{if(b.closest('.live,[data-sort],[data-match],[data-poll]'))return;const p=b.parentElement;if(!groups.has(p))groups.set(p,[]);groups.get(p).push(b)});
      for(const [p,bs] of groups){
        if(bs.some(b=>b.parentElement.closest('.fitk')))continue;
        bs.forEach(b=>b.classList.add('fitk'));
        const k=search(v=>bs.forEach(b=>b.style.setProperty('--k',v.toFixed(3))),KMAX);
        if(k<1.03)bs.forEach(b=>{b.classList.remove('fitk');b.style.removeProperty('--k')});
      }
    }
    done.set(s,stage.offsetWidth+'x'+stage.offsetHeight);s._ex=ex;
    requestAnimationFrame(()=>{busy=false});
  }
  function need(s){return done.get(s)!==stage.offsetWidth+'x'+stage.offsetHeight}
  function cur(){return slides.find(s=>s.classList.contains('on'))}
  let t=0;
  const mo=new MutationObserver(ms=>{
    if(busy)return;
    const s=cur();if(!s||document.body.classList.contains('scroll'))return;
    if(need(s)){fit(s);return}
    clearTimeout(t);t=setTimeout(()=>{if(!busy&&over(s,s._ex||new Set()))fit(s)},80);
  });
  mo.observe(stage,{subtree:true,childList:true,attributes:true,attributeFilter:['class','hidden','src']});
  addEventListener('resize',()=>{clearTimeout(t);t=setTimeout(()=>{const s=cur();if(s&&need(s))fit(s)},120)});
  const boot=()=>{const s=cur();if(s)fit(s)};
  (document.fonts&&document.fonts.ready?document.fonts.ready:Promise.resolve()).then(boot);addEventListener('load',boot);boot();
  window.deckFit=fit;window.deckFitAll=()=>slides.forEach(fit);
})();

// ── 點擊放大：圖片、文字方塊 ──
(function(){
  const lb=document.getElementById('lb');
  const zb=document.createElement('div');zb.className='zbox';zb.innerHTML='<div class="zhint">點一下或按 Esc 關閉</div>';document.body.appendChild(zb);
  const ZSEL='.vs>div,.box,.note,.prompt,.tl,.qrcard,.tbl,.pq-q';
  const SKIP='a,button,input,label,select,textarea,iframe,.live,[data-sort],[data-match],[data-poll],[data-quiz],.flip,.check,.timer,.steps';
  document.querySelectorAll('.slide').forEach(s=>s.querySelectorAll(ZSEL).forEach(e=>{if(!e.closest(SKIP)&&!e.querySelector('[data-sort],[data-match],[data-poll],[data-quiz],.flip,.timer,.live,iframe,.steps'))e.classList.add('zoomable')}));
  const close=()=>{zb.classList.remove('on');const c=zb.querySelector('.zc');if(c)c.remove()};
  zb.addEventListener('click',close);
  addEventListener('keydown',e=>{if(e.key==='Escape'){close();lb.classList.remove('on')}},true);
  function copyStyle(src,dst){
    const cs=getComputedStyle(src);for(const p of cs){if(p==='zoom')continue;dst.style.setProperty(p,cs.getPropertyValue(p))}
    const a=src.children,b=dst.children;for(let i=0;i<a.length;i++)copyStyle(a[i],b[i])}
  function open(el){
    close();
    // 以原元素的樣式為準（複本移除了複製鈕，結構要一致）
    const tmp=el.cloneNode(true);
    copyStyle(el,tmp);tmp.querySelectorAll('.copy').forEach(x=>x.remove());
    tmp.classList.add('zc');tmp.classList.remove('zoomable','fitk');
    const w=el.offsetWidth;
    Object.assign(tmp.style,{position:'absolute',left:'50%',top:'50%',width:w+'px',height:'auto',minHeight:'0',maxHeight:'none',margin:'0',flex:'none',inset:'',cursor:'zoom-out',overflow:'visible',zoom:'1'});
    tmp.style.left='50%';tmp.style.top='50%';
    tmp.querySelectorAll('*').forEach(x=>{x.style.maxHeight='none';if(getComputedStyle(x).overflowY!=='visible')x.style.overflow='visible';if(x.style.height&&x.style.display!=='inline'&&!/^(IMG|SVG|I)$/i.test(x.tagName)&&!x.closest('svg'))x.style.height='auto';x.style.flexBasis='auto'});
    zb.appendChild(tmp);zb.classList.add('on');
    const W=tmp.offsetWidth,H=tmp.offsetHeight,S=Math.min(innerWidth*.94/W,innerHeight*.88/H,4);
    tmp.style.transform=`translate(-50%,-50%) scale(${S})`;
  }
  document.addEventListener('click',e=>{
    if(document.body.classList.contains('scroll'))return;
    const sl=e.target.closest('.slide');if(!sl)return;
    const im=e.target.closest('img');
    const qr=im&&/\/qr\//.test(im.getAttribute('src')||'');
    if(im&&(qr||!im.closest('a,button,.frame,.steps,[data-sort],[data-match]'))&&im.naturalWidth){e.preventDefault();lb.querySelector('img').src=im.currentSrc||im.src;lb.classList.add('on');return}
    if(e.target.closest(SKIP))return;
    if(getSelection&&String(getSelection()))return;
    const z=e.target.closest('.zoomable');if(z)open(z);
  });
})();

// ── 整份簡報的背景音樂（講師端）：頁首按鈕，播放／暫停、音量；搶答音樂播放時自動讓位 ──
(function(){
  const VID='gBQFE9m6scQ',bar=document.querySelector('header.bar');if(!bar)return;
  const ls={g(k,d){try{const v=localStorage.getItem(k);return v==null?d:+v}catch(e){return d}},s(k,v){try{localStorage.setItem(k,v)}catch(e){}}};
  const B={p:null,want:false,duck:false,vol:ls.g('bgm-vol',35)};
  const btn=document.createElement('button');btn.className='bgm-btn';btn.type='button';btn.title='背景音樂';btn.innerHTML='<i class="bgm-ic"></i><span>音樂</span>';
  const ctas=bar.querySelector('.ctas');bar.insertBefore(btn,ctas||null);
  const pan=document.createElement('div');pan.className='bgm-pan';
  pan.innerHTML='<div class="bgm-h"><b>背景音樂</b><button class="bgm-x" type="button" title="收起">×</button></div><div class="bgm-v"><div id="bgm-player"></div></div>'+
    '<div class="bgm-c"><button class="bgm-play" type="button">播放</button><input type="range" min="0" max="100" step="5" aria-label="音量"><b class="bgm-vv"></b></div><small>開始搶答時自動暫停，搶答結束接著播。</small>';
  document.body.appendChild(pan);
  const play=pan.querySelector('.bgm-play'),rng=pan.querySelector('input'),vv=pan.querySelector('.bgm-vv');
  rng.value=B.vol;vv.textContent=B.vol;
  const ui=()=>{const on=B.want&&!B.duck;btn.classList.toggle('on',B.want);play.textContent=B.want?'暫停':'播放';btn.querySelector('span').textContent=B.duck&&B.want?'音樂（搶答中）':on?'音樂播放中':'音樂'};
  function api(){return new Promise(ok=>{if(window.YT&&YT.Player)return ok();const pv=window.onYouTubeIframeAPIReady;window.onYouTubeIframeAPIReady=()=>{if(pv)pv();ok()};
    if(!document.querySelector('script[data-l="https://www.youtube.com/iframe_api"]')){const s=document.createElement('script');s.src='https://www.youtube.com/iframe_api';s.dataset.l=s.src;document.head.appendChild(s)}})}
  async function make(){if(B.p)return;await api();if(B.p)return;
    B.p=new YT.Player('bgm-player',{width:240,height:135,videoId:VID,playerVars:{start:Math.floor(ls.g('bgm-t',0)),playsinline:1,rel:0,controls:1},
      events:{onReady:e=>{e.target.setVolume(B.vol);if(B.want&&!B.duck)e.target.playVideo()},
        onStateChange:e=>{if(B.duck)return;if(e.data===1&&!B.want){B.want=true;ui()}else if(e.data===2&&B.want){B.want=false;ui()}}}});
    setInterval(()=>{try{if(B.p&&B.p.getCurrentTime&&B.p.getPlayerState()===1)ls.s('bgm-t',Math.floor(B.p.getCurrentTime()))}catch(e){}},5000)}
  const ok=()=>B.p&&B.p.playVideo;
  function toggle(){B.want=!B.want;ui();if(!B.p){make();return}if(!ok())return;if(B.want&&!B.duck)B.p.playVideo();else B.p.pauseVideo()}
  btn.addEventListener('click',e=>{btn.blur();pan.classList.toggle('show');if(!B.p)make()});
  pan.querySelector('.bgm-x').onclick=e=>{e.currentTarget.blur();pan.classList.remove('show')};
  play.onclick=e=>{play.blur();toggle()};
  rng.addEventListener('input',()=>{B.vol=+rng.value;vv.textContent=B.vol;ls.s('bgm-vol',B.vol);if(ok())B.p.setVolume(B.vol)});
  rng.addEventListener('change',()=>rng.blur());
  ['keydown','keyup'].forEach(t=>pan.addEventListener(t,e=>{if(e.target===rng)e.stopPropagation()}));
  window.deckBgm={duck(){if(B.duck)return;B.duck=true;if(ok()&&B.want)B.p.pauseVideo();ui()},unduck(){if(!B.duck)return;B.duck=false;if(ok()&&B.want)B.p.playVideo();ui()}};
  ui();
})();

// ── 影片字幕：讀 subs/影片ID.json，依播放秒數同步顯示在影片下方 ──
(function(){
  const frames=[...document.querySelectorAll('.vframe iframe')];if(!frames.length)return;
  function api(cb){if(window.YT&&YT.Player)return cb();const prev=window.onYouTubeIframeAPIReady;window.onYouTubeIframeAPIReady=function(){prev&&prev();cb()};
    if(!document.querySelector('script[data-l]')){const s=document.createElement('script');s.src='https://www.youtube.com/iframe_api';s.dataset.l='https://www.youtube.com/iframe_api';document.head.appendChild(s)}}
  frames.forEach(f=>{const m=f.src.match(/embed\/([\w-]{11})/);if(!m)return;const vid=m[1];
    fetch('subs/'+vid+'.json').then(r=>r.ok?r.json():null).then(cues=>{if(!cues||!cues.length)return;
      if(!/enablejsapi/.test(f.src)){let u=f.src;if(!['EtXGv-U-5D8','lgs8vzQUazc'].includes(vid))u=u.replace('cc_load_policy=1','cc_load_policy=0');f.src=u+'&enablejsapi=1&origin='+encodeURIComponent(location.origin)}
      const fig=f.closest('figure')||f.parentNode;const bar=document.createElement('div');bar.className='vsub';
      bar.innerHTML='<button type="button" class="vsub-t" aria-pressed="true">字幕 開</button><p class="vsub-x"></p>';fig.appendChild(bar);
      const x=bar.querySelector('.vsub-x'),t=bar.querySelector('.vsub-t');let on=true;
      t.onclick=()=>{on=!on;t.textContent=on?'字幕 開':'字幕 關';t.setAttribute('aria-pressed',on);bar.classList.toggle('off',!on)};
      api(()=>{let p;try{p=new YT.Player(f)}catch(e){return}let last='';
        setInterval(()=>{if(!p||!p.getCurrentTime)return;const st=p.getPlayerState&&p.getPlayerState();const now=p.getCurrentTime();
          const c=cues.find(q=>now>=q.s&&now<q.e+0.3);const txt=c?c.t:'';if(txt!==last){last=txt;x.textContent=txt;bar.classList.toggle('has',!!txt)}
          if(st===1)fig.classList.add('playing')},200)});
    }).catch(()=>{})});
})();

// ── 互動圖表：.ichart[data-chart]，切換資料組、點長條看數字、進場長高 ──
(function(){
  document.querySelectorAll('.ichart[data-chart]').forEach(box=>{
    const D=JSON.parse(box.dataset.chart),names=Object.keys(D.sets),plot=box.querySelector('.ic-plot'),btns=box.querySelector('.ic-btns'),say=box.querySelector('.ic-say');
    let cur=names[0];
    names.forEach(n=>{const b=document.createElement('button');b.type='button';b.textContent=n;b.onclick=e=>{e.stopPropagation();cur=n;draw()};btns.appendChild(b)});
    function draw(){
      const v=D.sets[cur],u=D.unit[cur]||'',mx=Math.max(...v)||1;
      btns.querySelectorAll('button').forEach(b=>b.classList.toggle('on',b.textContent===cur));
      plot.innerHTML=D.labels.map((l,i)=>`<div class="ic-col" data-i="${i}"><b>${v[i]?v[i]+u:'—'}</b><div class="ic-bar" style="--h:${(v[i]/mx*100).toFixed(1)}%"></div><span>${l}</span></div>`).join('');
      plot.querySelectorAll('.ic-bar').forEach(x=>{x.style.height='0';requestAnimationFrame(()=>requestAnimationFrame(()=>x.style.height=x.style.getPropertyValue('--h')))});
      plot.querySelectorAll('.ic-col').forEach(c=>c.onclick=e=>{e.stopPropagation();const i=+c.dataset.i;plot.querySelectorAll('.ic-col').forEach(o=>o.classList.toggle('hi',o===c));
        const prev=i?D.sets[names[0]][i-1]:null,now=D.sets[names[0]][i];say.textContent=D.labels[i]+'：'+now+'件'+(prev!=null?'，比前一年多 '+(now-prev)+' 件':'（起始年）')});
    }
    draw();
    new MutationObserver(()=>{const sl=box.closest('.slide');if(sl&&sl.classList.contains('on')&&!box.dataset.seen){box.dataset.seen=1;draw()}if(sl&&!sl.classList.contains('on'))delete box.dataset.seen}).observe(box.closest('.slide'),{attributes:true,attributeFilter:['class']});
  });
})();
// takeaway：點內容收起
document.addEventListener('click',e=>{const d=e.target.closest('.take>div');if(d){d.parentElement.open=false;e.stopPropagation()}},true);
// ── 對話對照：一鍵播放語音，逐句亮起 ──
(function(){
  fetch('audio/dlg.json').then(r=>r.json()).then(man=>{
    const M={};man.forEach(m=>M[m.k]=m.files);
    let k=0,cur=null;
    document.querySelectorAll('section.slide').forEach(sec=>{
      sec.querySelectorAll(':scope .bad, :scope .good').forEach(box=>{
        if(!box.closest('.vs'))return; k++; const files=M[k]; if(!files||!files.length)return;
        const b=document.createElement('button'); b.className='dlg-play'; b.type='button'; b.textContent='▶ 聽這段對話';
        box.querySelector('h3').appendChild(b);
        const bubs=box.querySelectorAll('.bub');
        b.addEventListener('click',e=>{
          e.stopPropagation();
          if(cur){cur.stop(); if(cur.btn===b){cur=null;return;}}
          let i=0,a=new Audio(),stopped=false;
          const clear=()=>bubs.forEach(x=>x.classList.remove('speaking'));
          const st={btn:b,stop(){stopped=true;a.pause();clear();b.textContent='▶ 聽這段對話';b.classList.remove('on')}};
          cur=st; b.textContent='■ 停止'; b.classList.add('on');
          const play=()=>{ if(stopped)return; if(i>=files.length){st.stop();cur=null;return;}
            const [j,f]=files[i++]; clear(); bubs[j]&&bubs[j].classList.add('speaking');
            a.src=f; a.play().catch(()=>{}); a.onended=()=>setTimeout(play,350); };
          play();
        });
      });
    });
    document.addEventListener('slidechange',()=>{if(cur){cur.stop();cur=null}});
    window.addEventListener('hashchange',()=>{if(cur){cur.stop();cur=null}});
  }).catch(()=>{});
})();
