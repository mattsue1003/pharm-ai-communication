#!/usr/bin/env python3
# 12/19 臨床藥學會中區雙月會（大甲李綜合醫院藥劑科，Webex）
# 從 ../nutc-teacher-community/deck.html 取版型（CSS／JS）與可沿用的實作頁，加上藥師版新頁面 → deck.html
# 用法：python3 make_deck.py && zsh build.sh
import re, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, '../nutc-teacher-community/deck.html'), encoding='utf-8').read()
URL = 'https://mattsue1003.github.io/pharm-ai-communication/'
FB = 'https://www.facebook.com/profile.php?id=100063748491881'

head, rest = SRC.split('<!-- 1 封面 -->', 1)
secs = re.findall(r'<section class="slide.*?</section>', rest, re.S)
tail = rest[rest.index('<style>\n/* 審查修正'):]
BY = {re.search(r'data-title="([^"]*)"', s).group(1): s for s in secs}


def keep(title, reps=(), prompt=None, newtitle=None):
    s = BY[title]
    for a, b in reps:
        if a not in s:
            sys.exit(f'找不到要取代的文字：{title} ／ {a[:30]}')
        s = s.replace(a, b)
    if prompt:
        lab, txt = prompt
        s, n = re.subn(r'<div class="prompt"><div class="lab">.*?<button class="copy">複製</button></div>.*?</div>',
                       lambda m: f'<div class="prompt"><div class="lab">{lab}<button class="copy">複製</button></div>{txt}</div>', s, count=1, flags=re.S)
        if not n:
            sys.exit('找不到提示詞框：' + title)
    if newtitle:
        s = s.replace(f'data-title="{title}"', f'data-title="{newtitle}"')
    return s


def S(title, eyebrow, c, h2, body, lede=''):
    l = f'\n  <p class="lede">{lede}</p>' if lede else ''
    return f'''<section class="slide" data-title="{title}">
  <div class="eyebrow" style="--c:var(--{c})"><span class="sq"></span>{eyebrow}</div>
  <h2>{h2}</h2>{l}
{body}
</section>'''


def P(lab, txt):
    return f'<div class="prompt"><div class="lab">{lab}<button class="copy">複製</button></div>{txt}</div>'


def note(c, b, t):
    return f'<div class="note" style="--c:var(--{c})"><b>{b}</b><span>{t}</span></div>'


def qrcard(slug, title, btn, color='var(--ink)', url=None):
    url = url or f'https://mattsue1003.github.io/{slug}/'
    return (f'<a class="fbcard" href="{url}" target="_blank" rel="noopener" style="padding:14px"><img src="img/qr/{slug}.svg" alt="{title} QR code" style="max-width:150px">'
            f'<b style="font-size:18px">{title}</b><span class="fbbtn" style="background:{color}">{btn} ↗</span></a>')


def ex(slug, title, sub):
    return (f'<a class="ex" href="https://mattsue1003.github.io/{slug}/" target="_blank" rel="noopener"><div class="ph"><img src="img/ex/{slug}.jpg" alt="{title} 畫面" loading="lazy"></div>'
            f'<div class="row"><span><b>{title}</b><small>{sub}</small></span><img class="q" src="img/qr/{slug}.svg" alt="{title} QR code"></div></a>')


def quiz(q, opts, ok, exp):
    o = ''.join(f'<button{" data-ok" if i == ok else ""}>{t}</button>' for i, t in enumerate(opts))
    return f'<div class="box quiz" data-quiz><p class="q">{q}</p><div class="opts">{o}</div><p class="exp" hidden>{exp}</p></div>'


def flip(front, back, c='blue', tap='點一下看答案'):
    return f'<button class="flip" style="--c:var(--{c})"><span class="f">{front}</span><span class="b">{back}</span><span class="tap">{tap}</span></button>'


def confetti(seed=0):
    sets = [
        [(62, 7, 46, 'blue', 0), (76, 12, 20, 'lime', -2), (92, 8, 30, 'mag', -1), (58, 52, 16, 'mag', -2.5), (62, 84, 56, 'amber', -3), (91, 84, 34, 'sky', -1.5)],
        [(70, 10, 40, 'mag', 0), (88, 16, 22, 'amber', -2), (60, 78, 26, 'sky', -1), (82, 70, 60, 'blue', -3), (94, 50, 18, 'lime', -1.5)],
        [(66, 12, 34, 'amber', 0), (90, 10, 46, 'mag', -2), (74, 80, 22, 'lime', -1), (88, 74, 52, 'sky', -3), (58, 60, 16, 'blue', -1.5)],
    ][seed]
    return '<div class="confetti" aria-hidden="true">' + ''.join(
        f'<i style="left:{x}%;top:{y}%;width:{w}px;height:{w}px;background:var(--{c});animation-delay:{d}s"></i>' for x, y, w, c, d in sets) + '</div>'


def section(title, no, en, h1, lede, time, items, seed=1):
    chips = ''.join(f'<div><small>{a}</small><strong>{b}</strong></div>' for a, b in items)
    return f'''<section class="slide cover" data-title="{title}">
  {confetti(seed)}
  <div class="cover-main" style="max-width:820px;position:relative">
  <div class="eyebrow"><span class="sq"></span>{no}　{time}</div>
  <h1 style="font-size:72px"><span class="en">{en}</span>{h1}</h1>
  <p class="lede" style="font-size:22px">{lede}</p>
  <div class="meta" style="grid-template-columns:repeat(3,minmax(0,max-content))">{chips}</div>
  </div>
</section>'''


QRS = {}
LIVE = {}


def stepper(title, eyebrow, c, h2, steps, prompt=None):
    lis = ''.join(f'<li data-img="img/{im}" data-cap="{cap}"><span class="n">{i+1}</span><div><b>{t}</b><p>{p}</p></div></li>' for i, (im, cap, t, p) in enumerate(steps))
    return f'''<section class="slide" data-title="{title}">
  <div class="eyebrow" style="--c:var(--{c})"><span class="sq"></span>{eyebrow}</div>
  <h2>{h2}</h2>
  <div class="stepper" data-stepper>
    <ol class="steps">{lis}</ol>
    <div style="display:flex;flex-direction:column;gap:12px;min-width:0">
      <figure class="shot" style="flex:1"><div class="stepbar"></div><div class="frame"><img alt=""></div><figcaption><span class="cap"></span><span class="hint">↓ 下一步</span></figcaption></figure>
      {prompt or ''}
    </div>
  </div>
</section>'''


def video(title, eyebrow, c, h2, vid, mins, src, before_q, watch, after_q, start=0, lang='中文', take=()):
    w = ''.join(f'<li><i>{i+1}</i><span>{x}</span></li>' for i, x in enumerate(watch))
    return S(title, eyebrow, c, h2, f'''  <div class="cols vidcols" style="--n:2;grid-template-columns:minmax(0,7fr) minmax(0,4fr)">
    <figure class="vid"><div class="vframe" style="background:#0F1012 url(img/yt_{vid}.jpg) center/cover"><iframe src="https://www.youtube.com/embed/{vid}?rel=0&start={start}&cc_load_policy=1&hl=zh-TW&cc_lang_pref=zh-TW" title="{h2}" loading="lazy" allow="accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture; fullscreen" allowfullscreen></iframe></div><figcaption><span>{src}</span><a class="pill" href="https://www.youtube.com/watch?v={vid}" target="_blank" rel="noopener">在 YouTube 開啟 ↗</a></figcaption></figure>
    <div style="display:flex;flex-direction:column;gap:10px;min-width:0">
      <div class="box vmeta" style="--c:var(--{c})"><b>{mins}</b><span>{lang}</span></div>
      <div class="box" style="gap:8px"><h3 style="font-size:20px">邊看邊找</h3><ul class="keys" style="--c:var(--{c})">{w}</ul></div>
      ''' + note('green', '看完打在聊天室', after_q) + f'''
      <details class="take" style="--c:var(--{c})"><summary>看完再打開：我們學到了什麼</summary><div><b>我們學到了什麼</b><ol>{''.join(f'<li>{x}</li>' for x in take)}</ol></div></details>
    </div>
  </div>''')

def tl(key, name, sub, url, c='ink', btn='開啟', big=False):
    QRS[key] = url
    return (f'<a class="tl{" big" if big else ""}" style="--c:var(--{c})" href="{url}" target="_blank" rel="noopener"><img src="img/qr/{key}.svg" alt="{name} QR code">'
            f'<span><b>{name}</b><small>{sub}</small><em>{btn} ↗</em></span></a>')


def lk(text, url):
    return f'<a class="pill" href="{url}" target="_blank" rel="noopener">{text} ↗</a>'


def live(key, title, intro, qs, poll=False, music=None):
    LIVE[key] = {'title': title, 'intro': intro, 'poll': poll, 'qs': qs, 'music': music or []}
    return f'  <div class="live" data-live="{key}"></div>'


slides = []
A = slides.append

# ═══════════════ 開場 ═══════════════
A(f'''<section class="slide cover" data-title="封面">
  {confetti(0)}
  <div class="cover-grid">
  <div class="cover-main">
  <div class="eyebrow"><span class="sq"></span>臨床藥學會中區雙月會｜大甲李綜合醫院藥劑科</div>
  <h1><span class="en">TEACH <b>×</b> AI <b>×</b> TALK</span>AI 教學 × 溝通力</h1>
  <p class="lede" style="font-size:24px;color:var(--ink);font-weight:900">第一堂　AI 在教學應用及互動簡報設計<br>第二堂　溝通技巧提升</p>
  <p class="lede">用 Gemini、ChatGPT、Claude、NotebookLM 備課、出題、做互動簡報；再用聽、白話、確認、同理、引導五把鑰匙，把話說進病人、家屬與團隊心裡。</p>
  <div class="meta">
    <div><small>日期</small><strong>12/19（六）</strong></div>
    <div><small>時間</small><strong>09:00–11:50　Webex</strong></div>
    <div><small>對象</small><strong>藥師</strong></div>
    <div><small>講師</small><strong>鍾孟修 職能治療師</strong></div>
  </div>
  </div>
  <div class="coverqrs">
  <div class="coverqr"><img src="img/qr-deck.svg" alt="掃描開啟本網頁型簡報"><span><b>帶走簡報</b>mattsue1003.github.io/pharm-ai-communication</span></div>
  <a class="pill pdfbtn" href="pharm-ai-communication-handout.pdf" target="_blank" rel="noopener">下載 PDF 講義 ↓</a>
  </div>
  </div>
</section>''')

A(BY['講師介紹'])

A(S('今天的地圖', '今天的地圖　09:00–11:50', 'amber', '兩堂課：先讓 AI 幫你備課，再把話說到對方心裡',
    '''  <nav class="agenda" aria-label="課程地圖">
<div class="brk">第一堂　AI 在教學應用及互動簡報設計　09:00–10:20</div>
<a href="#@暖身挑戰：掃 QR 搶答"><span class="no" style="--c:var(--mag)">1</span><span><strong>開場：Webex 也能互動</strong><small>掃 QR 搶答八題、調查四題</small></span><em>10′</em></a>
<a href="#@AI 在教學的五個用途"><span class="no" style="--c:var(--blue)">2</span><span><strong>AI 在教學的五個用途＋安全線</strong><small>備課、出題、教材、演練、簡報；個資與藥物資訊</small></span><em>6′</em></a>
<a href="#@今天的工具：連結與下載"><span class="no" style="--c:var(--blue)">3</span><span><strong>工具總覽與語音輸入</strong><small>四組工具、語音四入口、Claude Quick Write</small></span><em>8′</em></a>
<a href="#@實作② Chrome 問問 Gemini"><span class="no" style="--c:var(--green)">4</span><span><strong>請 AI 讀資料、出題</strong><small>Chrome 問 Gemini、Gemini Notebook、案例題與審題</small></span><em>6′</em></a>
<a href="#@互動設計：問、玩、做"><span class="no" style="--c:var(--amber)">5</span><span><strong>互動設計與網頁範例</strong><small>問玩做、四大機制、八題示範、Canvas 搶答網頁</small></span><em>15′</em></a>
<a href="#@簡報設計：四個面向"><span class="no" style="--c:var(--mag)">6</span><span><strong>簡報設計四個面向</strong><small>做圖、模板、圖片與網頁、素材庫、Notebook＋Canva</small></span><em>16′</em></a>
<a href="#@工具怎麼選：對話、任務、桌機代理人"><span class="no" style="--c:var(--ink)">7</span><span><strong>桌機代理人能做什麼</strong><small>任務模式、Antigravity、改 Canva、優化 PPT、操控電腦、圖表</small></span><em>10′</em></a>
<a href="#@請代理人幫你上傳 GitHub"><span class="no" style="--c:var(--green)">8</span><span><strong>上傳，再做一個自己的搶答</strong><small>GitHub Pages、自己做搶答與問卷、收作答資料</small></span><em>6′</em></a>
<a href="#@Webex 線上互動六招"><span class="no" style="--c:var(--sky)">9</span><span><strong>互動六招＋提示詞庫＋測驗</strong><small>帶回去直接用</small></span><em>3′</em></a>
<div class="brk">休息 10 分鐘　10:20–10:30</div>
<div class="brk">第二堂　溝通技巧提升　10:30–11:50</div>
<a href="#@暖身投票：誰最難溝通"><span class="no" style="--c:var(--mag)">10</span><span><strong>為什麼說了，對方沒聽進去</strong><small>投票、病人記得多少、一個迷思</small></span><em>8′</em></a>
<a href="#@五把鑰匙"><span class="no" style="--c:var(--blue)">11</span><span><strong>鑰匙①–③：聽、白話、確認</strong><small>回示教演練＋兩支短片</small></span><em>18′</em></a>
<a href="#@鑰匙④ 同理：NURSE"><span class="no" style="--c:var(--blue)">12</span><span><strong>鑰匙④–⑤：同理、引導</strong><small>NURSE、動機式晤談＋兩支短片</small></span><em>18′</em></a>
<a href="#@高齡與聽力不好的病人"><span class="no" style="--c:var(--green)">13</span><span><strong>高齡、聽力不好、失智</strong><small>職能治療師的現場做法</small></span><em>6′</em></a>
<a href="#@跨團隊：SBAR 疑義照會"><span class="no" style="--c:var(--ink)">14</span><span><strong>跨團隊、帶教、職場與客戶</strong><small>SBAR、CUS、一分鐘教學法、對上對下、客訴</small></span><em>10′</em></a>
<a href="#@看影片⑤：領不到藥的長輩"><span class="no" style="--c:var(--mag)">15</span><span><strong>真實事件與設界線</strong><small>兩則新聞、避免被情緒操控</small></span><em>8′</em></a>
<a href="#@用 AI 練溝通：扮演病人"><span class="no" style="--c:var(--sky)">16</span><span><strong>用 AI 練溝通</strong><small>ChatGPT 與 Gemini 語音、四個劇本、改寫衛教</small></span><em>6′</em></a>
<a href="#@情境演練：你會怎麼說"><span class="no dk" style="--c:var(--lime)">17</span><span><strong>情境演練、測驗、帶走清單</strong><small>明天上班就能用</small></span><em>6′</em></a>
</nav>'''))

# ═══════════════ 第一堂 ═══════════════
A(section('第一堂：AI 在教學應用及互動簡報設計', '第一堂', 'LESSON <b>1</b>', 'AI 在教學應用<br>及互動簡報設計',
          '帶實習生、新進藥師、院內在職教育、病人衛教，都是教學。這一堂把備課時間省下來，把互動放進去。',
          '09:00–10:20', [('你會帶走', '5 個 AI 用途'), ('一起玩', '3 個互動示範'), ('簡報設計', '4 個面向')], 1))

A(S('暖身挑戰：掃 QR 搶答', '暖身挑戰　手機掃 QR 作答，答對又快分數越高', 'mag', '暖身挑戰八題：你對 AI 有多熟？',
    live('warm', '暖身挑戰　8 題搶答', '每題 20 秒，四選一。答對得分，越快分數越高，最後看排行榜。', [
        {'t': 'ChatGPT 是哪一年公開上線的？', 'o': ['2020 年', '2021 年', '2022 年', '2023 年'], 'ok': 2, 'limit': 20, 'exp': '2022 年 11 月底上線。到今天才四年，已經變成每天在用的工具。'},
        {'t': 'Claude 是哪一家公司做的 AI？', 'o': ['OpenAI', 'Google', 'Meta', 'Anthropic'], 'ok': 3, 'limit': 20, 'exp': 'Anthropic。ChatGPT 是 OpenAI，Gemini 與 NotebookLM 是 Google。'},
        {'t': 'AI 的回答附了三篇參考文獻，有作者、期刊、年份和 DOI。哪一個做法才算查證過？', 'o': ['期刊名是真的，就可以引用', '再問一次「你確定嗎」，它說確定', '到 PubMed 或 doi.org 找到原文，確認內容真的支持那句話', 'DOI 格式正確，就代表文章存在'], 'ok': 2, 'limit': 25, 'exp': '新的模型很少整篇編造，但常見「文章是真的，內容對不上」：引對論文卻講錯結論、數字張冠李戴。要找到原文、看到那一段才算查證。'},
        {'t': '把個案資料貼給 AI 之前先拿掉姓名。下面哪一組留著，還是最容易被認出是誰？', 'o': ['年齡層和性別', '病歷號和就診日期', '藥品學名和劑量', '檢驗項目和單位'], 'ok': 1, 'limit': 25, 'exp': '病歷號、日期、身分證字號、電話、地址都是識別資料。拿掉姓名不等於去識別化，後面的去識別化工作台可以練。'},
        {'t': 'NotebookLM 做出來的簡報很漂亮，但想改一個錯字卻改不了，最主要的原因是？', 'o': ['檔案被設了密碼', '每一頁其實是一整張圖片', '電腦少了那個字型', '免費版不能編輯'], 'ok': 1, 'limit': 20, 'exp': '字和圖畫在同一張圖上。今天會教用 Canva 把字和圖分開，再改字。'},
        {'t': '想讓學員掃 QR 就用手機打開、直接點選作答，不用下載檔案或安裝軟體，之後還能請 AI 改。請 AI 輸出成哪一種最適合？', 'o': ['PPT 檔', 'PDF', '單一個 HTML 檔（網頁簡報）', '一張張 PNG 圖片'], 'ok': 2, 'limit': 25, 'exp': 'PPT 也能做互動，但學員要下載、要有 PowerPoint 才能點。網頁簡報掃 QR 就開，手機直接作答，要改就請 AI 改同一個檔。你現在看的這份就是。要套醫院公版、在院內電腦播放，PPT 還是好用。'},
        {'t': '想請 AI 打開你電腦裡的「簡報」資料夾，直接改裡面的檔案，改完再上傳到 GitHub。要用哪一種？', 'o': ['手機 App 的語音對話', '網頁版的一般對話', '桌機版代理人（Antigravity、Claude 桌面版等）', '網頁版的任務模式（Gemini 任務、ChatGPT 工作）'], 'ok': 2, 'limit': 25, 'exp': '網頁版任務模式會自己開瀏覽器、查資料、做出檔案，但它在雲端做事，碰不到你電腦裡的資料夾，做好的檔要自己下載。桌機版代理人裝在你的電腦上，能讀寫你指定的資料夾、執行指令，所以能直接改檔再上傳。'},
        {'t': '請 AI 畫簡報配圖，圖上的中文字常常寫錯或變成怪字。最省事的做法是？', 'o': ['同一句提示詞重畫到對為止', '改用英文寫提示詞', '請它圖上不要放字，字回到簡報軟體自己打', '把字寫大一點'], 'ok': 2, 'limit': 25, 'exp': '圖交給 AI，字自己打：字不會錯，之後也改得動。提示詞加一句「圖上不要放任何文字」。'},
    ], music=[{'id': 'XAYhNHhxN0A', 'name': 'Mission Impossible Theme'}, {'id': 'QL4KI_Ii6KM', 'name': '超級比一比'}])))

A(S('暖身投票：你怎麼用 AI', '暖身調查　同一個 QR，手機直接選、直接寫', 'mag', '調查四題：你的 AI 使用習慣',
    live('use', '即時調查　4 題', '常用的 AI、有沒有付費、最常拿來做什麼，最後一題用手機打一句話，會出現在留言牆。已經加入的人不用重掃。', [
        {'t': '你平常會用哪些 AI？', 'o': ['ChatGPT', 'Gemini', 'Claude', 'NotebookLM', 'Copilot', '其他，或還沒開始用'], 'ok': None, 'multi': True},
        {'t': '哪些 AI 你有付費訂閱？', 'o': ['ChatGPT', 'Gemini（Google AI）', 'Claude', '其他 AI 工具', '醫院或公司幫忙付', '都沒有付費'], 'ok': None, 'multi': True},
        {'t': '你現在最常請 AI 幫忙做什麼？', 'o': ['查資料、問問題', '寫文字、改文章', '做簡報、做圖', '出題目、做教材', '還沒開始用'], 'ok': None},
        {'t': '今天最想學會或帶走什麼？寫一句話。', 'ok': None, 'text': True},
    ], poll=True, music=[{'id': 'jbLW2FtCliA', 'name': 'Can’t Help Falling In Love'}, {'id': 'QxQXJ3CU7rw', 'name': 'The End Of The World'}, {'id': 'Zv8czIoAw5w', 'name': 'Unchained Melody'}, {'id': 'WYs_87FXIS8', 'name': '月夜愁'}])))

