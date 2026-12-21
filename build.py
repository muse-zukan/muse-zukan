#!/usr/bin/env python3
"""forms.json から Muse変身図鑑 の index.html を生成する（読み取り専用・図鑑デザイン）。"""
import html
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
FORMS_PATH = BASE / "forms.json"
OUTPUT_PATH = BASE / "index.html"

TITLE = "Muse変身図鑑"
SUBTITLE = "完全ランダムなワードで変身するMuseの標本記録"
DESCRIPTION = "8時間ごとに完全ランダムなワードで変身するMuseの記録。4:00・12:00・20:00に新しい姿が増えます。"
X_URL = "https://x.com/muse_zukan"


def esc(value) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def format_date(entry: dict) -> str:
    date = entry.get("transformedDate") or ""
    parts = str(date).split("-")
    if len(parts) == 3 and all(p.isdigit() for p in parts):
        return f"{int(parts[0])}年{int(parts[1])}月{int(parts[2])}日"
    return str(date)


def format_datetime(entry: dict) -> str:
    time = entry.get("transformedTime")
    return f"{format_date(entry)} {time}" if time else format_date(entry)


def no_label(entry: dict) -> str:
    return f"No.{int(entry.get('entryNo', 0)):03d}"


def toc_html(entries: list) -> str:
    items = "\n".join(
        f"""        <li><a href="#no-{esc(e.get('entryNo'))}">
          <span class="toc-no">{esc(no_label(e))}</span>
          <span class="toc-word">{esc(e.get('word', ''))}</span>
          <span class="toc-leader" aria-hidden="true"></span>
          <span class="toc-date">{esc(format_date(e))}</span>
        </a></li>"""
        for e in entries
    )
    return f"""    <nav class="toc" aria-label="目次">
      <h2 class="section-title"><span>目次</span></h2>
      <ol class="toc-list">
{items}
      </ol>
    </nav>"""


def card_html(entry: dict) -> str:
    entry_no = entry.get("entryNo")
    word = entry.get("word", "")
    description = entry.get("description", "")
    image = entry.get("image", "")
    search_text = f"{word} {description}".lower()
    return f"""      <article class="card" id="no-{esc(entry_no)}" data-entry="{esc(entry_no)}" data-search="{esc(search_text)}">
        <div class="plate">
          <span class="plate-no">{esc(no_label(entry))}</span>
          <span class="plate-tag">標本</span>
        </div>
        <figure class="card-figure">
          <img src="{esc(image)}" alt="{esc(no_label(entry))} {esc(word)}" loading="lazy">
          <figcaption>図版 {esc(no_label(entry))}「{esc(word)}」</figcaption>
        </figure>
        <div class="card-body">
          <h3 class="card-word">{esc(word)}</h3>
          <dl class="spec">
            <div><dt>変身日時</dt><dd>{esc(format_datetime(entry))}</dd></div>
          </dl>
          <p class="card-desc">{esc(description)}</p>
        </div>
      </article>"""


def hero_html(entry: dict) -> str:
    entry_no = entry.get("entryNo")
    word = entry.get("word", "")
    description = entry.get("description", "")
    image = entry.get("image", "")
    return f"""    <section class="feature" aria-label="最新の姿">
      <p class="feature-kicker">巻頭特集 ― 最新標本</p>
      <div class="feature-inner">
        <figure class="feature-figure">
          <img src="{esc(image)}" alt="{esc(no_label(entry))} {esc(word)}">
          <figcaption>図版 {esc(no_label(entry))}「{esc(word)}」</figcaption>
        </figure>
        <div class="feature-body">
          <p class="feature-no">{esc(no_label(entry))}</p>
          <h2 class="feature-word">{esc(word)}</h2>
          <dl class="spec">
            <div><dt>変身日時</dt><dd>{esc(format_datetime(entry))}</dd></div>
          </dl>
          <p class="feature-desc">{esc(description)}</p>
          <a class="feature-link" href="#no-{esc(entry_no)}">標本カードを見る ↓</a>
        </div>
      </div>
    </section>"""


