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