A(S('AI 在教學的五個用途', '總覽　藥師的教學現場', 'blue', 'AI 在教學的五個用途：從備課到上台',
    '''  <div class="types7">
    <a class="t7" href="#@實作② Chrome 問問 Gemini" style="--c:var(--blue)"><i>1</i><b>備課讀資料</b><small>指引、仿單、論文、影片，請 AI 先整理重點，附頁碼讓你核對。</small><span class="tag">Chrome 問問 Gemini・NotebookLM</span></a>
    <a class="t7" href="#@出題：案例題與演練劇本" style="--c:var(--green)"><i>2</i><b>出題與案例</b><small>選擇題、案例題、OSCE 劇本、標準化病人台詞。</small><span class="tag">ChatGPT・Gemini</span></a>
    <a class="t7" href="#@用 AI 改寫衛教：白話、長者版" style="--c:var(--amber)"><i>3</i><b>教材白話化</b><small>把專業內容改成病人聽得懂的版本、長者大字版。</small><span class="tag">ChatGPT・Gemini</span></a>
    <a class="t7" href="#@用 AI 練溝通：扮演病人" style="--c:var(--mag)"><i>4</i><b>模擬演練</b><small>AI 扮演生氣的病人、不想吃藥的阿伯，讓學員先練一次。</small><span class="tag">ChatGPT 語音對話</span></a>
    <a class="t7" href="#@實作③ Gemini Canvas 做搶答網頁" style="--c:var(--sky)"><i>5</i><b>簡報與互動</b><small>搶答網頁、互動簡報、PPT，兩分鐘到十五分鐘做出來。</small><span class="tag">Gemini Canvas・任務模式</span></a>
  </div>
  ''' + note('amber', '順序有意義', '前兩項省備課時間，中間兩項提升教學品質，最後一項讓學員願意聽。今天每一項都有可以直接複製的提示詞。')))

A(S('安全線：三件事先講清楚', '安全線　先講在前面', 'mag', '用 AI 之前，藥師先守住三條線',
    '''  <div class="cols" style="--n:3">
    <div class="box rule" style="--c:var(--mag)"><i>1</i><h3>病人資料不進 AI</h3><p>姓名、病歷號、身分證字號、生日、電話、藥袋照片，都不貼、不上傳。要討論個案，先改成「70 多歲男性、腎功能不佳」這種描述。</p><p class="say">可以貼：去識別後的情境<br>不能貼：畫面截圖、藥歷原檔</p></div>
    <div class="box rule" style="--c:var(--blue)"><i>2</i><h3>藥物資訊一定核對</h3><p>AI 會把劑量、交互作用、禁忌說得很肯定，但可能是錯的，也可能是國外的規格。回到仿單、院內處方集、你平常信任的藥物資料庫。</p><p class="say">請 AI 附出處與頁碼<br>沒有出處的，當作還沒查</p></div>
    <div class="box rule" style="--c:var(--amber)"><i>3</i><h3>專業判斷是你的</h3><p>AI 幫你整理、起草、出點子。給病人的建議、給醫師的回覆、放進考卷的答案，簽名負責的是藥師。</p><p class="say">AI 是實習生<br>你是指導藥師</p></div>
  </div>
  <div class="cols" style="--n:2;grid-template-columns:minmax(0,3fr) minmax(0,2fr);flex:none;max-height:none">
    ''' + note('lime', '院內規定優先', '各醫院對生成式 AI 的使用規定不同，有的限定可用的工具或帳號。先查院內資訊安全規定，照規定走。') + '''
    ''' + tl('ltc-deid-workbench', '去識別化工作台', '在自己電腦上把姓名、證號、電話遮掉，資料不會傳出去。下一頁有練習步驟。', 'https://mattsue1003.github.io/ltc-deid-workbench/', 'sky') + '''
  </div>'''))

A(S('練習：去識別化工作台', '自己練習　約 3 分鐘（今天不逐步講，照著做就可以）', 'sky', '練習：把一份資料去識別化，再交給 AI',
    '''  <div class="cols" style="--n:2;grid-template-columns:minmax(0,6fr) minmax(0,5fr)">
    <div style="display:flex;flex-direction:column;gap:12px;min-width:0">
      <div class="box rule row" style="--c:var(--sky)"><i>1</i><div><h3>下載一個練習檔，拖進工作台</h3><p>右邊四種檔案任選一個，或複製下面那段文字貼上。都是虛構資料。</p></div></div>
      <div class="box rule row" style="--c:var(--blue)"><i>2</i><div><h3>看顏色標記</h3><p>姓名、證號、電話、地址、日期都會標色，並顯示會換成什麼。</p></div></div>
      <div class="box rule row" style="--c:var(--amber)"><i>3</i><div><h3>回答黃色問答卡片</h3><p>不確定的字它會問你；漏掉的字，用滑鼠選取就能加入。</p></div></div>
      <div class="box rule row" style="--c:var(--green)"><i>4</i><div><h3>看過一遍，下載或複製</h3><p>下載後才貼給 Gemini 或 ChatGPT。資料全程在你的瀏覽器處理，不會上傳。</p></div></div>
      ''' + P('練習文字・直接貼進工作台', '個案王美玉，女，86 歲，身分證 B223456781，病歷號 0031207，電話 0933-222-118，住臺中市清水區中山路 12 號 3 樓。2026/12/10 新開 fluconazole，與 warfarin 有交互作用，已照會黃建宏醫師。家屬：兒子王志強 0988-456-123。') + '''
    </div>
    <div style="display:flex;flex-direction:column;gap:12px;min-width:0">
      ''' + tl('ltc-deid-workbench', '長照資料去識別化', 'mattsue1003.github.io/ltc-deid-workbench<br>Word、Excel、PDF、掃描檔、照片、貼上文字都可以。', 'https://mattsue1003.github.io/ltc-deid-workbench/', 'sky', '開啟工具', big=True) + '''
      <div class="box" style="--c:var(--sky)"><h3>練習檔（虛構資料，點了就下載）</h3><div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:8px">''' + lk('照片：用藥諮詢紀錄單.jpg', 'deid-practice/用藥諮詢紀錄單.jpg') + lk('Excel：整合門診名單.xlsx', 'deid-practice/用藥整合門診名單.xlsx') + lk('PDF：疑義處方照會單.pdf', 'deid-practice/疑義處方照會單.pdf') + lk('Word：藥事照護紀錄.docx', 'deid-practice/藥事照護紀錄.docx') + '''</div></div>
      ''' + note('mag', '自動偵測一定會漏', '這個工具原本是為長照個案資料設計的。藥歷、處方箋、檢驗報告的格式不同，下載前請自己再看一遍；院內有規定的，以院內規定為準。') + '''
    </div>
  </div>'''))

A(S('今天的工具：連結與下載', '今天會用到的工具　點按鈕直接開，手機掃 QR', 'ink', '四組工具各做什麼：網頁版與桌面版都在這裡',
    '''  <div class="ai3 ai4">
    <div class="box ai" style="--c:var(--blue)"><div class="ai-h"><h3>Gemini<br>＋ Antigravity</h3><img src="img/qr/t-gemini.svg" alt="Gemini QR code"></div>
      <p class="ai-best">互動網頁、PPT、網頁型簡報</p>
      <ul class="bio"><li>Canvas 做搶答網頁、互動衛教</li><li>「任務」模式做有插圖的 PPT</li><li>Antigravity：桌機代理人，做網頁簡報、幫你上傳 GitHub</li></ul>
      <div class="lks">''' + lk('Gemini 網頁版', 'https://gemini.google.com/') + lk('Gemini 桌面版', 'https://gemini.google/mac') + lk('Antigravity 下載', 'https://antigravity.google/download') + '''</div></div>
    <div class="box ai" style="--c:#10A37F"><div class="ai-h"><h3>ChatGPT</h3><img src="img/qr/t-chatgpt.svg" alt="ChatGPT QR code"></div>
      <p class="ai-best">出題、改寫、語音演練、做圖</p>
      <ul class="bio"><li>出案例題、寫演練劇本、改成白話</li><li>語音對話：扮演病人讓你練溝通</li><li>「工作」模式做 Word 與 PPT</li></ul>
      <div class="lks">''' + lk('ChatGPT 網頁版', 'https://chatgpt.com/') + lk('桌面版下載', 'https://chatgpt.com/download/') + '''</div></div>
    <div class="box ai" style="--c:var(--ink)"><div class="ai-h"><h3>NotebookLM</h3><img src="img/qr/t-notebooklm.svg" alt="NotebookLM QR code"></div>
      <p class="ai-best">只根據你給的資料回答</p>
      <ul class="bio"><li>上傳指引、仿單、院內教材 PDF</li><li>每一句都標出處，點了跳回原文</li><li>同一批資料變成語音摘要、測驗、簡報</li></ul>
      <div class="lks">''' + lk('NotebookLM 網頁版', 'https://notebooklm.google.com/') + '''</div></div>
    <div class="box ai" style="--c:#C2410C"><div class="ai-h"><h3>Claude</h3><img src="img/qr/t-claude.svg" alt="Claude QR code"></div>
      <p class="ai-best">網頁型簡報、長文件、桌機代理人</p>
      <ul class="bio"><li>對話裡直接做出可以點的網頁</li><li>桌面版能讀電腦裡的資料夾、做檔案</li><li>今天這份簡報就是用 Claude 桌面版做的</li></ul>
      <div class="lks">''' + lk('Claude 網頁版', 'https://claude.ai/') + lk('桌面版下載', 'https://claude.com/download') + '''</div></div>
  </div>
  ''' + note('amber', '怎麼挑', '免費帳號都能上手。有標準答案的藥學內容用 NotebookLM；做簡報用 Gemini 任務或 ChatGPT 工作；要做網頁型簡報、放上網，裝桌面版（Antigravity 或 Claude）。四家都會出錯，內容一定核對。')))

QRS['t-gemini'] = 'https://gemini.google.com/'
QRS['t-chatgpt'] = 'https://chatgpt.com/'
QRS['t-notebooklm'] = 'https://notebooklm.google.com/'
QRS['t-claude'] = 'https://claude.ai/'
A(S('語音輸入：四個入口', '實作①　語音輸入　點卡片直接開', 'blue', '語音輸入四個入口：先挑一個，今天就用說的',
    '''  <div class="tls" style="--n:2;flex:1;min-height:0">
    ''' + tl('t-typeless', 'Typeless', '電腦與手機都能裝。按住快捷鍵說話，放開就變成整理好的文字，任何輸入框都能用。下一頁示範。', 'https://www.typeless.com/', 'mag', 'typeless.com', big=True) + '''
    ''' + tl('t-gemini-mac', 'Gemini 桌面版（Mac）', '下載後，在任何 App 裡直接說話，Gemini 會即時整理成通順的文字。語音輸入目前只有 Mac 版有（Apple 晶片、macOS 15 以上），要先下載桌面版。', 'https://gemini.google/mac', 'blue', '下載 Gemini 桌面版', big=True) + '''
    ''' + tl('t-chatgpt', 'ChatGPT 的麥克風', '不用安裝。打開網頁或 App，按輸入框旁的麥克風，說完就變成文字。', 'https://chatgpt.com/', 'green', 'chatgpt.com', big=True) + '''
    ''' + tl('t-gemini', 'Gemini 的麥克風', '不用安裝。打開網頁或 App，按輸入框旁的麥克風，邊說邊出字。', 'https://gemini.google.com/', 'sky', 'gemini.google.com', big=True) + '''
  </div>
  ''' + note('amber', '語音輸入的關鍵', '一次講完整：<b>對象、目的、要什麼格式</b>。講錯不用重來，直接說「剛剛那句改成…」。病人姓名、病歷號不要講進去。')))

A(keep('實作① 語音輸入',
       [('想到教案點子，用講的就打完', '備課、寫衛教稿，用講的就打完'),
        ('<b>教案情境：把點子講出來</b><p>帶完活動、在車上想到新玩法，直接口述：對象、道具、怎麼玩、怎麼變難。回座把文字貼給 Gemini，加上下方提示詞。</p>',
         '<b>教學情境：把想法講出來</b><p>查房後、衛教完，趁還記得直接口述：對象、想教的三個重點、學員常錯的地方。回座把文字貼給 AI，加上下方提示詞。病人姓名不要講進去。</p>'),
        ('img/cv_10_typeless_steps.jpg" data-cap="第一次使用：登入、允許麥克風與輔助使用、測試"', 'img/ty_perm.jpg" data-cap="系統設定 → 隱私權與安全性：麥克風、輔助使用都要打開 Typeless"'),
        ('img/cv_09_typeless.jpg" data-cap="和一般語音輸入的差別：自動去掉贅字、只留最後的意思"', 'img/ty_shortcut.jpg" data-cap="Typeless 設定：口述預設按 Fn，翻譯、隨便問也各有快捷鍵"'),
        ('img/cv_09_typeless.jpg" data-cap="口述完，貼上下方提示詞，整理成一份教案"', 'img/ty_result.jpg" data-cap="講完就是完整的文字；貼上下方提示詞，整理成一份教學大綱"')],
       prompt=('提示詞・口述變教學大綱', '''以下是我用語音口述的教學想法，請整理成一份 20 分鐘的教學大綱：
1. 對象與教學目標（最多 3 個）
2. 內容順序，每段寫幾分鐘
3. 每段放一個互動（提問、投票或小演練）
4. 學員常見的錯誤與提醒
不確定的藥名、劑量、數字用【？】標出，不要加入我沒說的內容。
口述內容：（貼上）''')))
A(BY['實作① 不用安裝：ChatGPT、Gemini 的麥克風'].replace('<li data-img="img/v01_gpt_mic.jpg" data-cap="第一次使用時，瀏覽器會問能不能用麥克風：按「允許」">', '<li data-img="img/v10_mic_allow.jpg" data-cap="Mac 系統設定 → 隱私權與安全性 → 麥克風：Chrome、ChatGPT、Gemini 都要打開">').replace('瀏覽器跳出詢問就按「允許」。電腦沒有麥克風，就用手機 App 練習。', '瀏覽器跳出詢問就按「允許」。按了沒反應，到電腦的「隱私權與安全性 → 麥克風」打開。電腦沒有麥克風，就用手機 App 練習。'))
A(S('新工具：Claude Quick Write', '實作①　12/17 剛推出的新選擇', 'blue', 'Claude Quick Write 能取代 Typeless 嗎？',
    """  <div class="cols" style="--n:2">
    <div class="box rule tall" style="--c:#C2410C"><i>新</i><h3>Claude Quick Write（測試版）</h3><p>官方 12/17 公告。任何 App 的輸入框，<b>按住快捷鍵說話</b>就打進去；另一個快捷鍵能<b>寫草稿、改選取的字</b>。</p><p class="say">免費版可用｜設定 → 桌面應用程式 → Quick write 打開｜終端機、密碼欄不能用</p></div>
    <div class="box rule tall" style="--c:var(--ink)"><i>T</i><h3>Typeless（專門語音輸入）</h3><p>按 Fn 說話，自動去贅字、加標點。有<b>自訂字典</b>（藥名不會一直錯）、歷史紀錄、手機鍵盤。</p><p class="say">要付費才能無限用｜功能穩定</p></div>
  </div>
  """ + note('amber', '怎麼選', '有 Claude 帳號、想免費試 → <b>Quick Write</b>；每天大量口述、常講藥名 → <b>Typeless</b>。病人姓名兩個都不要講進去。')))
A(keep('實作② Chrome 問問 Gemini',
       [('課綱、研究報告 PDF、活動網頁、YouTube 影片都可以', '治療指引、仿單 PDF、期刊論文、YouTube 影片都可以'),
        ('請它把資料變成活動點子', '請它整理成教學重點與考題'),
        ('就是簡報影片教案的素材', '就是影片教學的素材')],
       prompt=('提示詞・資料變教學重點與考題', '''請只根據這份資料回答：
1. 用 5 點整理給新進藥師的教學重點，每點標出頁碼或時間碼
2. 出 3 題單選題（四個選項），附答案、解析與出處頁碼
3. 列出這份資料裡最容易被誤解的 2 個地方
資料沒有提到的，請寫「資料未提及」。''')))

A(S('NotebookLM：只根據你的資料', '實作②　有標準答案的內容，用 NotebookLM', 'ink', 'NotebookLM：把指引丟進去，回答每一句都有出處',
    '''  <div class="cols" style="--n:2;grid-template-columns:minmax(0,6fr) minmax(0,5fr)">
    <figure class="shot" style="margin:0;height:100%"><div class="frame" style="background:var(--soft)"><img src="img/nlm01_studio.jpg" alt="NotebookLM 畫面：左邊來源、中間對話、右邊 Studio"></div><figcaption><span>左邊放來源、中間問問題、右邊 Studio 把資料變成各種教材</span></figcaption></figure>
    <div style="display:flex;flex-direction:column;gap:12px;min-width:0">
      <ul class="keys big" style="--c:var(--ink)">
        <li><i>1</i><span><b>新增來源</b>：指引 PDF、仿單、院內教材、網頁、YouTube。只放可以公開或院內允許的資料。</span></li>
        <li><i>2</i><span><b>直接問</b>：回答後面的數字就是出處，點一下跳回原文那一段。</span></li>
        <li><i>3</i><span><b>Studio 變教材</b>：語音摘要、心智圖、學習卡、測驗、簡報，同一批資料一次做完。</span></li>
        <li><i>4</i><span><b>分享給學員</b>：新進藥師自己問、自己測驗，問到的都是你選的資料。</span></li>
      </ul>
      ''' + P('提示詞・貼在 NotebookLM 對話框', '''請只根據來源，整理成新進藥師的學習單：
1. 三個一定要記住的重點
2. 兩個臨床上容易做錯的地方
3. 五題自我檢核題（附答案與出處）''') + '''
    </div>
  </div>'''))

A(S('出題：案例題與演練劇本', '用途②　出題與案例', 'green', '請 AI 出題：給它情境、難度、格式，再由你審題',
    '''  <div class="cols" style="--n:2">
    <div style="display:flex;flex-direction:column;gap:12px;min-width:0">
      ''' + P('提示詞・案例選擇題', '''你是臨床藥學教師。請針對（主題，例：高齡病人多重用藥），出 5 題案例式單選題，對象是（PGY 藥師）。
每題：一段 3–4 句的虛構案例、四個選項、正確答案、每個選項對或錯的理由。
難度：2 題記憶、2 題應用、1 題判斷。
凡是劑量、檢驗數值、交互作用，請標註「需核對」，不要編造文獻。''') + '''
      ''' + P('提示詞・用藥指導演練劇本', '''請寫一份 8 分鐘的用藥指導演練劇本，主題（吸入劑第一次使用）。
包含：病人背景（虛構）、病人會說的 5 句話（含一個擔心、一個誤解）、評分表 6 項（每項 0–2 分）、給扮演病人的人的提醒。''') + '''
    </div>
    <div style="display:flex;flex-direction:column;gap:12px;min-width:0">
      <div class="box rule" style="--c:var(--green)"><i>1</i><h3>先對答案</h3><p>每一題自己做一次。答案與解析回到仿單、指引核對，標「需核對」的地方優先看。</p></div>
      <div class="box rule" style="--c:var(--blue)"><i>2</i><h3>再看誘答選項</h3><p>錯的選項要「看起來合理」。太離譜的請它重出：「第 3 題的 B、D 太容易排除，換成臨床上真的會犯的錯」。</p></div>
      <div class="box rule" style="--c:var(--amber)"><i>3</i><h3>換成院內情境</h3><p>藥品品項、劑型、流程改成自己醫院的。AI 出的常是國外商品名與規格。</p></div>
    </div>
  </div>'''))

A(S('互動設計：問、玩、做', '互動簡報設計　原則', 'amber', '互動不是加動畫，是讓學員每隔幾分鐘動一次',
    '''  <div class="cols" style="--n:3">
    <div class="box rule tall" style="--c:var(--blue)"><i>問</i><h3>讓他先猜</h3><p>講答案之前先問一題。猜對猜錯都好，猜過的人會想知道答案。</p><p class="say">工具：聊天室打數字、投票、是非題<br>時間：30 秒</p></div>
    <div class="box rule tall" style="--c:var(--mag)"><i>玩</i><h3>把內容變成遊戲</h3><p>同一份內容，換成配對、排序、找錯、猜謎。規則越簡單越好，一句話講得完。</p><p class="say">工具：搶答網頁、一題多玩、簡報遊戲<br>時間：2–3 分鐘</p></div>
    <div class="box rule tall" style="--c:var(--green)"><i>做</i><h3>當場做一次</h3><p>聽懂不等於會做。讓學員寫一句話、說一次、操作一次，你才知道他學到哪裡。</p><p class="say">工具：聊天室寫一句、兩人演練、回示教<br>時間：3–5 分鐘</p></div>
  </div>
  ''' + note('amber', '怎麼排進 20 分鐘', '開場<b>問</b>一題 → 講 5 分鐘 → <b>玩</b>一個小遊戲 → 講 5 分鐘 → 當場<b>做</b>一次 → 收尾再<b>問</b>同一題。前後同一題，學員自己看得到進步。')))