CSS = """
:root {
  color-scheme: light dark;
  --paper: #f6f0e2;
  --paper-deep: #efe5cf;
  --surface: #fffdf6;
  --surface-muted: #f3ecd9;
  --ink: #2e2a20;
  --muted: #7d7260;
  --line: #d8c9a8;
  --line-strong: #a98f5f;
  --accent: #9a4a1f;
  --accent-soft: #f3ddc8;
  --seal: #b03a2e;
  --shadow: 0 10px 30px rgba(96, 72, 32, 0.14);
  --serif: "Hiragino Mincho ProN", "Hiragino Mincho Pro", "YuMincho", "Yu Mincho", "Noto Serif JP", "Songti SC", serif;
  --sans: "Hiragino Kaku Gothic ProN", "Hiragino Sans", "Noto Sans JP", system-ui, -apple-system, sans-serif;
}
@media (prefers-color-scheme: dark) {
  :root {
    --paper: #1b1813;
    --paper-deep: #14110d;
    --surface: #26221b;
    --surface-muted: #2e2920;
    --ink: #efe7d6;
    --muted: #ab9f88;
    --line: #4a4131;
    --line-strong: #8a7550;
    --accent: #e8a06a;
    --accent-soft: #453322;
    --seal: #e07a6a;
    --shadow: 0 10px 30px rgba(0, 0, 0, 0.45);
  }
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  background:
    radial-gradient(1200px 500px at 50% -120px, var(--paper-deep), transparent 70%),
    var(--paper);
  color: var(--ink);
  font-family: var(--sans);
  line-height: 1.75;
  -webkit-font-smoothing: antialiased;
}
.wrap { max-width: 1060px; margin: 0 auto; padding: 0 20px 72px; }

/* ---- 表紙 ---- */
.cover { max-width: 1060px; margin: 0 auto; padding: 34px 20px 0; }
.cover-frame {
  position: relative; text-align: center;
  border: 2px solid var(--line-strong);
  outline: 1px solid var(--line); outline-offset: 6px;
  background: var(--surface);
  padding: 52px 24px 40px;
  box-shadow: var(--shadow);
}
.cover-frame::before, .cover-frame::after {
  content: "❦"; position: absolute; color: var(--line-strong); font-size: 20px; line-height: 1;
}
.cover-frame::before { top: 12px; left: 16px; }
.cover-frame::after { bottom: 12px; right: 16px; transform: rotate(180deg); }
.cover-eyebrow {
  margin: 0 0 10px; font-size: 12px; letter-spacing: 0.42em; text-indent: 0.42em;
  color: var(--muted); font-weight: 600;
}
h1 {
  font-family: var(--serif); font-weight: 700;
  font-size: clamp(38px, 8vw, 64px); margin: 0; letter-spacing: 0.1em; text-indent: 0.1em;
  line-height: 1.2;
}
.cover-rule {
  display: flex; align-items: center; gap: 14px; max-width: 420px; margin: 22px auto 18px;
  color: var(--line-strong); font-size: 13px;
}
.cover-rule::before, .cover-rule::after {
  content: ""; flex: 1; border-top: 1px solid var(--line-strong);
  border-bottom: 1px solid var(--line); height: 3px;
}
.cover-subtitle { font-family: var(--serif); font-size: clamp(15px, 3.4vw, 19px); margin: 0 0 8px; letter-spacing: 0.06em; }
.cover-lead { color: var(--muted); max-width: 620px; margin: 0 auto 24px; font-size: 14px; }
.cover-stats {
  display: flex; flex-wrap: wrap; justify-content: center; gap: 0;
  max-width: 640px; margin: 0 auto 26px;
  border-top: 1px solid var(--line); border-bottom: 1px solid var(--line);
}
.stat { flex: 1 1 150px; padding: 12px 10px; }
.stat + .stat { border-left: 1px solid var(--line); }
.stat dt { font-size: 11px; letter-spacing: 0.24em; text-indent: 0.24em; color: var(--muted); margin: 0 0 2px; }
.stat dd { margin: 0; font-family: var(--serif); font-size: 19px; font-weight: 700; }
.stat dd small { font-size: 12px; font-weight: 400; color: var(--muted); }
.x-link {
  display: inline-block; padding: 9px 26px; border-radius: 999px;
  background: var(--ink); color: var(--paper); text-decoration: none;
  font-size: 14px; font-weight: 600; letter-spacing: 0.04em;
}
.x-link:hover { opacity: 0.85; }
.seal {
  position: absolute; right: 26px; bottom: 22px;
  width: 52px; height: 52px; border: 2px solid var(--seal); border-radius: 8px;
  color: var(--seal); font-family: var(--serif); font-weight: 700; font-size: 15px;
  display: flex; align-items: center; justify-content: center; text-align: center;
  line-height: 1.25; transform: rotate(-6deg); opacity: 0.85; pointer-events: none;
}

/* ---- 見出し ---- */
.section-title {
  display: flex; align-items: center; gap: 16px;
  font-family: var(--serif); font-size: 24px; letter-spacing: 0.3em; text-indent: 0.3em;
  margin: 56px 0 22px; text-align: center;
}
.section-title::before, .section-title::after {
  content: ""; flex: 1; border-top: 1px solid var(--line-strong);
  border-bottom: 1px solid var(--line); height: 3px;
}

/* ---- 巻頭特集 ---- */
.feature { margin-top: 44px; }
.feature-kicker {
  margin: 0 0 14px; text-align: center;
  font-size: 12px; font-weight: 700; letter-spacing: 0.34em; text-indent: 0.34em; color: var(--accent);
}
.feature-inner {
  display: grid; grid-template-columns: 1.05fr 1fr;
  background: var(--surface); border: 1px solid var(--line-strong);
  outline: 1px solid var(--line); outline-offset: 5px;
  box-shadow: var(--shadow); overflow: hidden;
}
.feature-figure {
  margin: 0; background: var(--surface-muted);
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  padding: 22px 22px 14px; border-right: 1px dashed var(--line);
}
.feature-figure img { width: 100%; max-height: 480px; object-fit: contain; display: block; }
figcaption {
  font-family: var(--serif); font-size: 13px; color: var(--muted);
  margin-top: 12px; letter-spacing: 0.08em; text-align: center;
}
.feature-body { padding: 38px 38px 34px; display: flex; flex-direction: column; justify-content: center; }
.feature-no {
  font-family: var(--serif); font-size: 15px; letter-spacing: 0.3em;
  color: var(--accent); margin: 0 0 4px; font-weight: 700;
}
.feature-word { font-family: var(--serif); font-size: clamp(34px, 5.5vw, 48px); margin: 0 0 16px; line-height: 1.25; }
.feature-desc { margin: 0 0 20px; font-size: 15.5px; }
.feature-link { color: var(--accent); font-size: 14px; font-weight: 600; text-decoration: none; }
.feature-link:hover { text-decoration: underline; }

/* ---- 標本情報 ---- */
.spec { margin: 0 0 14px; }
.spec > div {
  display: flex; gap: 14px; align-items: baseline;
  border-top: 1px dotted var(--line); border-bottom: 1px dotted var(--line);
  padding: 6px 0; font-size: 13.5px;
}
.spec dt { color: var(--muted); letter-spacing: 0.18em; white-space: nowrap; font-size: 12px; }
.spec dd { margin: 0; font-weight: 600; }

/* ---- 目次 ---- */
.toc-list { list-style: none; margin: 0; padding: 6px 26px; background: var(--surface); border: 1px solid var(--line); }
.toc-list li + li { border-top: 1px dotted var(--line); }
.toc-list a {
  display: flex; align-items: baseline; gap: 14px;
  padding: 13px 2px; color: var(--ink); text-decoration: none;
}
.toc-list a:hover .toc-word { color: var(--accent); }
.toc-no { font-family: var(--serif); font-weight: 700; color: var(--accent); letter-spacing: 0.08em; white-space: nowrap; }
.toc-word { font-family: var(--serif); font-size: 18px; font-weight: 700; white-space: nowrap; }
.toc-leader { flex: 1; border-bottom: 2px dotted var(--line); transform: translateY(-4px); min-width: 24px; }
.toc-date { color: var(--muted); font-size: 13px; white-space: nowrap; }

/* ---- 検索・並び替え ---- */
.controls { display: flex; flex-wrap: wrap; gap: 12px; align-items: center; margin: 0 0 8px; }
.search {
  flex: 1 1 220px; max-width: 380px;
  padding: 11px 18px; border-radius: 999px;
  border: 1px solid var(--line-strong); background: var(--surface);
  color: var(--ink); font-size: 15px; outline: none; font-family: var(--sans);
}
.search:focus { border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-soft); }
.sort {
  padding: 11px 16px; border-radius: 999px;
  border: 1px solid var(--line-strong); background: var(--surface);
  color: var(--ink); font-size: 14px; outline: none; cursor: pointer; font-family: var(--sans);
}
.count { color: var(--muted); font-size: 13px; margin: 4px 0 20px; letter-spacing: 0.06em; }

/* ---- 標本カード ---- */
.grid { display: grid; gap: 26px; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); }
.card {
  position: relative; scroll-margin-top: 24px;
  background: var(--surface); border: 1px solid var(--line-strong);
  outline: 1px solid var(--line); outline-offset: 4px;
  display: flex; flex-direction: column; overflow: hidden;
  transition: box-shadow 0.25s ease;
}
.card:target { box-shadow: 0 0 0 3px var(--accent-soft), var(--shadow); }
.plate {
  display: flex; align-items: center; justify-content: space-between;
  padding: 12px 18px 10px; border-bottom: 1px dashed var(--line);
}
.plate-no { font-family: var(--serif); font-size: 26px; font-weight: 700; letter-spacing: 0.1em; color: var(--accent); line-height: 1; }
.plate-tag {
  font-size: 11px; letter-spacing: 0.3em; text-indent: 0.3em; color: var(--muted);
  border: 1px solid var(--line); border-radius: 999px; padding: 3px 10px 3px 13px;
}
.card-figure {
  margin: 0; background: var(--surface-muted); aspect-ratio: 1 / 1;
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  padding: 16px 16px 10px;
}
.card-figure img { width: 100%; flex: 1; min-height: 0; object-fit: contain; display: block; }
.card-body { padding: 18px 22px 24px; }
.card-word { font-family: var(--serif); font-size: 26px; margin: 0 0 12px; line-height: 1.3; }
.card-desc { margin: 0; font-size: 14.5px; }
.empty { text-align: center; color: var(--muted); padding: 48px 0; display: none; font-family: var(--serif); }

/* ---- 奥付 ---- */
footer { text-align: center; color: var(--muted); font-size: 13px; padding: 56px 20px 8px; }
footer .colophon-rule { max-width: 300px; margin: 0 auto 18px; border-top: 1px solid var(--line-strong); border-bottom: 1px solid var(--line); height: 3px; }
footer .colophon-title { font-family: var(--serif); font-size: 16px; letter-spacing: 0.24em; text-indent: 0.24em; color: var(--ink); margin: 0 0 6px; }
footer a { color: var(--accent); }

@media (max-width: 720px) {
  .cover { padding-top: 22px; }
  .cover-frame { padding: 40px 18px 34px; }
  .seal { display: none; }
  .stat { flex-basis: 40%; }
  .stat + .stat { border-left: none; }
  .feature-inner { grid-template-columns: 1fr; }
  .feature-figure { border-right: none; border-bottom: 1px dashed var(--line); }
  .feature-figure img { max-height: 72vw; }
  .feature-body { padding: 28px 24px 30px; }
  .toc-list { padding: 4px 18px; }
  .toc-date { display: none; }
  .grid { grid-template-columns: 1fr; }
  .search { max-width: none; }
}
"""