def lt(items, c='blue', cols=2):
    return f'<div class="ltg" style="--c:var(--{c});--cols:{cols}">' + ''.join(f'<div class="lti"><i>{k}</i><span>{t}</span></div>' for k, t in items) + '</div>'


def ans(text, c='mag'):
    return flip('公布答案', text, c, '點一下公布答案')


def chat(t):
    return f'<p class="chatcue"><b>聊天室這樣打</b>{t}</p>'


A(S('四大機制：藥學版', '互動簡報設計　四大機制', 'green', '四個機制，任何藥學內容都能變成遊戲',
    """  <div class="mech">
    <div class="box" style="--c:var(--mag)"><h3>配對</h3><p>從選項裡挑出對的：單選、多選。</p><p class="ig"><b>藥學例</b>：哪一顆不能磨粉、哪些是低血糖症狀、哪一句是回示教。</p></div>
    <div class="box" style="--c:var(--amber)"><h3>組合</h3><p>左邊配右邊，或用聯想把兩樣東西連起來。</p><p class="ig"><b>藥學例</b>：縮寫配白話、藥品配衛教重點、看似聽似藥品。</p></div>
    <div class="box" style="--c:var(--blue)"><h3>排序</h3><p>排出先後順序或流程。</p><p class="ig"><b>藥學例</b>：吸入器步驟、胰島素筆注射、SBAR、給藥異常處理。</p></div>
    <div class="box" style="--c:var(--green)"><h3>線索</h3><p>提示一個一個給，越早猜到越厲害。</p><p class="ig"><b>藥學例</b>：猜藥品、猜交互作用、案例一步一步揭露。</p></div>
  </div>
  """ + note('green', '線上課怎麼互動', '每一題都有<b>數字或英文字母</b>：學員在聊天室打「B」「ACD」「1C 2A」或開麥克風說出來，講師看答案再按公布。接下來每個機制各玩兩題。')))

A(S('配對① 單選：哪一顆不能磨粉？', '一起玩　配對①　單選　聊天室打一個字母', 'mag', '阿伯吞不下藥，家屬問能不能磨粉。哪一顆不能磨？',
    """  <div class="ltwrap"><div class="ltmain">""" + lt([('A', '普拿疼（一般錠）'), ('B', '標示 SR／XL 的緩釋錠'), ('C', '維他命 B 群（一般錠）'), ('D', '胃乳片（咀嚼錠）')], 'mag', 2) + '</div><div class="ltside">' + chat('打一個字母，例如「A」') + """
  <div style="display:grid;grid-template-columns:1fr;gap:10px;flex:none">""" + ans('<b style="font-size:30px">B　緩釋錠</b><br>磨碎會讓一整天的藥量一次釋放，可能過量。腸溶錠也不能磨。不確定就問藥師、看仿單。') + """</div></div></div>"""))

A(S('配對② 多選：低血糖會怎樣？', '一起玩　配對②　多選　聊天室打所有對的字母', 'mag', '哪些是低血糖常見的症狀？（可複選）',
    """  <div class="ltwrap"><div class="ltmain">""" + lt([('A', '冒冷汗'), ('B', '手發抖'), ('C', '一直想上廁所'), ('D', '心跳變快'), ('E', '很口渴'), ('F', '頭暈、注意力不集中')], 'mag', 3) + '</div><div class="ltside">' + chat('打所有你覺得對的字母，例如「ACE」') + """
  <div style="display:grid;grid-template-columns:1fr;gap:10px;flex:none">""" + ans('<b style="font-size:30px">A、B、D、F</b><br>頻尿、口渴比較像<b>高</b>血糖。多選題的好處：大家答案不一樣，剛好可以討論。') + """</div></div></div>"""))

A(S('組合① 左配右：縮寫變白話', '一起玩　組合①　左邊配右邊　聊天室打數字＋字母', 'amber', '處方上的縮寫，病人應該聽到哪一句？',
    """  <div class="ltwrap"><div class="ltmain"><div style="display:grid;grid-template-columns:minmax(0,2fr) minmax(0,5fr);gap:18px;flex:1">
    """ + lt([('1', 'QD'), ('2', 'TID'), ('3', 'AC'), ('4', 'HS'), ('5', 'PRN')], 'amber', 1) + lt([('A', '睡覺前吃'), ('B', '一天吃三次'), ('C', '不舒服的時候才吃'), ('D', '一天吃一次，每天固定時間'), ('E', '吃飯前吃')], 'blue', 1) + """
  </div>
  """ + '</div><div class="ltside">' + chat('打數字配字母，例如「1A 2C 3B…」') + ans('<b style="font-size:26px">1D　2B　3E　4A　5C</b><br>我們習慣的縮寫，病人一個都聽不懂：互動本身就是教學內容。', 'amber') + '</div></div>'))

A(S('組合② 聯想：這個藥，要提醒什麼？', '一起玩　組合②　聯想　聊天室打數字＋字母', 'amber', '看到藥名，你第一個想到要提醒病人什麼？',
    """  <div class="ltwrap"><div class="ltmain"><div style="display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:18px;flex:1">
    """ + lt([('1', 'Warfarin（抗凝血）'), ('2', 'Metformin（降血糖）'), ('3', 'ACE 抑制劑（降血壓）'), ('4', 'Statin（降血脂）')], 'amber', 1) + lt([('A', '可能會乾咳'), ('B', '肌肉痠痛無力要回診'), ('C', '綠色蔬菜的量要穩定'), ('D', '隨餐吃，減少腸胃不適')], 'blue', 1) + """
  </div>
  """ + '</div><div class="ltside">' + chat('打數字配字母，例如「1A 2B…」') + ans('<b style="font-size:26px">1C　2D　3A　4B</b><br>聯想題適合複習：一個藥名，帶出一句病人聽得懂的提醒。', 'amber') + '</div></div>'))

A(S('排序① 吸入器步驟', '一起玩　排序①　操作步驟　聊天室打字母順序', 'blue', '定量噴霧吸入器（MDI）：請排出正確順序',
    """  <div class="ltwrap"><div class="ltmain">""" + lt([('A', '含住吸嘴，慢慢吸氣的同時按壓一下'), ('B', '用完類固醇吸入劑後漱口'), ('C', '打開蓋子，上下搖勻'), ('D', '閉氣約 10 秒，再慢慢吐氣'), ('E', '先把氣慢慢吐乾淨')], 'blue', 1) + '</div><div class="ltside">' + chat('打字母順序，例如「A-B-C-D-E」') + ans('<b style="font-size:28px">C → E → A → D → B</b><br>五個步驟剛好：太少沒挑戰，太多會亂。實際細節依各產品仿單為準。', 'blue') + '</div></div>'))

A(S('排序② 胰島素筆注射流程', '一起玩　排序②　先後流程　聊天室打字母順序', 'blue', '胰島素筆注射：哪一步先做？',
    """  <div class="ltwrap"><div class="ltmain">""" + lt([('A', '選好部位，清潔皮膚'), ('B', '裝上新針頭'), ('C', '調到要打的劑量'), ('D', '按到底後停 10 秒再拔針'), ('E', '先空打 2 單位，確認有藥滴出')], 'blue', 1) + '</div><div class="ltside">' + chat('打字母順序，例如「A-B-C-D-E」') + ans('<b style="font-size:28px">B → E → C → A → D</b><br>流程題可以只打亂兩步，請大家找出「哪兩步顛倒了」，難度更高。細節依產品說明。', 'blue') + '</div></div>'))

A(S('線索① 猜猜我是誰：飲料篇', '一起玩　線索①　猜到的人在聊天室打答案', 'green', '提示一個一個開：最早猜到的人最厲害',
    """  <div class="flips big" style="--n:4;--mh:400px">
    """ + flip('提示 1', '我是早餐店、便利商店都買得到的一種<b>果汁</b>。', 'green', '點一下開提示') + flip('提示 2', '我的味道<b>酸酸苦苦</b>，有人愛、有人怕。', 'amber', '點一下開提示') + flip('提示 3', '我會抑制腸道的 <b>CYP3A4</b>，讓某些藥在血中的濃度升高。', 'blue', '點一下開提示') + flip('答案', '<b style="font-size:30px">葡萄柚汁</b><br>部分降血脂藥、鈣離子阻斷劑等，服藥期間要提醒病人避開。', 'mag', '點一下公布答案') + """
  </div>
  """ + chat('打「提示幾＋你的答案」，例如「提示2：柳橙汁」')))

A(S('線索② 猜猜我是誰：老藥篇', '一起玩　線索②　猜到的人在聊天室打答案', 'green', '一百多歲的老藥：你第幾個提示就猜到？',
    """  <div class="flips big" style="--n:4;--mh:400px">
    """ + flip('提示 1', '我已經<b>一百多歲</b>了，家裡藥箱常常有我。', 'green', '點一下開提示') + flip('提示 2', '我的祖先來自<b>柳樹皮</b>。', 'amber', '點一下開提示') + flip('提示 3', '<b>低劑量</b>的我，常用來預防心肌梗塞、中風再發。', 'blue', '點一下開提示') + flip('答案', '<b style="font-size:30px">阿斯匹靈</b><br>提醒病人：拔牙、手術前要告訴醫師；黑便要回診。', 'mag', '點一下公布答案') + """
  </div>
  """ + chat('打「提示幾＋你的答案」，例如「提示1：普拿疼」') + note('green', '設計重點', '提示從「人人都知道」排到「專業才知道」：前面讓大家敢猜，後面讓專業的人有成就感。')))

A(S('進階範例：把機制做成一套教案', '進階範例　配對、排序、線索的完整版　掃 QR 自己玩', 'green', '同樣的機制，做成一整套可以帶活動的網頁',
    '''  <div class="tls5" style="display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:12px;flex:1">
    ''' + tl('ex_jp', '原來是日本歌', '線索：聽一段→再聽→提示→四選一', 'https://mattsue1003.github.io/taigi-from-japan-songs/', 'mag', '開啟', True)
    + tl('ex_us', '西洋老歌猜猜看', '線索：收音機一段→電影年代提示→四選一', 'https://mattsue1003.github.io/us-oldies-radio/', 'blue', '開啟', True)
    + tl('ex_place', '消失的景點', '線索：老照片→提示→三選一→當年影像', 'https://mattsue1003.github.io/taiwan-lost-places/', 'amber', '開啟', True)
    + tl('ex_item', '消失的商品', '探照燈＋配對：照一角→看整張→答案影片', 'https://mattsue1003.github.io/lost-items-spotlight/', 'green', '開啟', True)
    + tl('ex_rpg', '那天，在案家', '遊戲化：RPG 每一步選擇都有專業建議', 'https://mattsue1003.github.io/homecare-harassment-rpg/', 'ink', '開啟', True) + '''
  </div>
  ''' + P('提示詞・做一套線索猜謎教案（桌機代理人）', '做一個單一 HTML 猜謎教學網頁「常見藥品外觀猜猜看」10 題：先探照燈只露一角 → 按「下一個提示」給線索 → 四選一 → 公布答案與一句衛教重點。要有全螢幕、字可放大、計時器，做好放到 GitHub Pages 給我網址。')))

A(keep('先體驗：教室螢幕'))
QA = 'https://quiz-arena-wemg.onrender.com/'
QRS['quiz-arena'] = QA
A('''<section class="slide" data-title="先體驗：QuizArena">
  <div class="eyebrow" style="--c:#5B3FE4"><span class="sq"></span>先體驗　老師出題，全班用手機一起答</div>
  <h2>QuizArena：學生掃碼加入，全班用手機一起搶答</h2>
  <div class="cols" style="--n:2;grid-template-columns:minmax(0,7fr) minmax(0,4fr)">
    <a class="work" href="''' + QA + '''" target="_blank" rel="noopener" style="height:100%"><div class="ph" style="flex:1"><img src="img/ex/quiz-arena.jpg" alt="QuizArena 首頁：輸入遊戲 PIN 加入，四種玩法" loading="lazy"></div><div class="t">quiz-arena-wemg.onrender.com</div></a>
    <div style="display:flex;flex-direction:column;gap:12px;min-width:0">
      ''' + qrcard('quiz-arena', '掃描一起玩', '開啟 QuizArena', '#5B3FE4', QA) + '''
      <ul class="keys" style="--c:#5B3FE4">
        <li><i>1</i><span><b>出題</b>：老師頁建立題組，選擇、是非、簡答、投票四種題型，可放圖片</span></li>
        <li><i>2</i><span><b>開局</b>：選玩法，大螢幕顯示 PIN 和 QR code；學生輸入暱稱就加入，不用註冊</span></li>
        <li><i>3</i><span><b>看結果</b>：排行榜、各題答對率，成績可下載成 Excel</span></li>
      </ul>
      <div class="note" style="--c:#5B3FE4"><b>出題</b><span>請 ChatGPT 依「題目｜選項1｜選項2｜選項3｜選項4｜正解編號」出 10 題用藥常識題，核對後用「批次貼上題目」一次貼上。</span></div>
    </div>
  </div>
</section>''')
A(keep('教案① 實作：Gemini Canvas 搶答網頁',
       [('教案設計①　實作：Gemini Canvas', '實作③　互動網頁'),
        ('給誰用（祖孫一起玩）', '給誰用（病人衛教或新進藥師）'),
        ('再到實作⑦上架', '再放上 GitHub Pages')],
       prompt=('提示詞・用藥迷思搶答網頁', '幫我做一個互動網頁：「用藥迷思大挑戰」是非題搶答，給社區民眾衛教用。10 題是非題（例：藥吃到症狀好了就可以自己停？），大字、大按鈕，答完顯示一句 30 字內的說明，可分兩隊計分，答對放煙火。題目與說明請保守、不要寫劑量，我會自己核對。繁體中文，溫暖配色。'),
       newtitle='實作③ Gemini Canvas 做搶答網頁'))

# ── 簡報設計：四個面向 ──
A(S('簡報設計：四個面向', '簡報設計　總覽', 'amber', '簡報設計四個面向：都從「丟一個參考給 AI」開始',
    '''  <div class="mech">
    <a class="box" href="#@方法：參考別人的 UI 風格" style="--c:var(--mag);text-decoration:none;color:var(--ink)"><h3>① 簡報圖片</h3><p>把喜歡的網頁設計、簡報畫面截圖丟給 AI，請它照這個風格畫你要的圖。</p><p class="ig"><b>做出來</b>：封面圖、衛教海報、資訊圖、插圖。</p><p class="say">ChatGPT 做圖・Gemini 建立圖像</p></a>
    <a class="box" href="#@面向② 丟簡報模板，設計同風格的圖" style="--c:var(--blue);text-decoration:none;color:var(--ink)"><h3>② 簡報模板</h3><p>把醫院或自己常用的簡報模板丟給 AI，請它依模板的 UI 設計配套的圖。</p><p class="ig"><b>做出來</b>：跟模板同色系的章節圖、圖示、內頁配圖。</p><p class="say">模板截圖 2–3 頁＋色碼</p></a>
    <a class="box" href="#@面向③ 丟圖片或丟網址" style="--c:var(--amber);text-decoration:none;color:var(--ink)"><h3>③ 圖片與網頁</h3><p>丟圖片，做出同風格的簡報 UI；丟一個網頁，做出同風格的網頁型簡報。</p><p class="ig"><b>做出來</b>：像今天這份可以點、可以玩的網頁簡報。</p><p class="say">Gemini Canvas・桌機代理人</p></a>
    <a class="box" href="#@面向④ Gemini Notebook 簡報" style="--c:var(--green);text-decoration:none;color:var(--ink)"><h3>④ Gemini Notebook</h3><p>NotebookLM 的簡報最漂亮，但每頁偏向一張圖，字改不動。</p><p class="ig"><b>解法</b>：Canva 魔法圖層把字和圖分開，再改成自己的內容。</p><p class="say">NotebookLM＋Canva 圖層分離</p></a>
  </div>
  ''' + note('amber', '工具原則', '不要只在一般「對話」裡做簡報。Gemini 切到<b>任務</b>、ChatGPT 切到<b>工作</b>，或下載<b>桌機版代理人</b>（Antigravity），成品好很多，也能一步一步修正。')))

A(keep('方法：參考別人的 UI 風格', [('教案設計⑥⑧　做圖、做網頁的共同方法', '面向①②③　共同方法：先給參考')]))
A(keep('教案⑥ ChatGPT 參考風格做學習單',
       [('教案設計⑥　紙本：ChatGPT 參考風格', '面向①　簡報圖片：ChatGPT 參考風格'),
        ('拿一張喜歡的海報當參考，做出同風格的學習單、海報', '拿一張喜歡的畫面當參考，做出同風格的簡報圖片、衛教海報')],
       prompt=('提示詞・參考畫面做圖', '請參考這張圖的 UI 設計（右側直排大標題、粉彩粉橘配淡藍、手繪線條人物、彩色小標籤標題、左下圓角「溫馨提醒」框），只參考版面與配色，不要複製它的文字、QR code 和標誌。幫我做一張 A4 直式衛教海報：右側直排標題「領藥三件事」。三個標籤段落：核對：藥袋上的姓名是不是自己；看清楚：一天吃幾次、什麼時候吃；問藥師：有不懂的地方當場問。溫馨提醒：看病、買藥時，記得帶著藥袋。繁體中文、字要大、不要錯字。'),
       newtitle='面向① ChatGPT 參考風格做圖'))
A(keep('教案⑥ 免費版：Gemini 建立圖像',
       [('教案設計⑥　免費替代：Gemini', '面向①　簡報圖片：免費用 Gemini')],
       prompt=('提示詞・A4 衛教圖', '幫我製作一張衛教圖片，A4 直式大小，對象是長者。主題：用藥安全。風格：溫暖繪本風。內容分 6 格：領藥先核對姓名、照藥袋上的時間吃、不自己停藥、不吃別人的藥、藥品放在陰涼乾燥處、看病記得帶藥袋。字要大、繁體中文、不要錯字。'),
       newtitle='面向① 免費版：Gemini 建立圖像'))

A(stepper('面向② 丟簡報模板，設計同風格的圖', '面向②　簡報模板設計　跟著做一次', 'blue', '把簡報模板丟給 AI：請它照模板的 UI 設計配套圖片', [
    ('tp01_template.jpg', '模板畫面：這裡用「網頁簡報範本庫」的清透醫療藍當例子', '截模板的 2–3 頁', '封面、內頁、章節頁各一張。醫院公版、學會模板、Canva 模板都可以。<b>Mac</b> 按 <span class="kbd">⌘</span><span class="kbd">⇧</span><span class="kbd">4</span>，<b>Windows</b> 按 <span class="kbd">Win</span><span class="kbd">⇧</span><span class="kbd">S</span>。'),
    ('tp02_prompt.jpg', 'gemini.google.com：按「＋」上傳模板截圖，貼上提示詞', '上傳到 Gemini，貼上提示詞', '按輸入框左邊的「＋」上傳截圖，再貼上下方提示詞。說清楚用途、比例，以及「右邊留白放標題」。'),
    ('tp03_describe.jpg', 'Gemini 先描述模板風格：配色、線條與圖形、留白', '先看它怎麼描述風格', '請它先用 3 句話說出模板的配色、線條、留白。說錯了就在這裡更正，再讓它畫圖。'),
    ('tp04_result.jpg', '成品：白底、藍綠色系、右邊三分之一留白，圖上沒有字', '拿到同風格的配圖', '顏色跟模板一致，右邊留白可以放標題。圖上不放字：AI 畫的字容易錯也改不動，字交給 PowerPoint 或 Canva 打。在同一個對話繼續說「同樣風格，再做三張章節圖」，整組風格才會一致。'),
], P('提示詞・依模板做配圖（畫面中實際使用的）', '''這張是我的簡報模板封面。請先用 3 句話描述它的 UI 風格（配色、線條、留白），再依同樣風格做一張 16:9 的章節配圖，主題「高齡病人用藥安全」：藥師與長輩在櫃台對話，右邊三分之一留白放標題。圖上不要放任何文字，不要出現真實藥品商標，顏色只用模板裡的顏色。''')))

A(S('面向③ 丟圖片或丟網址', '面向③　圖片與網頁應用', 'amber', '丟圖片，還是丟網址？兩種都可以，結果不一樣',
    '''  <div class="cols" style="--n:2">
    <div class="box rule tall" style="--c:var(--amber)"><i>圖</i><h3>丟截圖：外觀最準</h3><p>AI 直接「看到」配色、字體、版面。封面一張、內頁一張，有幾種版型就各截一張。</p><p class="say">適合：Gemini Canvas、ChatGPT<br>做出：同風格的簡報 UI、網頁型簡報</p><p>下一頁示範：兩張截圖，做出 8 頁網頁型簡報。</p></div>
    <div class="box rule tall" style="--c:var(--blue)"><i>網</i><h3>丟網址：連結構一起學</h3><p>桌機版代理人會自己打開網頁，看版面、看有哪些頁面類型、怎麼換頁，再照著做。</p><p class="say">適合：Antigravity 等桌機代理人<br>做出：整份網頁型簡報，還能幫你上傳</p><p>今天這份簡報就是這樣做的：給一個舊簡報的網址，說「參考這個 UI，內容換成藥師的兩堂課」。</p></div>
  </div>
  ''' + P('提示詞・丟網址做網頁型簡報（桌機代理人）', '請打開這個網頁（貼網址），參考它的 UI 設計（配色、字體、版型、換頁方式），幫我做一份網頁型簡報，存成一個 index.html。主題（吸入劑怎麼用），對象（新進藥師），共 10 頁：封面、今天的重點、5 頁步驟、2 頁點選作答的小測驗、帶走清單。只參考設計，不要複製它的文字、圖片與標誌。做完先開給我看，我確認內容後再上傳。')))

A(keep('教案⑧ 參考設計做網頁型簡報',
       [('教案設計⑧　實作：參考設計做網頁型簡報', '面向③　截圖變網頁型簡報'),
        ('匯出 HTML 後到實作⑦上架', '匯出 HTML 後放上 GitHub Pages'),
        ('<b>內容一定要核對</b><p>這頁寫 14 秒，是 WHO 的切點；台灣國健署手冊用 12 秒。AI 不會主動告訴你用了哪一版，請以國健署最新手冊為準。</p>',
         '<b>內容一定要核對</b><p>這頁寫 14 秒，是 WHO 的切點；台灣國健署手冊用 12 秒。AI 不會主動告訴你用了哪一版。藥學內容也一樣：國外與台灣的建議、規格可能不同。</p>')],
       prompt=('提示詞・參考設計做網頁型簡報', '參考這兩張網站截圖的設計風格（白底、粗黑字、彩色小方塊、數字統計列、膠囊按鈕），幫我做一份 8 頁的網頁型簡報：「吸入劑怎麼用」，給新進藥師教學用。用左右鍵換頁、上方有頁碼和進度條，第 1 頁封面、第 2 頁用數字統計列、中間每頁一個步驟卡片，最後 2 頁是點選作答的小測驗。內容我會自己核對。繁體中文，不要用截圖裡的人和商標。'),
       newtitle='面向③ 參考設計做網頁型簡報'))

A(S('素材資料庫：三個網站直接用', '面向③　網頁簡報素材資料庫　點卡片直接開', 'amber', '不知道怎麼形容風格？到素材資料庫用挑的',
    '''  <div class="exgrid" style="--m:3;max-height:470px">
    ''' + ex('slide-asset-library', '簡報素材庫', '字型、配色、標題文字效果、轉場、畫面動畫、動態字、版面、圖表、互動元件，一項一項挑') + '''
    ''' + ex('web-slide-templates', '網頁簡報範本庫', '整套做好的網頁簡報範本，附編輯器，換成自己的字就能用') + '''
    ''' + ex('web-slide-studio', '簡報工坊', '選一套、換版型、換風格，直接匯出成一個 HTML 檔') + '''
  </div>
  ''' + note('amber', '為什麼需要', '請 AI 做簡報最難的是「說不出想要的樣子」。這三個網站把文字效果、動畫、轉場、圖案風格都做成看得到的樣本，挑好之後複製給 AI 就可以。下一頁是用法。')))

A(stepper('素材庫怎麼用：挑好，複製給 AI', '面向③　素材庫　跟著做一次', 'amber', '素材庫用法：挑進素材籃，一鍵變成給 AI 的提示詞', [
    ('al01_home.jpg', 'mattsue1003.github.io/slide-asset-library：左邊是 20 個分類', '打開簡報素材庫', '掃上一頁的 QR 或點連結。左邊選分類：字型、配色、轉場、動畫、互動元件…每個素材都是會動的樣本。'),
    ('al02_cat.jpg', '「轉場」分類：滑鼠移上去會播放，喜歡的按「＋ 素材籃」', '看到喜歡的就加入', '滑鼠移到樣本上會播放效果。按「＋ 素材籃」，按鈕變成「已加入」，右上角的數字會加一。'),
    ('al03_basket.jpg', '右上角「素材籃」：配色、字型、轉場、互動元件各挑了一些', '打開右上角「素材籃」', '挑 4–6 個就夠：一組配色、一個字型、一兩個轉場、一個互動元件。太多反而雜。'),
    ('al04_copied.jpg', '按「複製全部（給 AI）」：素材說明與程式碼已在剪貼簿', '按「複製全部（給 AI）」', '它會把每個素材的名稱、用法和程式碼組成一段完整的提示詞，開頭已經寫好「請幫我製作一份網頁簡報」。'),
    ('c01_prompt.jpg', '貼到 Gemini Canvas 或桌機版代理人（畫面是 Canvas 的輸入框）', '貼給 AI，加上你的主題', '在複製的內容後面加上下方這段，說明主題、對象、頁數。不想寫提示詞也可以按「套用到簡報工作室」直接改字。'),
], P('提示詞・接在素材說明後面', '''請用上面這些素材，做一份 8 頁的網頁型簡報：「高齡病人用藥安全」，對象是新進藥師。
1. 第 1 頁封面、中間每頁一個重點、第 7 頁放一題點選作答、最後一頁帶走清單
2. 左右鍵換頁，上方有頁碼
內容不寫具體劑量，我會自己核對。繁體中文。''')))

A(S('範例：衛教簡報（給民眾）', '範例　衛教簡報　點卡片直接開、掃 QR 帶回家', 'amber', '給民眾看的網頁簡報：一頁一個重點，字大、圖多',
    '''  <div class="exgrid exg6" style="--m:3;max-height:600px">
    ''' + ex('health-check-popup-book', '翻開健康這本書', '成人健檢：立體書翻頁') + ex('walking-aids-guide', '走路輔具怎麼選', '輔具比較：水彩插畫＋出處') + ex('depression-care-onepage', '看見憂鬱，接住一個人', '一頁式：數據＋怎麼開口') + ex('essential-oil-special-kids', '特殊兒精油放鬆', '證據等級標籤') + ex('winter-smartwatch-exercise', '善用智慧手錶冬季運動', '廣播用：計算器＋紅綠燈') + note('amber', '看什麼', '同一招：找一份喜歡的設計丟給 AI 參考 UI，再換成自己的內容。點開看它怎麼把一個主題拆成一頁一個重點。') + '''
  </div>'''))

A(S('範例：教學簡報（給專業人員）', '範例　教學簡報　點卡片直接開', 'amber', '給專業人員的網頁簡報：地圖、闖關、測驗做在簡報裡',
    '''  <div class="exgrid exg6" style="--m:3;max-height:600px">
    ''' + ex('dementia-assess-rehab', '失智症評估及復健', '3D 小島地圖＋闖關測驗') + ex('ohs-caregiver-safety', '職業安全與衛生', '3 小時：先猜→內容→檢核') + ex('xileyuan-dementia-exercise', '有事做，才有好日子', '積分課：真人示範片段') + ex('disability-daily-support', '身心障礙日常生活支持', '299 頁 PPT 轉網頁') + ex('miaoli-icope-share', 'ICOPE × AI', '資源資料庫＋圖表連動') + note('green', '共同點', '目錄可以跳、文字點了放大、有 QR 帶回家、可下載 PDF。測驗、計時、投票都做在簡報裡，不用切換軟體。') + '''
  </div>'''))

A(keep('做 PPT：NotebookLM',
       [('做 PPT　NotebookLM 自己做', '面向④　Gemini Notebook（NotebookLM）簡報'),
        ('要<b>好改</b>：Gemini 任務 ＋ @筆記本（上一頁）。', '要<b>好改</b>：Gemini 任務模式（後面會教）。')],
       newtitle='面向④ Gemini Notebook 簡報'))
A(keep('教案⑥ Canva 魔法圖層改字改圖',
       [('教案設計⑥　Canva 魔法圖層', '面向④　Canva 魔法圖層（圖層分離）'),
        ('<b>上傳 AI 做好的海報</b><p>點「上傳」選圖片。', '<b>上傳 AI 做好的圖或簡報頁</b><p>NotebookLM 的簡報先把每一頁存成圖片。點「上傳」選圖片。')],
       newtitle='面向④ Canva 魔法圖層改字改圖'))

# ── 工具與工作流程 ──
A(S('工具怎麼選：對話、任務、桌機代理人', '工具與工作流程', 'ink', '同一段提示詞，放在哪裡做，成品差很多',
    '''  <div class="cols" style="--n:3">
    <div class="box rule tall" style="--c:var(--muted)"><i>✗</i><h3>一般對話</h3><p>回得快，但簡報很陽春：版面單調、配圖是灰色方框，要你自己換。</p><p class="say">適合：問問題、改文字、出題<br>不適合：做簡報</p></div>
    <div class="box rule tall" style="--c:var(--blue)"><i>✓</i><h3>任務／工作模式</h3><p>Gemini 切「任務」、ChatGPT 切「工作」。它會自己規劃、找資料、畫插圖、檢查版面，再給你檔案。</p><p class="say">Gemini 任務：約 5 分鐘<br>ChatGPT 工作：約 15 分鐘<br>做完可以說「第 3 頁改成…」慢慢修</p></div>
    <div class="box rule tall" style="--c:var(--green)"><i>★</i><h3>桌機版代理人</h3><p>下載到電腦的 AI 代理人（Antigravity 等）。直接在你的資料夾裡建檔案、開瀏覽器檢查，還能幫你上傳到 GitHub。</p><p class="say">適合：網頁型簡報、要反覆修改的作品<br>一定要下載桌機版，網頁版做不到</p></div>
  </div>
  ''' + note('amber', '建議順序', '先用 Gemini <b>任務</b>做出第一份（最快上手）→ 想要網頁型、想放上網，再裝<b>桌機版代理人</b>。接下來四頁依序示範。')))

A(keep('做 PPT：Gemini 要用「任務」',
       [('做 PPT　Gemini 任務模式', '工具　Gemini 任務模式'),
        ('<b>最後一頁：數字和帳號要核對</b><p>「400 家」「LINE ID」這類資料，上台前到國健署網站確認一次。</p>',
         '<b>最後一頁：數字和帳號要核對</b><p>「400 家」「LINE ID」這類資料它寫得很肯定，上台前到官方網站確認一次。藥學簡報的劑量與數值也一樣。</p>')],
       prompt=('提示詞・任務模式做簡報', '幫我做一份 8 頁的 PowerPoint 簡報（.pptx）：「高齡病人用藥安全」，對象是新進藥師的在職教育。每頁一個重點、字要大，配一張溫暖的手繪插圖；第 4 頁與第 7 頁各放一題互動提問（下一頁公布答案）；最後一頁是「明天上班可以做的三件事」。內容保守、不寫具體劑量，繁體中文，做好提供下載。')))
A(keep('做 PPT：ChatGPT 工作模式', [('做 PPT　ChatGPT 也可以', '工具　ChatGPT 工作模式')]))
A(keep('Antigravity 下載與畫面',
       [('AI 代理人　Google Antigravity', '工具　桌機版代理人：Antigravity'),
        ('輸入框左下（畫面是 Gemini 4 Argon），下一頁教怎麼選。', '輸入框左下（畫面是 Gemini 4 Argon）。做網頁、做簡報選強一點的模型，不要選 Flash。')]))
A(BY['Antigravity、ChatGPT、Claude 都能當代理人嗎'].replace('功能和方案每個月在變（11/15 查證）。','功能和方案每個月在變，用之前到官網再看一次。'))

# ── 代理人實作：Canva、現有 PPT、操控電腦、圖表 ──
A(stepper('代理人改 Canva 簡報', '工具　桌機版代理人：改 Canva　實際操作畫面', 'mag', '把 Canva 簡報交給 AI 修：兩條路', [
    ('cv00_chrome.jpg', 'claude.com/chrome：按 Add to Chrome，付費方案才能用', '路線 A：裝 Chrome 擴充功能', '裝好、登入後，在 Chrome 右側叫出 Claude。它看得到你已登入的 Canva，會自己點、自己打字。第一次進 canva.com 會問你允不允許，按允許才會動手。'),
    ('cv01_cover.jpg', 'Canva 連接器做出來的 4 頁簡報，直接存在你的 Canva 帳號', '路線 B：Canva 連接器', '桌面版 Claude 設定 → 連接器 → Canva，登入授權一次。不用開瀏覽器，AI 直接讀、建立、修改你的設計。這份示範簡報就是連接器做的。ChatGPT 也能連 Canva，但多半只能做新的設計。'),
    ('cv02_chart.jpg', '第 3 頁：數字做成 Canva 原生圖表，之後還能改數字', '先檢查數字頁', '請它把數字做成 Canva 的「圖表」元素，不要做成圖片。數字逐一和原始資料對過，「示範數字」這種標註要留著。'),
    ('cv03_edit.jpg', 'AI 透過 Chrome 直接改標題：雙擊、全選、打字', 'AI 在 Chrome 裡直接改字', '你看得到它每一步在點哪裡。不滿意按 Canva 左上的復原，或跟它說「改回去」。'),
], P('提示詞・請 AI 優化 Canva 簡報', '''請打開我的 Canva 設計「高齡病人用藥安全」，幫我優化：
1. 每頁標題改成一句結論（例如「介入件數四年成長近 3 倍」）
2. 一頁最多 3 個重點，字放大
3. 數字頁改成 Canva 圖表，數字照原本的，一個都不能改
4. 動手前先列出你要改哪幾頁、改什麼，等我同意再改''')))

A(stepper('現有 PPT 交給代理人優化', '工具　桌機版代理人：優化現有 PPT　實際成品', 'blue', '舊的 PPT 丟進資料夾，請代理人改成新的一份', [
    ('pc1_before.jpg', '優化前：預設版面、整頁條列，數字擠在文字裡', '原本的簡報', '把舊的 .pptx 放進代理人看得到的資料夾。院內公版也可以一起放進去，請它沿用。'),
    ('pc3_cover.jpg', '優化後封面：同樣的字，重新排版、放大', '另存一份新的', '提醒它「原檔不要動，另存新檔」。做完請它把每一頁轉成圖片給你看，比打開檔案一頁頁翻快。'),
    ('pc4_chart.jpg', '數字頁：PowerPoint 原生長條圖，右鍵「編輯資料」就能改', '數字變成可改的圖表', '指定「PowerPoint 原生圖表」，之後主管要改數字，你自己右鍵就能改，不用再找 AI。'),
], P('提示詞・優化現有 PPT', '''這個資料夾裡有「原始簡報.pptx」。請另存一份「優化後簡報.pptx」，原檔不要動：
1. 每頁標題改成一句結論；條列改成卡片或圖示，一頁 3–5 個重點，字 20 級以上
2. 數字頁做成 PowerPoint 原生長條圖（可以右鍵編輯資料），數字一個都不能改
3. 配色：米白底、藍色重點，全份一致
4. 做完把每一頁轉成圖片給我檢查''') + '<div class="links" style="display:flex;gap:10px;flex-wrap:wrap">' + lk('練習檔：原始簡報.pptx', 'demo-ppt/原始簡報.pptx') + lk('參考：優化後簡報.pptx', 'demo-ppt/優化後簡報.pptx') + '</div>'))

A(stepper('讓 AI 直接操控電腦', '工具　桌機版代理人：操控電腦上的 PowerPoint', 'green', '不改檔案，請 AI 直接在 PowerPoint 裡動手', [
    ('pc1_before.jpg', 'AI 打開電腦裡的 PowerPoint，切到第 3 頁', '打開 App、找到要改的頁', '第一次使用，Mac 會跳出「輔助使用」「螢幕錄製」權限，要到系統設定允許，它才看得到畫面、按得到按鈕。'),
    ('pc2_title.jpg', '標題已經被 AI 改掉，還沒存檔，你可以先看', 'AI 在 App 裡直接改', '你看著它改，滿意再叫它存檔。比較慢，適合沒辦法交出檔案、只能在 App 裡操作的情況，例如院內系統。'),
], P('提示詞・請 AI 操作 PowerPoint', '''請打開 PowerPoint 裡的「原始簡報」，到第 3 頁：
1. 把標題改成「藥事照護介入，四年成長近 3 倍」
2. 改完截圖給我看，先不要存檔
3. 遇到要登入、付款或刪除的畫面就停下來問我''') + note('amber', '什麼時候用', '能交檔案就交檔案（上一頁），又快又準；只能在 App 裡做的事，才請它操控電腦。')))

A(S('圖表：數字要對，還要會動', '工具　簡報裡的圖表', 'ink', '圖表的數字要你給，AI 只負責畫',
    '''  <div class="cols" style="--n:2;grid-template-columns:minmax(0,6fr) minmax(0,5fr)">
    <div class="box tall ichart" data-chart='{"unit":{"介入件數":"件","比前一年成長":"%"},"labels":["112 年","113 年","114 年","115 年"],"sets":{"介入件數":[120,185,260,340],"比前一年成長":[0,54,41,31]}}'>
      <div class="ic-top"><h3>網頁簡報：點一下就能互動</h3><div class="ic-btns"></div></div>
      <div class="ic-plot"></div>
      <p class="ic-say">點長條看數字；按上方切換「件數／成長」</p>
    </div>
    <div style="display:flex;flex-direction:column;gap:12px;min-width:0">
      <div class="box" style="gap:6px"><h3 style="font-size:22px">要注意的四件事</h3><ul class="keys" style="--c:var(--ink)">
        <li><i>1</i><span><b>數字自己貼</b>：貼表格給它，不要叫 AI 去查或估。</span></li>
        <li><i>2</i><span><b>不要用 AI 生成圖片做圖表</b>：長條高度、數字常常對不上。</span></li>
        <li><i>3</i><span><b>請它在圖下列出原始數字</b>，你逐一核對。</span></li>
        <li><i>4</i><span><b>一般簡報用原生圖表</b>（PPT、Canva），之後自己能改數字。</span></li>
      </ul></div>
      ''' + P('提示詞・做互動圖表', '''請用下面的數字做一張長條圖，數字一個都不能改、不要補資料：
年度,介入件數
112,120　113,185　114,260　115,340
網頁版：點長條顯示數字，可以切換「件數／比前一年成長 %」，進場有長高的動畫
PPT 版：用 PowerPoint 原生圖表，可以右鍵編輯資料
最後把你用的數字列成表格給我核對''') + '''
    </div>
  </div>'''))


A(stepper('請代理人幫你上傳 GitHub', '工具　桌機版代理人：上傳　跟著做一次', 'green', '做好的網頁簡報，請代理人直接幫你放上網', [
    ('cv_46_gh_new.jpg', 'github.com：免費註冊帳號，這一步自己做', '你先做一次：註冊 GitHub', '到 github.com 免費註冊。登入、授權這些步驟自己按，不要把密碼打給 AI。'),
    ('ag01_home.jpg', 'Antigravity：左邊選簡報所在的資料夾，下方輸入框貼提示詞', '打開代理人，貼上提示詞', '選好簡報所在的資料夾，貼上下方提示詞。它會先問儲存庫名稱、公開或私人，每個指令都請你按同意，看清楚再按。'),
    ('up01_repo.jpg', '上傳完成：GitHub 上看得到檔案（這是今天這份簡報的儲存庫）', '上傳完成，檔案在 GitHub 上', '打開 github.com/你的帳號/名稱，確認 index.html 在裡面。這份簡報就是這樣由代理人上傳的。'),
    ('r_gh-pages.jpg', 'Settings → Pages：Branch 選 main，按 Save', '確認 Pages 已開啟', '代理人通常會幫你開。沒開的話到 Settings → Pages，Branch 選 main 再按 Save，等一兩分鐘。'),
    ('up02_live.jpg', '網址：帳號.github.io/名稱，任何人都能打開', '拿到網址，做成 QR', '之後要改內容，說「第 5 頁改成…，改完重新上傳」。公開網址全世界看得到：病人資料、院內未公開文件不要放。'),
], P('提示詞・請代理人上傳到 GitHub Pages', '''請把這個資料夾裡的網頁簡報上傳到我的 GitHub，並開啟 GitHub Pages：
1. 上傳前先檢查：檔案裡有沒有病人資料、個資、帳號密碼，有的話先告訴我
2. 儲存庫名稱用（med-slides），設為公開
3. 首頁檔名要是 index.html
4. 開啟 GitHub Pages（main 分支），等網址可以打開後把網址給我
需要登入或授權的步驟請停下來，讓我自己操作。''')))

A(keep('上架 GitHub Pages', [('上架分享', '工具　手動上傳：只用瀏覽器'), ('例如 family-quiz', '例如 med-quiz'), ('帳號.github.io/<b>family-quiz</b>', '帳號.github.io/<b>med-quiz</b>')]))