JS = """
(function () {
  var grid = document.getElementById('grid');
  var search = document.getElementById('search');
  var sort = document.getElementById('sort');
  var empty = document.getElementById('empty');
  var count = document.getElementById('count');
  var cards = Array.prototype.slice.call(grid.querySelectorAll('.card'));

  function apply() {
    var q = search.value.trim().toLowerCase();
    var visible = 0;
    cards.forEach(function (card) {
      var hit = !q || card.getAttribute('data-search').indexOf(q) !== -1;
      card.style.display = hit ? '' : 'none';
      if (hit) visible++;
    });
    var sorted = cards.slice().sort(function (a, b) {
      var diff = Number(a.getAttribute('data-entry')) - Number(b.getAttribute('data-entry'));
      return sort.value === 'old' ? diff : -diff;
    });
    sorted.forEach(function (card) { grid.appendChild(card); });
    empty.style.display = visible === 0 ? 'block' : 'none';
    count.textContent = '全 ' + cards.length + ' 種中 ' + visible + ' 種を表示';
  }

  search.addEventListener('input', apply);
  sort.addEventListener('change', apply);
  apply();

  // 次の変身時刻（日本時間 4:00 / 12:00 / 20:00）
  var nextEl = document.getElementById('next-transform');
  if (nextEl) {
    var now = new Date();
    var jst = new Date(now.getTime() + (now.getTimezoneOffset() + 540) * 60000);
    var hours = [4, 12, 20];
    var label = null;
    for (var i = 0; i < hours.length; i++) {
      if (jst.getHours() < hours[i]) { label = '本日 ' + hours[i] + ':00'; break; }
    }
    if (!label) label = '明日 4:00';
    nextEl.textContent = label;
  }
})();
"""