# ── 自己做搶答／問卷（代理人＋上傳之後） ──
A(stepper('自己做：掃 QR 搶答', '工具　桌機版代理人：做一個你自己的搶答', 'mag', '剛剛玩的暖身搶答，請桌機代理人做一個你自己的', [
    ('kh01_lobby.jpg', '主持端：大 QR＋4 位數房號，加入的名字即時出現', '貼上提示詞，請代理人做兩個網頁', '桌機版代理人（Claude、Antigravity）最適合：一次做「主持端」和「手機作答」兩個網頁，再幫你上傳 GitHub。題目換成你的就好。'),
    ('kh02_join.jpg', '學員手機：掃 QR，輸入名字就加入，不用安裝、不用註冊', '學員掃 QR，輸入名字', '要記錄成績就請學員輸入<b>真實姓名</b>；只是暖身就讓他們用暱稱。名字會直接出現在你的網頁上。'),
    ('kh03_phone.jpg', '手機只看到四個色塊，按一下就送出', '開始題目，手機按色塊', '題目、選項、倒數都在大螢幕；手機只負責按。答對又快，分數越高。'),
    ('kh04_reveal.jpg', '公布答案：每個選項幾票、前五名，右下「下載作答（Excel）」', '公布答案，看排行', '每題公布後都看得到前五名。任何時候按「下載作答」，就把目前所有人的作答存下來。'),
    ('kh05_excel.jpg', '下載的檔案用 Excel 打開：時間、題目、名字、作答、對錯、秒數，加上總排名', '一鍵下載，Excel 打開', '不需要後台。檔案是 CSV，Excel、Google 試算表、Numbers 都能開，中文不會亂碼。'),
], P('提示詞・做一個掃 QR 搶答（桌機代理人）', """請幫我做一個像 Kahoot 的即時搶答網頁，兩個檔案：host.html（投影給大家看）、play.html（學員用手機作答）。
1. 主持端產生 4 位數房號和 QR code；學員掃碼、輸入名字加入，大螢幕即時顯示人數和名字
2. 題目寫在 host.html 最上面的陣列：題目、四個選項、正確答案、解析、限時 20 秒
3. 手機只顯示四個色塊按鈕；答對又快分數越高；每題公布答案後顯示前五名，最後顯示總排名
4. 用免費公開的 MQTT 伺服器（wss://broker.emqx.io:8084/mqtt）即時傳訊，不需要後台、不需要登入
5. 主持端有「下載作答」按鈕，輸出 CSV（開頭加 BOM，Excel 開中文不亂碼）：時間、題號、題目、名字、作答、對錯、秒數，最後附總排名
6. 作答紀錄同時存進瀏覽器 localStorage，重新整理不會不見
7. 做好後上傳到 GitHub Pages，給我兩個網址
題目：（貼上你的題目）""")))

A(stepper('自己做：掃 QR 問卷', '工具　桌機版代理人：問卷也一樣', 'green', '同一套改成問卷：不計分、可複選、留言牆，一樣一鍵下載', [
    ('sv01_lobby.jpg', '一樣是 QR＋房號，學員掃碼加入', '同一個提示詞，改成「調查」', '在搶答的提示詞後面加一段（下方），代理人就會把它改成問卷：不計分、不倒數。'),
    ('sv03_phone.jpg', '手機：可複選的題目，選好按送出', '學員手機作答', '單選、可複選、自由填寫都可以。最後一題放「今天最想帶走什麼」，大家的話會出現在留言牆。'),
    ('sv04_reveal.jpg', '主持端：每個選項幾人、總共幾人作答，右下「下載作答（Excel）」', '大螢幕看結果，一鍵下載', '每題結果即時出現。結束前按「下載作答」，每個人的選擇和留言都在檔案裡，一人一列。'),
], P('提示詞・改成問卷（接在搶答提示詞後面）', """請再做一個「問卷模式」：
1. 不計分、不倒數、不顯示排名
2. 題型有三種：單選、可複選（選好按送出）、文字留言（每人最多 3 則，每則 60 字內）
3. 選擇題在大螢幕用長條圖顯示每個選項幾人；留言題變成留言牆，主持人點一下可以拿掉
4. 一樣有「下載作答」：每一筆作答一列，複選用頓號隔開
問卷題目：（貼上你的題目）""")))

A(S('收作答資料：三種做法', '工具　作答要存到哪裡？', 'ink', '要把作答存下來，不一定要架後台',
    """  <div class="cols" style="--n:3">
    <div class="box rule tall" style="--c:var(--green)"><i>①</i><h3>網頁一鍵下載（今天這個）</h3><p>學員輸入名字，答案直接傳到你的主持網頁，按「下載作答」就是一份 Excel 可開的檔案。<b>不用後台、不用帳號。</b></p><p class="say">注意：資料在你主持的那台電腦上。下課前先下載，不要換電腦。</p></div>
    <div class="box rule tall" style="--c:var(--blue)"><i>②</i><h3>Google 表單</h3><p>完全不用寫程式，回覆自動進 Google 試算表，可以限制每人填一次、收 Email。</p><p class="say">適合：簽到、積分課後測驗、滿意度這種要正式留檔的。缺點是沒有即時排行榜的氣氛。</p></div>
    <div class="box rule tall" style="--c:var(--amber)"><i>③</i><h3>Apps Script 寫進試算表</h3><p>網頁每收到一筆，就自動寫進你的 Google 試算表，多台電腦都看得到。</p><p class="say">要部署成網頁應用程式、按授權，設定最多。Firebase、Supabase 這類資料庫更強，但要開帳號、設權限，比 Apps Script 更難。</p></div>
  </div>
  """ + note('amber', '怎麼選', '上課互動、要看即時結果 → <b>①</b>；積分、簽到要正式留檔 → <b>②</b>；需要好幾個人同時看同一份即時資料 → 才用 <b>③</b>。')))

A(S('Webex 線上互動六招', '線上教學　Webex 互動', 'sky', '線上課的互動六招：從最不需要準備的開始',
    '''  <div class="cols six" style="--n:3">
    <div class="box rule" style="--c:var(--mag)"><i>1</i><h3>聊天室打數字</h3><p>選項編號 1、2、3，請大家直接打數字。300 人也能在 10 秒內看到答案分布。</p></div>
    <div class="box rule" style="--c:var(--blue)"><i>2</i><h3>投票</h3><p>Webex 內建投票，事先把題目建好，上課按一下就發出去，結果可以分享給所有人。</p></div>
    <div class="box rule" style="--c:var(--amber)"><i>3</i><h3>舉手與表情</h3><p>「做過的請按舉手」。最輕鬆的互動，適合開場和確認進度。</p></div>
    <div class="box rule" style="--c:var(--green)"><i>4</i><h3>手機掃 QR 一起玩</h3><p>畫面放 QR，學員用手機打開同一個互動網頁，各自作答、各自看到回饋。</p></div>
    <div class="box rule" style="--c:var(--sky)"><i>5</i><h3>聊天室寫一句</h3><p>「請寫一句你會怎麼跟病人說」。講師挑兩三句唸出來，比講十分鐘有效。</p></div>
    <div class="box rule" style="--c:var(--ink)"><i>6</i><h3>分組討論</h3><p>人數少的課可以分組，每組 3–4 人、給一個明確任務與時間。人多時改用第 5 招。</p></div>
  </div>
  ''' + note('sky', '共同原則', '指令只給一個動作、給明確時間（「30 秒」）、一定回應大家的答案。沒有被回應的互動，下一次就沒人理你。')))

A(S('提示詞庫：藥師教學版', '帶回去用　第一堂', 'sky', '提示詞庫：把（ ）換掉就能用',
    '''  <div class="cols" style="--n:2">
    ''' + P('先問我再做', '在開始之前，請先問我 5 個你需要知道的問題（對象、人數、時間、場地或線上、最想讓學員學會的一件事），等我回答完再做。') + '''
    ''' + P('一堂課加上互動', '這是我 30 分鐘的教學大綱（貼上）。請在不增加時間的前提下，加入 3 個互動：開場一題投票、中間一個配對或排序小遊戲、結尾一題回示教提問。每個互動寫指令怎麼說、學員怎麼回答、要花幾秒。') + '''
    ''' + P('一份內容玩四種', '主題（抗凝血劑衛教重點），請依「配對、排序、組合找錯、線索猜謎」四個機制各設計一個 3 分鐘的互動，每個寫：題目、答案、線上（聊天室）怎麼玩、變簡單與變難的方法。答案請標註需核對的地方。') + '''
    ''' + P('互動搶答網頁', '幫我做一個（是非題／四選一）搶答網頁，主題（ ），共 10 題、前易後難，答對顯示一句說明，可分兩隊計分。字要大、繁體中文。題目不寫具體劑量，我會自己核對。') + '''
    ''' + P('影片教學切段提問', '把這支影片（網址）切成 4–6 段，每段寫時間碼、重點、一題可以停下來問學員的問題，最後設計一個 3 分鐘的演練。看不到的寫「影片未提及」。') + '''
    ''' + P('投影片瘦身', '這是我一頁投影片的文字（貼上）。請改成：一句 20 字內的標題（講結論）、最多 3 個重點（每點 15 字內）、一句我口頭要補充的話。刪掉的內容列在最後，讓我決定要不要放到下一頁。') + '''
  </div>'''))

A(S('第一堂測驗', '第一堂　課後測驗　聊天室打答案', 'blue', '第一堂：三題確認帶走了什麼',
    '''  <div class="cols" style="--n:3">
    ''' + quiz('1. 想討論一位病人的用藥問題，下列哪一種做法可以貼給 AI？', ['把藥歷畫面截圖上傳', '改成「70 多歲男性、腎功能不佳」再描述', '只遮住姓名，留下病歷號'], 1, '去識別後的情境描述才可以。截圖和病歷號都能回推到個人。') + '''
    ''' + quiz('2. 有標準答案的內容（指引、仿單），希望 AI 只根據這些資料回答並附出處，最適合用哪一個？', ['NotebookLM', '隨便一個聊天機器人', '搜尋引擎'], 0, 'NotebookLM 只用你上傳的來源回答，每句標出處，點了能跳回原文核對。') + '''
    ''' + quiz('3. 「把吸入器五個步驟打散，請學員排出順序」用的是哪一個機制？', ['配對', '排序', '線索'], 1, '排序。同一份內容也可以改成配對（步驟與目的）或找錯（哪一步做錯了）。') + '''
  </div>'''))

A(f'''<section class="slide cover" data-title="休息 10 分鐘">
  {confetti(2)}
  <div class="cover-main" style="position:relative;align-items:flex-start">
  <div class="eyebrow"><span class="sq"></span>中場休息　10:20–10:30</div>
  <h1 style="font-size:72px"><span class="en">BREAK <b>×</b> 10 MIN</span>休息一下，10:30 見</h1>
  <div class="timer xl" data-sec="600"><b>10:00</b><button class="pill">開始</button><button class="pill" data-r>重設</button></div>
  <p class="lede" style="font-size:22px">回來先做一題投票：<b style="color:var(--ink)">工作上，你覺得誰最難溝通？</b>可以先想一個最近的例子。</p>
  </div>
</section>''')

# ═══════════════ 第二堂 ═══════════════
A(section('第二堂：溝通技巧提升', '第二堂', 'LESSON <b>2</b>', '溝通技巧提升',
          '藥師每天都在溝通：對病人、對家屬、對醫師和護理師、對學生。這一堂不講大道理，給你五把鑰匙和可以直接說出口的句子。',
          '10:30–11:50', [('五把鑰匙', '聽・白話・確認・同理・引導'), ('對話對照', '6 組'), ('演練', '4 次')], 0))

A(S('暖身投票：誰最難溝通', '暖身投票　同一個 QR，手機直接選', 'mag', '工作上，你覺得誰最難溝通？',
    live('hard', '即時投票', '投完請在聊天室補一句「難在哪裡」。等一下的五把鑰匙，會對著大家寫的情況來講。', [
        {'t': '工作上，你覺得誰最難溝通？', 'o': ['病人', '家屬', '醫師', '護理師', '藥局同事', '學生、新人'], 'ok': None}], poll=True)))

RPG = 'https://mattsue1003.github.io/pharm-talk-rpg/'
A('''<section class="slide" data-title="一邊玩一邊學：窗口前的那一句">
  <div class="eyebrow" style="--c:var(--blue)"><span class="sq"></span>互動故事　大家一起選，聊天室打 A、B、C</div>
  <h2>窗口前的那一句：你是藥師小安，你會怎麼說？</h2>
  <div class="cols" style="--n:2;grid-template-columns:minmax(0,7fr) minmax(0,4fr)">
    <a class="work" href="''' + RPG + '''" target="_blank" rel="noopener" style="height:100%"><div class="ph" style="flex:1"><img src="img/ex/pharm-talk-rpg.jpg" alt="藥師溝通互動故事畫面：林先生在領藥窗口生氣" loading="lazy"></div><div class="t">mattsue1003.github.io/pharm-talk-rpg</div></a>
    <div style="display:flex;flex-direction:column;gap:12px;min-width:0">
      ''' + qrcard('pharm-talk-rpg', '掃描自己玩', '開啟互動故事', 'var(--blue)', RPG) + '''
      <ul class="keys" style="--c:var(--blue)">
        <li><i>1</i><span><b>主線六章</b>：生氣的家屬、聽不清楚的阿嬤、不想吃藥、打給醫師、交班</span></li>
        <li><i>2</i><span><b>每個選項</b>：講師停下來，聊天室打 A、B、C，再看建議卡</span></li>
        <li><i>3</i><span><b>四段支線</b>：失智長輩、設界線、帶教、電話衛教</span></li>
      </ul>
    </div>
  </div>
</section>''')

A(S('病人記得多少', '為什麼說了，對方沒聽進去', 'blue', '我們講得很清楚，病人走出藥局還記得多少？',
    '''  <div class="cols" style="--n:2;grid-template-columns:minmax(0,5fr) minmax(0,6fr)">
    <div class="box bigstat">
      <div><b>40–80%</b><span>醫療人員當面說的資訊，病人很快就忘記</span></div>
      <div><b>近一半</b><span>病人記得的內容裡，有將近一半是記錯的</span></div>
      <small class="muted">Kessels RPC. Patients' memory for medical information. J R Soc Med 2003;96:219–222.</small>
    </div>
    <div style="display:flex;flex-direction:column;gap:14px;min-width:0">
      <div class="ladder">
        <div style="--c:var(--blue)"><i>1</i><span><b>聽到</b><small>環境吵、聽力不好、講太快、正在擔心別的事</small></span></div>
        <div style="--c:var(--amber)"><i>2</i><span><b>聽懂</b><small>術語、縮寫、一次講太多</small></span></div>
        <div style="--c:var(--mag)"><i>3</i><span><b>記得</b><small>沒有重點順序、沒有寫下來、沒有請他說一次</small></span></div>
        <div style="--c:var(--green)" class="mid"><i>4</i><span><b>做到</b><small>不覺得需要、怕副作用、生活配合不了</small></span></div>
      </div>
      ''' + note('blue', '溝通的目標', '我們常停在「我講完了」。溝通的終點是第 4 層：他回家真的做到。每往上一層，都需要不同的方法。') + '''
    </div>
  </div>'''))

A(S('迷思：溝通 93% 靠非語言？', '一個常見的迷思　聊天室打 1 或 2', 'amber', '「溝通 55% 靠表情、38% 靠語氣、只有 7% 靠內容」，對嗎？',
    '''  <div class="cols" style="--n:2;grid-template-columns:minmax(0,5fr) minmax(0,6fr)">
    ''' + quiz('你覺得這句話可以用在用藥指導嗎？', ['1　可以，所以態度比內容重要', '2　不行，這個數字被用錯地方了'], 1,
               '這組數字來自 Mehrabian 1967 年的實驗，情境是「說的話和語氣、表情互相矛盾時，聽的人相信哪一個」，談的是好惡與情緒。研究者本人也說過，不能套用到一般的訊息傳遞。') + '''
    <div style="display:flex;flex-direction:column;gap:14px;min-width:0">
      <div class="box rule row" style="--c:var(--amber)"><i>1</i><div><h3>內容與態度都要</h3><p>內容錯了，態度再好也沒用；態度不對，內容再正確，病人也聽不進去。</p></div></div>
      <div class="box rule row" style="--c:var(--blue)"><i>2</i><div><h3>不一致時，對方信態度</h3><p>嘴巴說「有問題再問我」，眼睛看著螢幕、手在拿下一張處方。病人收到的是「不要問」。</p></div></div>
      <div class="box rule row" style="--c:var(--green)"><i>3</i><div><h3>數字要回頭看出處</h3><p>培訓課常引用的數字，不一定是原本研究的意思。這也是藥師最擅長的事。</p></div></div>
    </div>
  </div>'''))

A(S('五把鑰匙', '第二堂的地圖', 'blue', '五把鑰匙：對病人、對團隊都用得上',
    '''  <div class="types7">
    <a class="t7" href="#@鑰匙① 聽：先讓他講完" style="--c:var(--blue)"><i>1</i><b>聽</b><small>先問一句開放的問題，讓他講完，再開始說明。</small><span class="tag">開場問句</span></a>
    <a class="t7" href="#@鑰匙② 白話：一次三件事" style="--c:var(--amber)"><i>2</i><b>白話</b><small>把術語換成生活的話，一次最多講三件事。</small><span class="tag">術語翻譯</span></a>
    <a class="t7" href="#@鑰匙③ 確認：回示教" style="--c:var(--green)"><i>3</i><b>確認</b><small>請他用自己的話說一次，確認的是我有沒有講清楚。</small><span class="tag">回示教 Teach-back</span></a>
    <a class="t7" href="#@鑰匙④ 同理：NURSE" style="--c:var(--mag)"><i>4</i><b>同理</b><small>先接住情緒，再處理事情。</small><span class="tag">NURSE</span></a>
    <a class="t7" href="#@鑰匙⑤ 引導：動機式晤談" style="--c:var(--sky)"><i>5</i><b>引導</b><small>不勸、不嚇，讓他自己說出想改變的理由。</small><span class="tag">動機式晤談 OARS</span></a>
  </div>
  ''' + note('blue', '怎麼用', '前三把處理「聽懂、記得」，後兩把處理「願意做」。忙的時候至少用第 3 把：請他說一次，30 秒就能做。')))

A(S('鑰匙① 聽：先讓他講完', '鑰匙①　聽', 'blue', '先聽 30 秒：你會知道接下來該講哪一句',
    '''  <div class="vs">
    <div class="bad"><h3>✗ 直接開始講</h3>
      <p class="bub me"><small>藥師</small>王先生，這是降血壓的藥，一天一次早上吃，可能會頭暈，起來要慢一點…</p>
      <p class="bub pt"><small>病人</small>（點頭）好。</p>
      <p class="why">病人其實已經吃三年了。他今天想問的是「最近腳會腫」，但沒有機會開口。</p></div>
    <div class="good"><h3>✓ 先問一句</h3>
      <p class="bub me"><small>藥師</small>王先生，這幾種藥您之前吃過嗎？吃的時候有沒有什麼不舒服，或想問的？</p>
      <p class="bub pt"><small>病人</small>吃很久了啦，只是最近腳會腫，不知道有沒有關係。</p>
      <p class="why">30 秒就找到今天真正要處理的事，省下重講一遍的時間。</p></div>
  </div>
  <div class="cols" style="--n:3;flex:none;max-height:none">
    ''' + note('blue', '停', '手上的事停一下，身體轉向他。') + note('amber', '看', '看著他，不看螢幕。戴口罩時眼神更重要。') + note('green', '應', '用他的話回一句：「所以是最近腳會腫」。') + '''
  </div>'''))

A(S('鑰匙② 白話：一次三件事', '鑰匙②　白話　先在心裡翻譯，再點開看', 'amber', '把我們習慣的說法，換成病人聽得懂的話',
    '''  <div class="flips" style="--n:3;--mh:430px">
    ''' + flip('「這個藥要空腹吃」', '「吃飯<b>前一小時</b>，或吃完飯<b>兩小時後</b>再吃。」<br><small>「空腹」每個人理解不同，給時間最清楚。實際間隔依藥品而定。</small>', 'amber') + '''
    ''' + flip('「有副作用要回診」', '「如果出現<b>（具體症狀）</b>，先停藥，<b>當天</b>打這支電話或回來找我們。」<br><small>講出看得到的症狀、該做的動作、時間。</small>', 'mag') + '''
    ''' + flip('「這是 PRN 的藥」', '「這包是<b>痛的時候才吃</b>，不痛不用吃。兩次之間至少隔<b>（幾）小時</b>。」', 'blue') + '''
    ''' + flip('「要注意交互作用」', '「這個藥<b>不要跟（某樣東西）一起吃</b>。去別的地方看病或買藥，記得把藥袋給對方看。」', 'green') + '''
    ''' + flip('「請遵照醫囑服用」', '「<b>每天早上吃一顆</b>。就算覺得好了，也要吃到<b>回診那天</b>，不要自己停。」', 'sky') + '''
    ''' + flip('「這個藥要長期控制」', '「這個藥不是吃了馬上有感覺，是<b>每天保養</b>用的。沒有不舒服也要吃，才不會突然出狀況。」', 'ink') + '''
  </div>
  ''' + note('amber', '三個原則', '<b>一次最多三件事</b>，最重要的先講。<b>用數字和時間</b>取代「適量、定時、偶爾」。<b>指著藥袋講</b>，眼睛和耳朵一起收。')))

A(S('鑰匙③ 確認：回示教', '鑰匙③　確認　回示教 Teach-back', 'green', '「這樣聽得懂嗎？」得到的答案永遠是「懂」',
    '''  <div class="vs">
    <div class="bad"><h3>✗ 問他懂不懂</h3>
      <p class="bub me"><small>藥師</small>這樣聽得懂嗎？有沒有問題？</p>
      <p class="bub pt"><small>病人</small>懂、懂，沒有問題。</p>
      <p class="why">是非題只能回答「懂」。不懂的人不好意思說，也不知道自己哪裡不懂。</p></div>
    <div class="good"><h3>✓ 請他說一次，責任放在自己身上</h3>
      <p class="bub me"><small>藥師</small>我剛剛講得比較快，怕有漏掉。您回家之後，這個藥打算怎麼吃？說給我聽聽看。</p>
      <p class="bub pt"><small>病人</small>早上吃一顆…晚上那個是…痛才吃？</p>
      <p class="why">馬上知道哪裡要補講。只補他說錯的那一句，再請他說一次。</p></div>
  </div>
  <div class="cols" style="--n:3;flex:none;max-height:none">
    ''' + note('green', '講一小段就確認', '講兩三句，停一下確認，再往下。不要整段講完才問。') + note('blue', '問、說、再問', '先問他已經知道什麼，補他不知道的，再問他聽到什麼。') + note('amber', '操作型的請他做一次', '吸入器、胰島素筆、眼藥水：請他做給你看。') + '''
  </div>
  <p class="src">Agency for Healthcare Research and Quality. Health Literacy Universal Precautions Toolkit, Tool 5: Use the Teach-Back Method.</p>'''))

A(S('演練：寫一句回示教', '演練①　聊天室寫一句　60 秒', 'green', '換你寫：不讓病人覺得被考試的回示教問句',
    '''  <div class="cols" style="--n:2;grid-template-columns:minmax(0,6fr) minmax(0,5fr)">
    <div class="box" style="display:flex;flex-direction:column;justify-content:space-evenly;gap:14px">
      <h3 style="font-size:24px">情境</h3>
      <p style="font-size:22px;line-height:1.6">72 歲的陳阿嬤第一次領骨質疏鬆的口服藥，<b>一週吃一次</b>。你剛說明完：早上起床空腹、配一大杯白開水、吃完半小時內不要躺下。</p>
      <p style="font-size:22px;line-height:1.6;font-weight:900">請在聊天室寫一句：你會怎麼請阿嬤說一次？</p>
      <div class="timer" data-sec="60"><b>1:00</b><button class="pill">開始</button><button class="pill" data-r>重設</button></div>
    </div>
    <div class="flips" style="--n:1;--mh:none;max-height:none">
      ''' + flip('參考說法 A', '「阿嬤，這個藥比較特別，我怕我沒講清楚。您下次要吃的那天早上，會怎麼做？從起床開始說給我聽。」', 'green', '點一下看') + '''
      ''' + flip('參考說法 B', '「回去如果女兒問您這個藥怎麼吃，您會怎麼跟她說？」', 'blue', '點一下看') + '''
      ''' + flip('要避開的說法', '「我剛剛講的，您重複一次給我聽。」聽起來像考試，阿嬤答不出來會很難堪。', 'mag', '點一下看') + '''
    </div>
  </div>'''))

A(video('看影片①：藥師交付藥品', '看影片學　回示教與白話　35 秒', 'green', '看一段 35 秒：這位藥師做到了哪幾把鑰匙？', 'cv7Bvy1AblY', '0:35', 'YouTube：秋湘〈藥師給藥正確態度〉', '如果是你，交付這包藥的第一句話會說什麼？', ['她有沒有先確認病人是誰、知道多少？', '哪一句是白話，哪一句還是術語？', '最後有沒有請病人自己說一次怎麼吃？'], '打一個數字：你覺得她做到了幾把鑰匙？再補一句你會多做什麼。', take=['先確認是誰、已經知道多少，再開始講。', '只講最重要的一件事，用白話，不用術語。', '最後請病人說一次怎麼吃：回示教。']))

A(video('看影片②：社區藥局的回示教', '看影片學　回示教 Teach-back　約 3 分鐘', 'green', '社區藥局實景：藥師怎麼請病人「說一次給我聽」', 'EtXGv-U-5D8', '3:18', 'YouTube：CDHN〈Health Literacy in Community Pharmacy – The Teach Back Method〉', '「這樣聽得懂嗎？」之外，你還聽過哪一種確認的問法？', ['藥師用哪一句話請病人說一次？', '責任放在誰身上：是「你懂了嗎」還是「我有沒有講清楚」？', '病人說錯的地方，藥師怎麼補？'], '把藥師那句回示教問句，改成你平常會說的中文，寫一句。', lang='英文對話，下方有中文字幕', take=['回示教是確認「我有沒有講清楚」，不是考病人。', '問法：「回家要怎麼吃，說給我聽聽看？」', '說錯了就再講一次、再確認，直到說對。']))

A(S('鑰匙④ 同理：NURSE', '鑰匙④　同理　NURSE 五句話', 'mag', '情緒沒有被接住，後面講什麼都進不去',
    '''  <div class="nurse">
    <div style="--c:var(--mag)"><i>N</i><b>說出情緒</b><small>Naming</small><p>「等這麼久，真的會很火大。」</p></div>
    <div style="--c:var(--amber)"><i>U</i><b>表示理解</b><small>Understanding</small><p>「藥一下子變這麼多種，會擔心是正常的。」</p></div>
    <div style="--c:var(--blue)"><i>R</i><b>肯定對方</b><small>Respecting</small><p>「您每天幫媽媽排藥，真的很用心。」</p></div>
    <div style="--c:var(--green)"><i>S</i><b>表示支持</b><small>Supporting</small><p>「我們一種一種看，我陪您弄清楚。」</p></div>
    <div style="--c:var(--sky)"><i>E</i><b>多問一點</b><small>Exploring</small><p>「您最擔心的是哪一個部分？」</p></div>
  </div>
  ''' + note('mag', '怎麼用', '不用五句都說。聽到情緒時，先挑一句說出口，停兩秒，再處理事情。最常用的是 N 和 E：說出情緒，再問他最擔心什麼。') + '''
  <p class="src">NURSE statements：Back AL, Arnold RM, Tulsky JA. Mastering Communication with Seriously Ill Patients. Cambridge University Press, 2009.</p>'''))

A(S('情境：等很久、很生氣的病人', '對話對照　生氣的病人', 'mag', '「我等了四十分鐘！你們到底在幹嘛！」',
    '''  <div class="vs">
    <div class="bad"><h3>✗ 先解釋</h3>
      <p class="bub me"><small>藥師</small>先生，今天病人真的很多，我們都是照號碼來，每個人都在等。</p>
      <p class="bub pt"><small>病人</small>所以是我的錯嗎？！</p>
      <p class="why">解釋的內容都是真的，但他聽到的是「你不應該生氣」。</p></div>
    <div class="good"><h3>✓ 先接情緒，再給能做的事</h3>
      <p class="bub me"><small>藥師</small>等了四十分鐘，真的很久，換作是我也會生氣，不好意思。我現在馬上幫您看進度。</p>
      <p class="bub me"><small>藥師</small>您的藥有一項需要再跟醫師確認，大概還要五分鐘。您要在這裡等，還是我好了叫您？</p>
      <p class="why">說出情緒 → 具體道歉 → 說明現在能做什麼 → 給他一個選擇。</p></div>
  </div>
  ''' + note('amber', '保護自己也很重要', '同理是接住情緒，不是接受辱罵或威脅。對方出現人身攻擊、推擠、威脅時，依院內暴力事件處理流程，離開現場、通知主管與警衛。')))

A(S('鑰匙⑤ 引導：動機式晤談', '鑰匙⑤　引導　動機式晤談 OARS', 'sky', '病人不吃藥，越勸越不吃：換一個方法',
    '''  <div class="cols" style="--n:2;grid-template-columns:minmax(0,5fr) minmax(0,6fr)">
    <div class="nurse col" >
      <div style="--c:var(--blue)"><i>O</i><b>開放式問句</b><p>「您對吃這個藥，是怎麼想的？」</p></div>
      <div style="--c:var(--green)"><i>A</i><b>肯定</b><p>「您會擔心傷腎，表示您很在意自己的身體。」</p></div>
      <div style="--c:var(--amber)"><i>R</i><b>回映</b><p>「一方面怕血壓高出事，一方面又怕藥吃多了傷身。」</p></div>
      <div style="--c:var(--mag)"><i>S</i><b>摘要</b><p>「所以您最希望的是藥越少越好，但也不想中風。」</p></div>
    </div>
    <div class="box scalebox">
      <h3 style="font-size:22px">改變量尺：拉拉看</h3>
      <p style="font-size:19px">「如果 0 分是完全不想吃、10 分是一定會每天吃，您現在大概幾分？」</p>
      <div class="scale" data-scale><input type="range" min="0" max="10" value="4" aria-label="改變量尺 0 到 10 分"><output>4</output></div>
      <p class="ask" data-ask></p>
      <p class="muted" style="font-size:16px">重點在下一句：問他「為什麼不是更低」，他會自己說出想吃藥的理由。問「為什麼不是 10 分」，他只會說出更多不吃的理由。</p>
    </div>
  </div>
  <p class="src">Miller WR, Rollnick S. Motivational Interviewing: Helping People Change. Guilford Press.</p>'''))

A(S('對話對照：勸說與引導', '對話對照　不想吃降血壓藥的林伯伯', 'sky', '「吃西藥會洗腎，我血壓不高的時候就不吃。」',
    '''  <div class="vs">
    <div class="bad"><h3>✗ 糾正與嚇</h3>
      <p class="bub me"><small>藥師</small>伯伯，那是錯的觀念。血壓藥不會讓你洗腎，你不吃才會中風、才會洗腎。</p>
      <p class="bub pt"><small>病人</small>我隔壁就是吃藥吃到洗腎的啦。（把藥袋收起來）</p>
      <p class="why">我們越用力推，他越用力擋。他開始替「不吃藥」找理由。</p></div>
    <div class="good"><h3>✓ 回映，再徵求同意給資訊</h3>
      <p class="bub me"><small>藥師</small>您很怕腎臟壞掉，所以才想說能少吃就少吃。</p>
      <p class="bub pt"><small>病人</small>對啊，我就怕洗腎。</p>
      <p class="bub me"><small>藥師</small>我這邊有一些關於血壓和腎臟的資料，您想聽聽看嗎？…聽完之後，您覺得呢？</p>
      <p class="why">先站到他那一邊，他才聽得進去。資訊要給，但先問他要不要聽。</p></div>
  </div>
  ''' + note('sky', '三個字提醒自己', '<b>不勸</b>：不急著糾正。<b>不嚇</b>：恐嚇只有短期效果。<b>先問</b>：「我可以分享一個資訊嗎？」得到同意再說。')))

A(video('看影片③：晤談中常見的陷阱', '看影片學　動機式晤談　約 3 分鐘', 'sky', '先看錯的：這些晤談陷阱，你中了幾個？', 'BdTbntg-nyY', '2:58', 'YouTube：陳偉任醫師〈會談中常見的陷阱：晤談過程中的路障〉', '勸病人按時吃藥時，你最常用的是提醒、解釋，還是警告？', ['一問一答：誰講得多，助人者還是個案？', '掌控與專家陷阱：個案的表情和回應有什麼變化？', '哪一個陷阱最像櫃台前的自己？'], '打出你最常掉進去的一個陷阱名稱。', take=['提醒、說教、警告，會讓病人更抗拒。', '一問一答、急著給答案，就是掉進專家陷阱。', '少說服、多提問，讓病人講得比你多。']))

A(video('看影片④：動機式晤談示範', '看影片學　動機式晤談 OARS　看前 3 分鐘', 'sky', '再看對的：開放式問句、肯定、回映，實際聽起來是這樣', 'lgs8vzQUazc', '4:48', 'YouTube：Stanford Center for Health Education〈Motivational Interviewing in Action: Role Play〉', '如果不能勸、不能嚇，你還剩下哪些話可以說？', ['她的第一個問題是開放式還是是非題？', '對方抗拒時，她是反駁還是回映？', '改變的理由是誰說出來的？'], '寫下一句你聽到、覺得可以直接拿來用的話。', lang='英文對話，下方有中文字幕', take=['OARS：開放式問句、肯定、回映、摘要。', '對方抗拒時先回映，不急著反駁。', '改變的理由，要由病人自己說出口。']))

# ── 非暴力溝通 ──
A(video('看影片⑦：非暴力溝通四步驟', '看影片學　非暴力溝通 NVC　4 分鐘', 'green', '老師遇到學生遲到：豺狼說法 vs 長頸鹿說法', 'VF-tiNCK1SE', '3:40', 'YouTube：Sprouts 中文〈非暴力溝通〉（CC 授權）', '', ['老傑老師和新傑老師，第一句話差在哪裡？', '新傑老師說出了哪一個「感受」和「需要」？', '他最後提出的請求，具體嗎？'], '打一句你最常聽到的「豺狼話」。', take=['四步驟：觀察（不評價）→ 感受 → 需要 → 請求。', '觀察講事實：「遲到 20 分鐘」，不是「你又遲到、你不尊重我」。', '請求要具體、可以做到，而且對方可以說不。']))

A(S('非暴力溝通：一句話公式', '非暴力溝通　長頸鹿說法', 'green', '把指責換成四段話：觀察、感受、需要、請求',
    '''  <div class="nurse" style="--n:4;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;flex:1">
      <div style="--c:var(--blue)"><i>觀</i><b>觀察</b><p>「這週三次交班單，<br>過敏欄是空白的。」</p><small>講看得到的事實，不加形容詞</small></div>
      <div style="--c:var(--amber)"><i>感</i><b>感受</b><p>「我有點擔心，<br>也有點緊張。」</p><small>講自己的感受，不是「我覺得你很隨便」</small></div>
      <div style="--c:var(--green)"><i>需</i><b>需要</b><p>「因為我需要確定<br>病人用藥安全。」</p><small>說出背後在乎的事</small></div>
      <div style="--c:var(--mag)"><i>請</i><b>請求</b><p>「下班前可以一起<br>花一分鐘核對嗎？」</p><small>具體、做得到、對方可以說不</small></div>
  </div>
  ''' + note('green', '公式', '<b>當我看到</b>（觀察），<b>我覺得</b>（感受），<b>因為我需要</b>（需要），<b>你願意</b>（請求）<b>嗎？</b>　一開始可以照念，熟了就說成自己的話。') + '''
  <p class="src">Rosenberg MB. Nonviolent Communication: A Language of Life. 3rd ed. PuddleDancer Press; 2015.</p>'''))

A(S('非暴力溝通：職場示範', '對話對照　職場　交班漏了過敏史', 'green', '同事交班又漏寫過敏史，你會怎麼開口？',
    '''  <div class="vs">
    <div class="bad"><h3>✗ 豺狼說法：指責</h3>
      <p class="bub me"><small>藥師</small>你怎麼又沒寫過敏史？每次都要我幫你收尾，很危險耶。</p>
      <p class="bub pt"><small>同事</small>我也很忙啊，你自己不會看病歷喔？</p>
      <p class="why">「又」「每次」是評價。對方聽到被攻擊，就忙著防衛，問題沒解決。</p></div>
    <div class="good"><h3>✓ 長頸鹿說法：四步驟</h3>
      <p class="bub me"><small>藥師</small>這週有三張交班單，過敏欄是空白的。我有點擔心，因為我需要確定病人用藥安全。下班前我們可以一起花一分鐘核對過敏欄嗎？</p>
      <p class="bub pt"><small>同事</small>啊，我以為系統會自動帶。好，我們一起看。</p>
      <p class="why">講事實、說擔心、說在乎什麼，最後給一個做得到的請求。</p></div>
  </div>
  ''' + note('amber', '對主管也適用', '「這個月有四天加班超過兩小時（觀察），我很疲累（感受），我需要能穩定休息，才不會出錯（需要）。下週的排班，可以和您討論嗎？（請求）」')))

A(S('非暴力溝通：師生帶教示範', '對話對照　帶教　實習生又遲到', 'green', '實習生第三次遲到，帶教藥師怎麼說？',
    '''  <div class="vs">
    <div class="bad"><h3>✗ 豺狼說法：貼標籤</h3>
      <p class="bub me"><small>帶教藥師</small>你又遲到，態度這麼差，以後怎麼當藥師？今天的報告加倍。</p>
      <p class="bub pt"><small>實習生</small>（低頭）……對不起。</p>
      <p class="why">懲罰換來的是害怕和隱瞞，不是改變。他也不敢說出遲到的原因。</p></div>
    <div class="good"><h3>✓ 長頸鹿說法：四步驟，再聽他說</h3>
      <p class="bub me"><small>帶教藥師</small>這兩週你有三天八點十分才到。我有點擔心，因為早上交班是你學最多的時候，我需要你能完整參與。發生什麼事了嗎？</p>
      <p class="bub pt"><small>實習生</small>我住比較遠，公車常常誤點。</p>
      <p class="bub me"><small>帶教藥師</small>原來如此。那下週開始提早一班車，到了傳個訊息給我，可以嗎？</p>
      <p class="why">先觀察、說需要，再<b>問原因</b>，最後一起定出具體的請求。</p></div>
  </div>
  ''' + note('green', '帶教小提醒', '學生做得好也用四步驟：「你剛剛請阿嬤說一次怎麼吃（觀察），我很開心（感受），這就是我希望你學會的（需要）。」具體的肯定，比「很棒」更有用。')))

A(S('動機式晤談：四個任務與給資訊三步驟', '鑰匙⑤　引導　動機式晤談 Motivational Interviewing', 'sky', '動機式晤談：讓他說出自己想改變的理由',
    '''  <div class="cols" style="--n:2;grid-template-columns:minmax(0,6fr) minmax(0,5fr)">
    <div style="display:flex;flex-direction:column;gap:10px;min-width:0">
      <div class="box rule row" style="--c:var(--blue)"><i>1</i><div><h3>投入：先建立關係</h3><p>「最近吃藥這件事，最讓您困擾的是什麼？」</p></div></div>
      <div class="box rule row" style="--c:var(--green)"><i>2</i><div><h3>聚焦：一起選一個方向</h3><p>「今天有幾件事可以談，您想先從哪一件開始？」</p></div></div>
      <div class="box rule row" style="--c:var(--amber)"><i>3</i><div><h3>喚起：引出他自己的理由</h3><p>「如果血壓穩定了，您的生活會有什麼不一樣？」</p></div></div>
      <div class="box rule row" style="--c:var(--mag)"><i>4</i><div><h3>規劃：訂一個做得到的下一步</h3><p>「您覺得第一步可以從哪裡開始？」</p></div></div>
      ''' + note('sky', '四種態度', '<b>夥伴</b>：一起想，不替他想。<b>接納</b>：要不要做由他決定。<b>慈悲</b>：在意他過得好不好。<b>賦能</b>：答案多半在他身上。') + '''
    </div>
    <div style="display:flex;flex-direction:column;gap:12px;min-width:0">
      <div class="box" style="gap:8px"><h3 style="font-size:22px">藥師一定要給資訊：用「問、給、問」</h3>
        <ul class="keys" style="--c:var(--sky)">
          <li><i>問</i><span><b>先問他知道什麼</b>：「關於這顆血壓藥，您已經知道哪些？」</span></li>
          <li><i>給</i><span><b>得到同意再給</b>：「我可以補充一個重點嗎？」簡短、中性、不下命令。</span></li>
          <li><i>問</i><span><b>再問他的想法</b>：「聽完之後，您覺得哪個做法比較適合您？」</span></li>
        </ul></div>
      ''' + tl('motivational-interviewing', '動機式晤談實務指南', '我整理的完整教案：核心技巧、改變語言、各職類對話示範、練習題、影片與研究證據、口袋卡。', 'https://mattsue1003.github.io/motivational-interviewing/', 'sky', '開啟教案', big=True) + '''
    </div>
  </div>
  <p class="src">Miller WR, Rollnick S. Motivational Interviewing: Helping People Change and Grow. 4th ed. Guilford Press; 2023.</p>'''))

A(S('高齡與聽力不好的病人', '特別情境　高齡、聽力不好', 'green', '阿公聽不清楚：不要喊，換個方式講',
    '''  <div class="cols six" style="--n:3">
    <div class="box rule" style="--c:var(--green)"><i>1</i><h3>面對面，讓他看到嘴型</h3><p>走到他前面再開口。隔著櫃台玻璃和口罩，他只收到一半的訊息。</p></div>
    <div class="box rule" style="--c:var(--blue)"><i>2</i><h3>放慢、壓低，不要拉高</h3><p>年紀大通常先聽不到高音。喊得越尖越聽不到，聲音放低、一句一句說。</p></div>
    <div class="box rule" style="--c:var(--amber)"><i>3</i><h3>一次一件事</h3><p>一句話只放一個指令，講完停一下，等他點頭或回應，再講下一句。</p></div>
    <div class="box rule" style="--c:var(--mag)"><i>4</i><h3>寫下來、圈起來</h3><p>在藥袋上用粗筆寫大字、圈出時間。回家之後，藥袋就是你的替身。</p></div>
    <div class="box rule" style="--c:var(--sky)"><i>5</i><h3>先確認眼鏡和助聽器</h3><p>「阿公，您的助聽器今天有戴嗎？」少了這一句，後面都白講。</p></div>
    <div class="box rule" style="--c:var(--ink)"><i>6</i><h3>對他說，不是只對家屬說</h3><p>家屬在旁邊也先看著長輩講。他是吃藥的人，被跳過會不想配合。</p></div>
  </div>
  ''' + note('green', '職能治療師的做法', '吃藥是一項「日常活動」：看得到藥袋的字嗎？打得開瓶蓋嗎？記得住時間嗎？問一句「在家都是誰幫您排藥、怎麼排？」常常就找到問題。')))