def main() -> None:
    entries = json.loads(FORMS_PATH.read_text(encoding="utf-8"))
    entries = sorted(entries, key=lambda e: e.get("entryNo", 0))
    latest = entries[-1] if entries else None
    newest_first = list(reversed(entries))
    first = entries[0] if entries else None

    hero = hero_html(latest) if latest else ""
    toc = toc_html(entries)
    cards = "\n".join(card_html(e) for e in newest_first)
    period = (
        f"{format_date(first)}<small> より収録</small>" if first else "―"
    )

    page = f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(TITLE)}</title>
<meta name="description" content="{esc(DESCRIPTION)}">
<meta property="og:title" content="{esc(TITLE)}">
<meta property="og:description" content="{esc(DESCRIPTION)}">
<meta property="og:type" content="website">
<style>{CSS}</style>
</head>
<body>
<header class="cover">
  <div class="cover-frame">
    <p class="cover-eyebrow">変身標本目録</p>
    <h1>{esc(TITLE)}</h1>
    <div class="cover-rule" aria-hidden="true">◆</div>
    <p class="cover-subtitle">{esc(SUBTITLE)}</p>
    <p class="cover-lead">{esc(DESCRIPTION)}</p>
    <dl class="cover-stats">
      <div class="stat"><dt>収録種数</dt><dd>{len(entries)}<small> 種</small></dd></div>
      <div class="stat"><dt>収録開始</dt><dd>{period}</dd></div>
      <div class="stat"><dt>次の変身</dt><dd id="next-transform">4:00・12:00・20:00</dd></div>
    </dl>
    <a class="x-link" href="{esc(X_URL)}" target="_blank" rel="noopener">@muse_zukan をフォロー</a>
    <div class="seal" aria-hidden="true">変身<br>図鑑</div>
  </div>
</header>
<main class="wrap">
{hero}
{toc}
  <h2 class="section-title"><span>標本</span></h2>
  <div class="controls">
    <input class="search" id="search" type="search" placeholder="ワード・説明文で検索" aria-label="検索">
    <select class="sort" id="sort" aria-label="並び替え">
      <option value="new" selected>新しい順</option>
      <option value="old">古い順</option>
    </select>
  </div>
  <p class="count" id="count"></p>
  <div class="grid" id="grid">
{cards}
  </div>
  <p class="empty" id="empty">該当する標本が見つかりませんでした。</p>
</main>
<footer>
  <div class="colophon-rule" aria-hidden="true"></div>
  <p class="colophon-title">{esc(TITLE)}</p>
  <p>8時間ごとに新しい標本が加わります ― <a href="{esc(X_URL)}" target="_blank" rel="noopener">X: @muse_zukan</a></p>
</footer>
<script>{JS}</script>
</body>
</html>
"""
    OUTPUT_PATH.write_text(page, encoding="utf-8")
    print(f"index.html generated: {len(entries)} entries")


if __name__ == "__main__":
    main()