A(S('失智者與家屬', '特別情境　失智者與家屬', 'green', '失智的長輩不吃藥：三個原則，先不爭對錯',
    '''  <div class="cols" style="--n:2;grid-template-columns:minmax(0,7fr) minmax(0,3fr)">
    <div style="display:flex;flex-direction:column;gap:14px;min-width:0">
      <div class="box rule row" style="--c:var(--mag)"><i>1</i><div><h3>不爭辯、不糾正</h3><p>「我已經吃過了！」不回「你明明沒吃」。改成「好，那我們配這杯水，把這顆也一起吃。」</p></div></div>
      <div class="box rule row" style="--c:var(--blue)"><i>2</i><div><h3>一次一個動作，東西拿到眼前</h3><p>不說「把早上的藥吃一吃」。把一顆藥和水杯放到手上，說「來，喝水」。</p></div></div>
      <div class="box rule row" style="--c:var(--green)"><i>3</i><div><h3>先接情緒，換個時間再試</h3><p>他生氣、害怕時先停。過十分鐘、換個人、換個說法再來一次，常常就願意了。</p></div></div>
      ''' + note('amber', '對家屬多問一句', '「在家餵藥最困難的是什麼？」磨粉、劑型、次數、時間能不能簡化，是藥師最能幫上忙的地方，可以和醫師討論。') + '''
    </div>
    <div style="display:flex;flex-direction:column;gap:12px;min-width:0;justify-content:center">
      ''' + qrcard('dementia-talk', '失智溝通紙偶劇場<br>29 個情境對話動畫', '開啟網站', 'var(--green)') + '''
      <p class="muted" style="font-size:15px;text-align:center">不肯吃藥、重複問、說東西被偷…每個情境都有「這樣說會卡住／這樣說比較順」的對照，可以給家屬看。</p>
    </div>
  </div>'''))

A(video('看影片⑧：失智長輩懷疑被偷錢', '看影片學　失智溝通「你、我、我們」', 'green', '婆婆一口咬定傭人偷錢：家人怎麼把話接住？', 'qQ9CZZ1WYAQ', '3:43', 'YouTube：賽馬會耆智園〈個案一：多疑〉', '', ['前半段吵架時，大家怎麼回應婆婆？', '家人的第一句話，是講道理還是講情緒？', '最後怎麼讓婆婆「放心」？'], '哪一句話讓婆婆的氣消了？', lang='粵語，下方有中文字幕', take=['你：先說出她的情緒——「您好像很生氣」，再請她說說發生什麼事。', '我：「換作是我，我也會很生氣」「看到您生氣，我心裡很難過」。', '我們：不爭對錯，「我陪您一起找」，再給一個讓她安心的做法（有鎖的櫃子）。']))

A(S('溝通「你、我、我們」三步', '失智溝通　你、我、我們　不爭對錯，先接情緒', 'green', '不跟長輩爭誰對誰錯，用三句話把情緒接住',
    '''  <div class="nurse" style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;flex:1">
      <div style="--c:var(--blue)"><i>你</i><b>覺察你的情緒</b><p>「您好像很生氣。<br>發生什麼事了？」</p><small>說出他的感受，請他說說看。先不解釋、不糾正。</small></div>
      <div style="--c:var(--amber)"><i>我</i><b>換作是我也會</b><p>「換作是我，<br>我也會很生氣。」</p><small>站到他那一邊，再說出自己的心情：「看到您這樣，我很難過。」</small></div>
      <div style="--c:var(--green)"><i>們</i><b>我希望你好，我們一起</b><p>「我希望您安心，<br>我們一起來找。」</p><small>一起做一件事，最後給一個讓他放心的安排。</small></div>
  </div>
  <div class="vs" style="flex:none">
    <div class="good" style="grid-column:1/-1"><h3>✓ 用在藥局：阿嬤說「你們少給我藥！」</h3>
      <p class="bub me"><small>藥師</small>阿嬤，您覺得藥少了，很著急對不對？（你）換作是我，回家發現藥不夠，也會很緊張。（我）我希望您每一顆都吃得對，我們一起把藥袋打開數一數，好嗎？（我們）</p></div>
  </div>'''))

A(S('跨團隊：SBAR 疑義照會', '跨團隊　疑義照會　先排順序', 'ink', '打給醫師之前，先把四句話排好',
    '''  <div class="sortg" data-sort>
    <div class="pool">
      <button data-n="3"><b>評估</b>　依目前的腎功能，這個劑量可能偏高。</button>
      <button data-n="1"><b>現況</b>　醫師您好，我是藥師○○，想跟您確認 5A 病房 12 床的一筆抗生素醫囑。</button>
      <button data-n="4"><b>建議</b>　建議調整為（劑量與頻次），請問您的想法？</button>
      <button data-n="2"><b>背景</b>　病人 78 歲，今天的腎功能數值比入院時下降。</button>
    </div>
    <ol class="slots"><li class="ph">點左邊的句子，排出打電話的順序</li></ol>
  </div>
  <div class="cols" style="--n:4;flex:none;max-height:none">
    ''' + note('mag', 'S 現況', '我是誰、哪一位病人、什麼事。') + note('amber', 'B 背景', '只講跟這件事有關的資料。') + note('blue', 'A 評估', '我看到的問題是什麼。') + note('green', 'R 建議', '我建議怎麼做，再問對方的想法。') + '''
  </div>
  <p class="src">SBAR：Institute for Healthcare Improvement. SBAR Tool: Situation-Background-Assessment-Recommendation.</p>'''))

A(S('被打斷或被拒絕時：CUS', '跨團隊　意見沒有被聽到的時候', 'ink', '講了一次沒被聽到：用三句話逐步加重',
    '''  <div class="cols" style="--n:3">
    <div class="box rule tall" style="--c:var(--amber)"><i>C</i><h3>我擔心</h3><p>I am <b>C</b>oncerned.</p><p class="say">「醫師，這個劑量我有點擔心。」</p></div>
    <div class="box rule tall" style="--c:var(--mag)"><i>U</i><h3>我覺得不妥</h3><p>I am <b>U</b>ncomfortable.</p><p class="say">「以他現在的腎功能，我覺得這樣給不太妥當。」</p></div>
    <div class="box rule tall" style="--c:var(--ink)"><i>S</i><h3>這是安全問題</h3><p>This is a <b>S</b>afety issue.</p><p class="say">「這是病人安全的問題，我需要跟您確認之後才能發藥。」</p></div>
  </div>
  <div class="cols" style="--n:2;flex:none;max-height:none">
    ''' + note('blue', '說兩次', '第一次沒有得到回應，就再清楚說一次。兩次都沒有結果，依院內流程往上報告，不要自己吞下來。') + note('green', '對事、給選項', '講看到的數據，不評論對方。帶著建議方案去，對方比較容易說好。') + '''
  </div>
  <p class="src">CUS、Two-Challenge Rule：Agency for Healthcare Research and Quality. TeamSTEPPS.</p>'''))

A(S('帶教回饋：一分鐘教學法', '帶教　實習生與新進藥師', 'blue', '帶學生沒時間：一分鐘，五個步驟',
    '''  <div class="nurse">
    <div style="--c:var(--blue)"><i>1</i><b>請他先下判斷</b><p>「這張處方，你覺得有什麼問題？」</p></div>
    <div style="--c:var(--sky)"><i>2</i><b>問他的依據</b><p>「你是看到什麼，才這樣想？」</p></div>
    <div style="--c:var(--amber)"><i>3</i><b>教一個通則</b><p>「遇到腎功能變差的病人，先看這幾類藥。」</p></div>
    <div style="--c:var(--green)"><i>4</i><b>說出他做對的</b><p>「你有主動去查檢驗值，這一步很關鍵。」</p></div>
    <div style="--c:var(--mag)"><i>5</i><b>修正一個地方</b><p>「下次先確認病人的體重，再算劑量。」</p></div>
  </div>
  ''' + note('blue', '為什麼有效', '先讓他說，你才知道他卡在哪裡。稱讚要具體到「哪一個動作」，修正一次只給一個。五步驟走完不到兩分鐘，在櫃台旁邊就能做。') + '''
  <p class="src">Neher JO, Gordon KC, Meyer B, Stevens N. A five-step "microskills" model of clinical teaching. J Am Board Fam Pract 1992;5:419–424.</p>'''))

A(S('職場溝通：對上、對同事、對新人', '職場溝通　三個方向', 'blue', '職場溝通：對象不同，開口的第一句也不同',
    '''  <div class="cols" style="--n:3">
    <div class="box rule tall" style="--c:var(--ink)"><i>上</i><h3>對主管：先講結論，帶選項</h3><p>主管時間少。先講結論和你要他決定什麼，再補原因。帶兩個方案去，不要只帶問題。</p><p class="say">「結論是下週的盤點需要多一個人。有兩個做法：A 調班、B 延後一天。我建議 A，您看可以嗎？」</p></div>
    <div class="box rule tall" style="--c:var(--blue)"><i>平</i><h3>對同事：講事實，不講人</h3><p>DESC 四句：描述事實、說出影響、提出具體請求、講好處。不用「你每次都…」。</p><p class="say">「這週有三次交班單沒寫管制藥數量（事實），我接班要重點一次（影響）。可以交班前先填嗎（請求）？這樣我們都能準時下班（好處）。」</p></div>
    <div class="box rule tall" style="--c:var(--green)"><i>下</i><h3>對新人：先問再教，一次一件</h3><p>先問他怎麼想，再教一個通則；稱讚講到「哪一個動作」，修正一次只給一個。</p><p class="say">「這張處方你覺得哪裡要注意？…你有去查檢驗值，這步很好。下次多核對一次體重。」</p></div>
  </div>
  ''' + note('blue', '共同的底', '三個方向用的還是那五把鑰匙：先聽、講白話、請對方說一次他聽到的、接住情緒、讓對方自己說出理由。DESC 出自 TeamSTEPPS 團隊溝通工具。')))

A(S('對客戶：抱怨與不合理要求', '對客戶　櫃台、社區藥局、電話', 'amber', '對客戶：抱怨先接住，做不到的事清楚說',
    '''  <div class="vs">
    <div class="good" style="--c:var(--amber)"><h3>抱怨：四步驟</h3>
      <p class="bub me"><small>1 聽完</small>不打斷、不急著解釋。「您說，我在聽。」</p>
      <p class="bub me"><small>2 接情緒</small>「等這麼久又拿不到藥，換作是我也會生氣。」</p>
      <p class="bub me"><small>3 問需求</small>「您現在最需要我先處理哪一件？」</p>
      <p class="bub me"><small>4 給做得到的</small>「我現在先幫您確認庫存，五分鐘內回覆您。」說到要做到。</p>
      <p class="why">道歉是為了「讓您有不好的感受」，不代表承認全部的指責。</p></div>
    <div class="good"><h3>不合理要求：理解＋界線＋替代</h3>
      <p class="bub pt"><small>客人</small>我以前都吃這個，沒有處方箋你就先賣我啦！</p>
      <p class="bub me"><small>理解</small>您吃習慣了，臨時沒藥一定很急。</p>
      <p class="bub me"><small>界線</small>這個藥依規定一定要有處方箋，我不能直接給您。</p>
      <p class="bub me"><small>替代</small>我可以幫您查附近今天有門診的診所，或是先看您手上還剩幾天的量。</p>
      <p class="why">「不行」只說一次、說清楚，不用一直道歉；把力氣放在替代方案。</p></div>
  </div>
  ''' + note('amber', '對方開始罵人、威脅時', '先保護自己：拉開距離、請同事或主管到場、依單位的暴力事件流程處理並留下紀錄。服務不包含忍受辱罵。')))

A(video('看影片⑤：領不到藥的長輩', '看影片學　對客戶　真實新聞　2 分鐘', 'amber', '社區藥局實況：藥換了，長輩不接受，你會怎麼說？', 'y8PdQ9lasVo', '2:01', 'YouTube：TVBS NEWS〈偏鄉長輩「認藥」拒換 社區藥局壓力山大〉', '病人說「我只要原來那一顆」，你的第一句話會是什麼？', ['長輩在意的是什麼：藥效、外觀，還是怕吃錯？', '畫面裡的藥師怎麼解釋替代藥？', '用「理解、界線、替代」三句，你會怎麼接？'], '寫一句你會對這位長輩說的白話。', take=['長輩在意的常是「怕吃錯」，不是藥效。', '理解（您擔心吃錯）→ 界線（這是規定）→ 替代（我幫您寫清楚）。', '藥袋標註、留電話，讓他回家也有人可以問。']))

A(video('看影片⑥：被逼下跪的藥師', '看影片學　保護自己　真實新聞　2 分鐘', 'mag', '真實事件：遇到辱罵和不合理要求，界線在哪裡？', '0Eox2gsvqC4', '1:49', 'YouTube：TVBS NEWS〈給錯健保卡　婦逼藥師「磕頭道歉」〉', '為了讓事情趕快結束，你曾經答應過什麼不合理的要求？', ['衝突是從哪一句話開始升高的？', '現場有沒有第二個人可以支援？', '哪個時間點應該停止服務、通報或報警？'], '你的單位有處理流程嗎？打「有／沒有／不知道」。', take=['服務不包含忍受辱罵與羞辱。', '情緒升高時：拉開距離、找第二人、停止服務。', '依單位流程通報，必要時報警，事後留下紀錄。']))

A(S('避免被情緒操控：設界線', '保護自己　避免被 PUA', 'mag', '避免被 PUA：先認出來，再用四句話設界線',
    '''  <div class="cols" style="--n:2;grid-template-columns:minmax(0,5fr) minmax(0,6fr)">
    <div style="display:flex;flex-direction:column;gap:10px;min-width:0">
      <div class="box rule row" style="--c:var(--mag)"><i>1</i><div><h3>否定你這個人</h3><p>「這麼簡單都不會，你到底怎麼畢業的？」</p></div></div>
      <div class="box rule row" style="--c:var(--amber)"><i>2</i><div><h3>情緒勒索</h3><p>「你不幫忙代班，就是不顧整個團隊。」</p></div></div>
      <div class="box rule row" style="--c:var(--blue)"><i>3</i><div><h3>讓你懷疑自己</h3><p>「我從來沒這樣說過，是你自己記錯。」</p></div></div>
      <div class="box rule row" style="--c:var(--ink)"><i>4</i><div><h3>孤立你</h3><p>「別人都沒意見，只有你問題最多。」</p></div></div>
      ''' + note('green', '嚴格不等於操控', '好的回饋針對<b>行為</b>，告訴你怎麼改。操控針對<b>人</b>，讓你覺得自己很糟、不敢拒絕。') + '''
    </div>
    <div style="display:flex;flex-direction:column;gap:10px;min-width:0">
      <div class="box" style="gap:8px"><h3 style="font-size:22px">四句話設界線</h3>
        <ul class="keys" style="--c:var(--mag)">
          <li><i>停</i><span><b>不當場答應</b>：「我需要想一下，下午三點前回覆你。」</span></li>
          <li><i>事</i><span><b>把話拉回事實</b>：「我想知道具體是哪一筆做錯了，我來改。」</span></li>
          <li><i>界</i><span><b>說出界線</b>：「工作上的錯我會改，但請不要用這種方式說我。」</span></li>
          <li><i>重</i><span><b>平靜地重複</b>：對方繼續施壓，就把同一句再說一次，不用找新理由。</span></li>
        </ul></div>
      ''' + note('mag', '留紀錄、找第三人', '時間、地點、原話、在場的人，當天記下來。找信任的主管、人資，或單位的職場不法侵害申訴管道。這不是你一個人該吞下來的事。') + '''
      ''' + note('sky', '可以先跟 AI 練', '設界線的句子第一次說出口最難。下兩頁有劇本，請 AI 扮演愛貶低人的同事，讓你先練到說得出口。') + '''
    </div>
  </div>'''))

A(S('用 AI 練溝通：扮演病人', '兩堂課接起來　用 AI 練溝通', 'sky', '請 ChatGPT 扮演病人：先在 AI 身上練，再上櫃台',
    '''  <div class="cols" style="--n:2;grid-template-columns:minmax(0,5fr) minmax(0,6fr)">
    <figure class="shot" style="margin:0;height:100%"><div class="frame"><img src="img/v02_gpt_voice.jpg" alt="ChatGPT 語音對話按鈕"></div><figcaption><span>ChatGPT 輸入框右邊的圓形按鈕＝語音對話，像講電話一樣一來一往</span></figcaption></figure>
    <div style="display:flex;flex-direction:column;gap:12px;min-width:0">
      ''' + P('提示詞・AI 扮演病人', '''請你扮演一位病人，跟我練習用藥指導。
角色：林伯伯，70 歲，高血壓，覺得「西藥吃多會洗腎」，血壓不高的時候就自己停藥。講話直、有點不耐煩，用台灣人講話的口氣。
規則：一次只說 1–2 句，等我回應；不要主動配合，我說得讓你覺得被理解，你才慢慢鬆口。
我說「練習結束」時，請跳出角色，依「傾聽、白話、回示教、同理、引導」五項各給 1–5 分和一句具體建議。''') + '''
      ''' + note('sky', '怎麼帶學員', '新進藥師各自用手機練 5 分鐘，再把 AI 給的回饋貼到群組討論。角色可以換：生氣的家屬、聽力不好的阿嬤、趕時間的醫師。') + '''
      ''' + note('mag', '記得', '角色用虛構的，不要拿真實病人的資料當劇本。AI 的評分是參考，最後由帶教藥師給回饋。') + '''
    </div>
  </div>'''))

A(S('AI 語音練習：ChatGPT 與 Gemini', '用 AI 練溝通　語音對話怎麼開', 'sky', 'AI 語音練習：像講電話一樣，練到說得出口',
    '''  <div class="cols" style="--n:2;grid-template-columns:minmax(0,6fr) minmax(0,5fr)">
    <div style="display:flex;flex-direction:column;gap:10px;min-width:0">
      <div class="box rule row" style="--c:var(--ink)"><i>1</i><div><h3>先用文字貼上角色設定</h3><p>下一頁的劇本整段貼進對話框送出，AI 會先確認角色。</p></div></div>
      <div class="box rule row" style="--c:var(--green)"><i>2</i><div><h3>ChatGPT：按語音對話按鈕</h3><p>輸入框右邊的圓形按鈕。手機 App 最順，電腦網頁版也可以。</p></div></div>
      <div class="box rule row" style="--c:var(--blue)"><i>3</i><div><h3>Gemini：按 Live 按鈕</h3><p>輸入框右邊的 Live（即時語音）。在同一個對話裡開，角色設定才會帶過去。</p></div></div>
      <div class="box rule row" style="--c:var(--amber)"><i>4</i><div><h3>練 3–5 分鐘，說「練習結束」</h3><p>AI 會跳出角色給回饋。同一個情境再練一次，換一種說法試試看。</p></div></div>
    </div>
    <div style="display:flex;flex-direction:column;gap:12px;min-width:0">
      ''' + tl('t-chatgpt', 'ChatGPT', 'chatgpt.com　語音對話', 'https://chatgpt.com/', 'green', '開啟 ChatGPT') + '''
      ''' + tl('t-gemini', 'Gemini', 'gemini.google.com　Live 即時語音', 'https://gemini.google.com/', 'blue', '開啟 Gemini') + '''
      ''' + note('sky', '為什麼用語音', '打字可以慢慢想，真實對話不行。語音逼你當下回應，才練得到語氣、停頓和第一句話。') + '''
      ''' + note('mag', '記得', '角色用虛構的，不放真實病人、同事的姓名和細節。語音按鈕找不到時，先確認 App 已更新、麥克風權限有開。') + '''
    </div>
  </div>'''))

A(S('四個練習劇本：複製就能練', '用 AI 練溝通　ChatGPT、Gemini 都能用', 'sky', '四個練習劇本：職場、客戶、失智長者、設界線',
    '''  <div class="cols p4" style="--n:2">
    ''' + P('職場・跟主管提不同意見', '''請扮演我的主管，跟我練習溝通。角色：藥劑科主任，很忙、講話快，習慣先否決再說。情境：我想提議調整夜班交班流程。
規則：一次只說 1–2 句，等我回應。我有先講結論、帶方案，你才慢慢願意聽。
我說「練習結束」時跳出角色，告訴我：結論夠不夠快、有沒有給選項、哪一句可以更好。''') + '''
    ''' + P('客戶・沒有處方箋堅持要買藥', '''請扮演社區藥局的客人，跟我練習。角色：60 歲陳先生，慢性病藥吃完了、沒空回診，堅持要我先賣他處方藥，越講越大聲。
規則：一次只說 1–2 句。我有接住你的情緒、清楚說明不行、並給替代做法，你才慢慢接受。
我說「練習結束」時跳出角色，依「同理、界線清楚、替代方案」各給 1–5 分和一句建議。''') + '''
    ''' + P('失智長者・重複問、不肯吃藥', '''請扮演一位失智的長輩，跟我練習。角色：82 歲王奶奶，中度失智，堅持「我已經吃過藥了」，每隔幾句就問「我女兒什麼時候來」，被糾正會生氣。
規則：一次只說 1 句，用長輩的口氣。我如果爭辯或糾正你，你就更抗拒；我接住情緒、一次只給一個動作，你才願意配合。
我說「練習結束」時跳出角色，告訴我哪一句讓你安心、哪一句讓你想抗拒。''') + '''
    ''' + P('設界線・愛貶低人的資深同事', '''請扮演一位資深同事，跟我練習設界線。角色：年資 20 年，習慣當眾說「這麼簡單都不會」，被回應時會說「我是為你好」「開不起玩笑」。
規則：一次只說 1–2 句，持續施壓三輪。我能平靜地講事實、說出界線、重複同一句而不道歉，你才收斂。
我說「練習結束」時跳出角色，告訴我：哪一句界線最清楚、哪裡我又退讓或過度解釋了。''') + '''
  </div>
  ''' + note('amber', '怎麼用', '挑一個最像你現在遇到的情境，把角色改成虛構版本，先練三輪。AI 的評分是參考，練的是「說得出口」。失智情境可搭配前面的失智溝通紙偶劇場一起看。')))

A(S('用 AI 改寫衛教：白話、長者版', '兩堂課接起來　AI 幫你白話', 'amber', '同一份衛教內容，請 AI 改成三個版本',
    '''  <div class="cols" style="--n:2">
    <div style="display:flex;flex-direction:column;gap:12px;min-width:0">
      ''' + P('提示詞・白話與長者版', '''以下是一段衛教內容（貼上）。請不要增加或改變任何醫藥資訊，只改寫說法，產出三個版本：
1. 白話版：國中程度看得懂，不用術語和縮寫
2. 長者口語版：像面對面跟阿公阿嬤講話，一句一個重點，最多三個重點
3. 藥袋小抄：三行以內，每行 12 字內，可以用粗筆寫在藥袋上
最後列出你改寫時不確定意思的地方。''') + '''
      ''' + P('提示詞・幫我檢查說明稿', '''這是我準備對病人說的話（貼上）。請用病人的角度讀一次，告訴我：哪些詞他可能聽不懂、哪一句太長、我一次講了幾件事、哪裡可以加一句回示教。只給建議，不要改動醫藥內容。''') + '''
    </div>
    <div style="display:flex;flex-direction:column;gap:12px;min-width:0">
      <div class="box rule" style="--c:var(--amber)"><i>1</i><h3>你提供內容，AI 只改說法</h3><p>貼上你核對過的衛教內容，明確寫「不要增加資訊」。不要請它從零寫藥品衛教。</p></div>
      <div class="box rule" style="--c:var(--blue)"><i>2</i><h3>改完對照原文</h3><p>逐句看數字、時間、禁忌有沒有被改掉或漏掉。白話之後意思跑掉，是最常見的錯。</p></div>
      <div class="box rule" style="--c:var(--green)"><i>3</i><h3>找一個人試讀</h3><p>請非醫療背景的同事或家人看一次，請他說說看「這個藥怎麼吃」。這就是回示教。</p></div>
    </div>
  </div>'''))

A(S('情境演練：你會怎麼說', '演練②　聊天室寫一句　每題 60 秒', 'mag', '三個情境：先寫你的說法，再看參考',
    '''  <div class="flips" style="--n:3;--mh:470px">
    ''' + flip('情境 1　家屬<br><small>「我媽這麼多藥，一定是你們醫院亂開！我要全部停掉！」</small>', '<b>同理＋多問</b><br>「藥這麼多種，您看了一定很擔心。您最不放心的是哪幾種？我們一種一種對，看哪些可以跟醫師討論調整。」', 'mag', '點一下看參考說法') + '''
    ''' + flip('情境 2　醫師<br><small>電話那頭很忙：「照開就對了，我在開刀。」</small>', '<b>SBAR 精簡版＋CUS</b><br>「醫師，只要 20 秒。12 床腎功能今天下降，這個劑量我擔心偏高，建議先減量，可以嗎？這是病人安全的問題，我需要您確認。」', 'blue', '點一下看參考說法') + '''
    ''' + flip('情境 3　新進藥師<br><small>發錯藥被你攔下，低著頭說：「對不起，我很笨。」</small>', '<b>一分鐘教學法</b><br>「還好有攔下來。你覺得是哪一步出狀況？…你有主動核對藥名，這個很好。下次拿藥的時候，多做一次『指著唸出來』。」', 'green', '點一下看參考說法') + '''
  </div>
  <div class="pollbar"><div class="timer" data-sec="60"><b>1:00</b><button class="pill">開始</button><button class="pill" data-r>重設</button></div><span class="muted">參考說法只是其中一種。聊天室裡大家寫的，常常比這裡的更好。</span></div>'''))

A(S('溝通挑戰：掃 QR 搶答', '溝通挑戰　同一個 QR，是非、情境、排序、組合', 'mag', '溝通挑戰八題：學完了，換你判斷',
    live('talk', '溝通挑戰　8 題搶答', '是非題、情境選擇、排序、組合都有。答對又快分數越高，最後看排行榜。', [
        {'t': '【是非】問病人「這樣聽得懂嗎？」他說「懂」，就代表他真的懂了。', 'o': ['○ 對', '✗ 錯'], 'ok': 1, 'limit': 15, 'exp': '是非題只能回答「懂」。要請他說一次怎麼吃（回示教），才知道哪裡要補。'},
        {'t': '【是非】非暴力溝通的「觀察」，可以說：「你每次都很不負責任。」', 'o': ['○ 對', '✗ 錯'], 'ok': 1, 'limit': 15, 'exp': '「每次」「不負責任」是評價。觀察要講看得到的事實：「這週有三張交班單過敏欄空白」。'},
        {'t': '【排序】非暴力溝通四步驟，正確順序是？', 'o': ['感受 → 觀察 → 請求 → 需要', '觀察 → 感受 → 需要 → 請求', '需要 → 觀察 → 感受 → 請求', '觀察 → 需要 → 請求 → 感受'], 'ok': 1, 'limit': 20, 'exp': '先講事實，再說感受，說出背後的需要，最後提出具體請求。'},
        {'t': '【排序】打電話照會醫師，SBAR 的順序是？', 'o': ['背景 → 情況 → 評估 → 建議', '情況 → 背景 → 評估 → 建議', '評估 → 建議 → 情況 → 背景', '建議 → 情況 → 背景 → 評估'], 'ok': 1, 'limit': 20, 'exp': 'Situation 情況 → Background 背景 → Assessment 評估 → Recommendation 建議。先講結論，醫師才知道為什麼接這通電話。'},
        {'t': '【情境】病人大聲說：「我等了四十分鐘！」第一句最適合？', 'o': ['今天病人真的很多，大家都在等', '請您小聲一點，這裡是醫院', '等了四十分鐘真的很久，我馬上幫您看進度', '這不是藥局的問題，是醫師開比較慢'], 'ok': 2, 'limit': 20, 'exp': '先說出他的情緒、具體回應，再給能做的事。先解釋，他會聽成「你不該生氣」。'},
        {'t': '【情境】林伯伯：「吃西藥會洗腎，我不想吃。」哪一句是動機式晤談的「回映」？', 'o': ['那是錯的觀念，不吃才會洗腎', '您很怕腎臟壞掉，所以才想少吃', '醫生開的就要吃，不要自己停', '我幫您查資料給您看'], 'ok': 1, 'limit': 20, 'exp': '回映是把他的擔心說回給他聽。先站到他那一邊，再徵求同意給資訊。'},
        {'t': '【組合】哪一組是 NURSE 同理回應的完整組合？', 'o': ['命名、理解、尊重、支持、探索', '觀察、感受、需要、請求、確認', '開放、肯定、回映、摘要、引導', '情況、背景、評估、建議、回饋'], 'ok': 0, 'limit': 25, 'exp': 'Naming 命名情緒、Understanding 理解、Respecting 尊重、Supporting 支持、Exploring 探索。第二個是非暴力溝通，第三個是 OARS，第四個是 SBAR。'},
        {'t': '【組合】實習生第三次遲到，哪一組做法最符合非暴力溝通？', 'o': ['指出態度不好＋報告加倍', '講出遲到日期＋說明擔心＋問原因＋一起定具體做法', '先不說，記在考核表上', '在大家面前提醒，讓他記住'], 'ok': 1, 'limit': 25, 'exp': '觀察（日期）＋感受＋需要，再問原因、一起定出具體請求。懲罰換來的是害怕和隱瞞。'},
    ], music=[{'id': 'XAYhNHhxN0A', 'name': 'Mission Impossible Theme'}, {'id': 'QL4KI_Ii6KM', 'name': '超級比一比'}])))

A(S('第二堂測驗', '第二堂　課後測驗　聊天室打答案', 'mag', '第二堂：三題確認帶走了什麼',
    '''  <div class="cols" style="--n:3">
    ''' + quiz('1. 下列哪一句是比較好的回示教問法？', ['「這樣聽得懂嗎？」', '「我怕我沒講清楚，您回家會怎麼吃？說給我聽聽看。」', '「我剛講的重複一次。」'], 1, '把責任放在自己身上，請他用自己的話說。是非題和命令句都得不到真正的答案。') + '''
    ''' + quiz('2. 病人很生氣地抱怨等太久，第一句話最適合說什麼？', ['解釋今天病人很多', '請他冷靜一點', '說出他的情緒並道歉，再說現在能做什麼'], 2, '先接情緒，再處理事情。解釋和「請冷靜」都會讓他覺得沒有被聽到。') + '''
    ''' + quiz('3. 用 SBAR 做疑義照會，「建議調整為某劑量，請問您的想法？」是哪一段？', ['S 現況', 'A 評估', 'R 建議'], 2, 'R 建議。帶著具體方案去，並留一個問句給對方，溝通會快很多。') + '''
  </div>'''))

A(S('帶走清單', '明天上班就能做', 'lime', '挑三件事，明天就試一次',
    '''  <div class="cols" style="--n:2">
    <ul class="check">
      <li><label><input type="checkbox" id="h1"><span><b>把一份常用的衛教內容</b>，請 AI 改成白話版與藥袋小抄，再自己核對</span></label></li>
      <li><label><input type="checkbox" id="h2"><span><b>下一次教學前</b>，先放一題投票或是非題當開場</span></label></li>
      <li><label><input type="checkbox" id="h3"><span><b>用 Gemini Canvas 做一個搶答網頁</b>，科內會議試玩一次</span></label></li>
      <li><label><input type="checkbox" id="h4"><span><b>明天第一位病人</b>，說明前先問一句「有沒有想問的」</span></label></li>
      <li><label><input type="checkbox" id="h5"><span><b>把「聽得懂嗎」換成「您回家會怎麼吃」</b>，做三次回示教</span></label></li>
      <li><label><input type="checkbox" id="h6"><span><b>下一通疑義照會電話</b>，先在紙上寫好 SBAR 四句再撥</span></label></li>
    </ul>
    <div style="display:flex;flex-direction:column;gap:14px;min-width:0">
      ''' + note('blue', '第一堂一句話', 'AI 幫你省下備課的時間，省下來的時間拿去設計互動：問、玩、做。') + '''
      ''' + note('mag', '第二堂一句話', '溝通的終點是對方做到。先聽、說白話、請他說一次、接住情緒、讓他自己說出理由。') + '''
      ''' + note('amber', '兩條線', '病人資料不進 AI；AI 給的藥物資訊一定核對。') + '''
      ''' + note('lime', '勾選', '打勾會記在這台電腦的瀏覽器裡，下次打開還在。') + '''
    </div>
  </div>'''))

A(f'''<section class="slide cover" data-title="謝謝聆聽">
  <div class="confetti" aria-hidden="true">
    <i style="left:6%;top:10%;width:30px;height:30px;background:var(--mag)"></i>
    <i style="left:93%;top:72%;width:22px;height:22px;background:var(--lime);animation-delay:-2s"></i>
    <i style="left:48%;top:6%;width:18px;height:18px;background:var(--sky);animation-delay:-1s"></i>
    <i style="left:56%;top:84%;width:40px;height:40px;background:var(--amber);animation-delay:-3s"></i>
  </div>
  <div class="eyebrow"><span class="sq"></span>謝謝聆聽　歡迎在聊天室提問</div>
  <div class="cols" style="--n:2;grid-template-columns:minmax(0,1fr) auto;align-items:center;position:relative">
    <div style="display:flex;flex-direction:column;gap:18px;min-width:0">
      <h2 style="font-size:44px;font-family:var(--f-display)">Happiness is not a goal…<br>it's a by-product of a life well lived.</h2>
      <p class="lede">快樂不是一個目標，它是踏實人生的副產品。（Eleanor Roosevelt）</p>
      <div style="display:flex;flex-wrap:wrap;gap:10px">
        <a class="pill" href="https://www.facebook.com/chungmenghsiu" target="_blank" rel="noopener" style="text-decoration:none;color:var(--ink)">鍾孟修 臉書</a>
        <a class="pill" href="{FB}" target="_blank" rel="noopener" style="text-decoration:none;color:var(--ink)">粉絲專頁</a>
      </div>
    </div>
    <div class="endqrs">
      <a class="fbcard" href="{URL}" target="_blank" rel="noopener"><img src="img/qr-deck.svg" alt="本簡報 QR code"><b>帶走<br>這份簡報</b><span class="fbbtn" style="background:var(--ink)">開啟簡報 ↗</span></a>
      <a class="fbcard" href="{FB}" target="_blank" rel="noopener"><img src="img/qr-fb.svg" alt="粉絲專頁 QR code"><b>加入粉絲專頁<br>看更多作品</b><span class="fbbtn">前往粉絲專頁 ↗</span></a>
      <a class="fbcard" href="https://mattsue1003.github.io/matt-intro/" target="_blank" rel="noopener"><img src="img/qr-intro.svg" alt="自我介紹網站 QR code"><b>認識講師<br>自我介紹網站</b><span class="fbbtn" style="background:var(--blue)">開啟網站 ↗</span></a>
    </div>
  </div>
  <p class="muted" style="font-size:13px;position:relative">設計｜愛迪樂 鍾孟修 職能治療師　簡報內的藥學例子為教學示意，臨床應用請依仿單與院內規範</p>
</section>''')

# ── Chrome 問 Gemini：示範資料直接點開 ──
for k, sl in enumerate(slides):
    if 'data-title="實作② Chrome 問問 Gemini"' in sl:
        row = ('<div class="links" style="display:flex;gap:10px;flex-wrap:wrap">'
               + lk('① WHO ICOPE 手冊（網頁＋PDF）', 'https://www.who.int/publications/b/71300')
               + lk('② Lancet 失智症影片（英文 15 分）', 'https://www.youtube.com/watch?v=pv9oK2RTH6c')
               + lk('③ 藥師交付藥品（中文 35 秒）', 'https://www.youtube.com/watch?v=cv7Bvy1AblY')
               + '</div>')
        i = sl.rindex('    </div>\n  </div>\n</section>')
        slides[k] = sl[:i] + '      ' + row + '\n' + sl[i:]
        break
else:
    sys.exit('找不到 Chrome 問問 Gemini')

# ── 操作步驟頁：標「課後自學」──
SELF = 0
for k, sl in enumerate(slides):
    if 'data-stepper' in sl or 'data-title="練習：去識別化工作台"' in sl:
        m = re.search(r'(<div class="eyebrow"[^>]*>.*?)(</div>)', sl, re.S)
        if m:
            slides[k] = sl[:m.start(2)] + '<span class="selfstudy">課後自學・照步驟做</span>' + sl[m.start(2):]
            SELF += 1
print('課後自學頁', SELF)

# ── 目錄連結：#@標題 → #s編號 ──
titles = [re.search(r'data-title="([^"]*)"', s).group(1) for s in slides]
assert len(set(titles)) == len(titles), '標題重複'
body = '\n'.join(slides)


def link(m):
    t = m.group(1)
    if t not in titles:
        sys.exit('目錄連結找不到頁面：' + t)
    return f'href="#s{titles.index(t) + 1}"'


body = re.sub(r'href="#@([^"]+)"', link, body)

CSS = open(os.path.join(HERE, 'extra.css'), encoding='utf-8').read()
JS = open(os.path.join(HERE, 'extra.js'), encoding='utf-8').read()

head = head.replace('<title>玩轉世代 AI 教案｜臺中科大教師社群</title>', '<title>AI 教學 × 溝通力｜臨床藥學會中區雙月會</title>')
head = head.replace('<b>PLAY × AI</b><span>玩轉世代：AI 賦能幼老代間遊戲與創意教學設計</span>', '<b>TEACH × AI × TALK</b><span>AI 在教學應用及互動簡報設計・溝通技巧提升</span>')
assert 'TEACH × AI × TALK' in head
tail = tail.replace('intergenai-', 'pharmai-')
tail = re.sub(r'<div class="ctas">.*?</div>', f'<div class="ctas">\n  <a class="cta o" href="{FB}" target="_blank" rel="noopener">粉絲專頁</a>\n</div>', tail, count=1, flags=re.S)
tail = tail.replace('</div></main>', f'<style>\n{CSS}</style>\n</div></main>', 1)
import json
tail = tail.rstrip() + f'\n<script>\n{JS}</script>\n<script type="application/json" id="live-sets">' + json.dumps(LIVE, ensure_ascii=False).replace('</', '<\\/') + '</script>\n<script src="live.js"></script>\n'

# NotebookLM 已在 2026-07-16 改名 Gemini Notebook（網址 notebook.google.com）
def rename_nlm(t):
    for a, b in [('Gemini Notebook（NotebookLM）', 'Gemini Notebook（原 NBLM）'),
                 ('NotebookLM（現在叫 Gemini Notebook）→', 'Gemini Notebook →'),
                 ('NotebookLM（現在叫 Gemini Notebook）', 'Gemini Notebook'),
                 ('Gemini 與 NotebookLM 是 Google', 'Gemini 與 Gemini Notebook 都是 Google'),
                 ('NotebookLM：把指引丟進去', 'Gemini Notebook（原 NBLM）：把指引丟進去'),
                 ('https://notebooklm.google.com/', 'https://notebook.google.com/'), ('notebooklm.google.com', 'notebook.google.com'),
                 ('NotebookLM', 'Gemini Notebook'), ('原 NBLM', '原 NotebookLM')]:
        t = t.replace(a, b)
    return t
body = rename_nlm(body); tail = rename_nlm(tail)
QRS['t-notebooklm'] = 'https://notebook.google.com/'
open(os.path.join(HERE, 'deck.html'), 'w', encoding='utf-8').write(head + body + '\n' + tail)

# ── QR ──
import qrcode, qrcode.image.svg
os.makedirs(os.path.join(HERE, 'img/qr'), exist_ok=True)


def qr(path, url):
    qrcode.make(url, image_factory=qrcode.image.svg.SvgPathImage, border=2).save(os.path.join(HERE, path))


qr('img/qr-deck.svg', URL)
for k, u in QRS.items():
    qr(f'img/qr/{k}.svg', u)
for slug in ['pharm-talk-rpg', 'dementia-talk', 'ltc-deid-workbench', 'slide-asset-library', 'web-slide-templates', 'web-slide-studio', 'health-check-popup-book', 'walking-aids-guide', 'depression-care-onepage', 'essential-oil-special-kids', 'winter-smartwatch-exercise', 'dementia-assess-rehab', 'ohs-caregiver-safety', 'xileyuan-dementia-exercise', 'disability-daily-support', 'miaoli-icope-share']:
    qr(f'img/qr/{slug}.svg', f'https://mattsue1003.github.io/{slug}/')

# ── 只留用到的圖 ──
html = open(os.path.join(HERE, 'deck.html'), encoding='utf-8').read()
used = set(re.findall(r'img/[\w./-]+\.(?:jpg|svg|png|webp)', html))
for root, _, files in os.walk(os.path.join(HERE, 'img')):
    for f in files:
        rel = os.path.relpath(os.path.join(root, f), HERE)
        if rel not in used:
            os.remove(os.path.join(root, f))
import shutil
for u in used:  # 之後新增的圖，從來源簡報補回來
    if not os.path.exists(os.path.join(HERE, u)) and os.path.exists(os.path.join(HERE, '../nutc-teacher-community', u)):
        os.makedirs(os.path.dirname(os.path.join(HERE, u)), exist_ok=True)
        shutil.copy(os.path.join(HERE, '../nutc-teacher-community', u), os.path.join(HERE, u))
missing = [u for u in used if not os.path.exists(os.path.join(HERE, u))]
print(len(slides), '頁；圖', len(used), '張；缺', missing)
