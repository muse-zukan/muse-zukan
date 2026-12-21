#!/usr/bin/env python3
"""forms.json から Muse変身図鑑 の index.html を生成する（読み取り専用ページ）。"""
import html
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
FORMS_PATH = BASE / "forms.json"
OUTPUT_PATH = BASE / "index.html"

TITLE = "Muse変身図鑑"
DESCRIPTION = "8時間ごとに完全ランダムなワードで変身するMuseの記録。4:00・12:00・20:00に新しい姿が増えます。"
X_URL = "https://x.com/muse_zukan"


def esc(value) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def format_datetime(entry: dict) -> str:
    date = entry.get("transformedDate") or ""
    time = entry.get("transformedTime")
    # 2026-12-21 -> 2026年12月21日
    parts = str(date).split("-")
    if len(parts) == 3 and all(p.isdigit() for p in parts):
        date_label = f"{int(parts[0])}年{int(parts[1])}月{int(parts[2])}日"
    else:
        date_label = str(date)
    if time:
        return f"{date_label} {time}"
    return date_label


def card_html(entry: dict) -> str:
    entry_no = entry.get("entryNo")
    word = entry.get("word", "")
    description = entry.get("description", "")
    image = entry.get("image", "")
    search_text = f"{word} {description}".lower()
    return f"""      <article class="card" data-entry="{esc(entry_no)}" data-search="{esc(search_text)}">
        <div class="card-image"><img src="{esc(image)}" alt="No.{esc(entry_no)} {esc(word)}" loading="lazy"></div>
        <div class="card-body">
          <p class="card-meta">No.{esc(entry_no)}<span class="dot">・</span>{esc(format_datetime(entry))}</p>
          <h3 class="card-word">{esc(word)}</h3>
          <p class="card-desc">{esc(description)}</p>
        </div>
      </article>"""


def hero_html(entry: dict) -> str:
    entry_no = entry.get("entryNo")
    word = entry.get("word", "")
    description = entry.get("description", "")
    image = entry.get("image", "")
    return f"""    <section class="hero" aria-label="最新の姿">
      <div class="hero-image"><img src="{esc(image)}" alt="No.{esc(entry_no)} {esc(word)}"></div>
      <div class="hero-body">
        <p class="hero-label">最新の姿</p>
        <p class="card-meta">No.{esc(entry_no)}<span class="dot">・</span>{esc(format_datetime(entry))}</p>
        <h2 class="hero-word">{esc(word)}</h2>
        <p class="hero-desc">{esc(description)}</p>
      </div>
    </section>"""


CSS = """
:root {
  color-scheme: light dark;
  --bg: #faf7f2;
  --surface: #ffffff;
  --surface-muted: #f3ede3;
  --text: #2b2620;
  --muted: #7a7163;
  --border: #e6ddd0;
  --accent: #c46a2b;
  --accent-soft: #f7e3d3;
  --shadow: 0 8px 28px rgba(90, 64, 32, 0.10);
  --radius: 18px;
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #171512;
    --surface: #221f1b;
    --surface-muted: #2b2721;
    --text: #f2ece3;
    --muted: #a89c8b;
    --border: #3a342b;
    --accent: #eda76a;
    --accent-soft: #3d2d1e;
    --shadow: 0 8px 28px rgba(0, 0, 0, 0.35);
  }
}
* { box-sizing: border-box; }
body {
  margin: 0;
  background: var(--bg);
  color: var(--text);
  font-family: "Hiragino Kaku Gothic ProN", "Hiragino Sans", "Noto Sans JP", system-ui, -apple-system, sans-serif;
  line-height: 1.7;
  -webkit-font-smoothing: antialiased;
}
.wrap { max-width: 1080px; margin: 0 auto; padding: 0 20px 64px; }
header { text-align: center; padding: 56px 20px 8px; }
h1 { font-size: clamp(30px, 6vw, 44px); margin: 0 0 12px; letter-spacing: 0.04em; }
.lead { color: var(--muted); max-width: 640px; margin: 0 auto 18px; font-size: 15px; }
.x-link {
  display: inline-block; padding: 8px 20px; border-radius: 999px;
  background: var(--text); color: var(--bg); text-decoration: none;
  font-size: 14px; font-weight: 600;
}
.x-link:hover { opacity: 0.85; }
.hero {
  display: grid; grid-template-columns: 1fr 1fr; gap: 0;
  background: var(--surface); border: 1px solid var(--border);
  border-radius: calc(var(--radius) + 6px); overflow: hidden;
  box-shadow: var(--shadow); margin: 36px 0 40px;
}
.hero-image { background: var(--surface-muted); display: flex; align-items: center; justify-content: center; }
.hero-image img { width: 100%; height: 100%; max-height: 520px; object-fit: contain; display: block; }
.hero-body { padding: 36px 36px 32px; display: flex; flex-direction: column; justify-content: center; }
.hero-label {
  display: inline-block; align-self: flex-start; margin: 0 0 14px;
  background: var(--accent-soft); color: var(--accent);
  font-size: 12px; font-weight: 700; letter-spacing: 0.12em;
  padding: 4px 12px; border-radius: 999px;
}
.hero-word { font-size: clamp(30px, 5vw, 42px); margin: 2px 0 14px; line-height: 1.25; }
.hero-desc { margin: 0; font-size: 15.5px; }
.card-meta { color: var(--muted); font-size: 13px; margin: 0; letter-spacing: 0.03em; }
.dot { margin: 0 2px; }
.controls {
  display: flex; flex-wrap: wrap; gap: 12px; align-items: center;
  margin: 0 0 22px;
}
.controls h2 { font-size: 20px; margin: 0 auto 0 0; }
.search {
  flex: 1 1 220px; max-width: 360px;
  padding: 10px 16px; border-radius: 999px;
  border: 1px solid var(--border); background: var(--surface);
  color: var(--text); font-size: 15px; outline: none;
}
.search:focus { border-color: var(--accent); }
.sort {
  padding: 10px 14px; border-radius: 999px;
  border: 1px solid var(--border); background: var(--surface);
  color: var(--text); font-size: 14px; outline: none; cursor: pointer;
}
.count { color: var(--muted); font-size: 13px; margin: -8px 0 18px; }
.grid {
  display: grid; gap: 20px;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
}
.card {
  background: var(--surface); border: 1px solid var(--border);
  border-radius: var(--radius); overflow: hidden;
  display: flex; flex-direction: column;
}
.card-image { background: var(--surface-muted); aspect-ratio: 1 / 1; display: flex; align-items: center; justify-content: center; }
.card-image img { width: 100%; height: 100%; object-fit: contain; display: block; }
.card-body { padding: 18px 20px 22px; }
.card-word { font-size: 22px; margin: 4px 0 8px; line-height: 1.3; }
.card-desc { margin: 0; font-size: 14.5px; }
.empty { text-align: center; color: var(--muted); padding: 48px 0; display: none; }
footer { text-align: center; color: var(--muted); font-size: 13px; padding: 40px 20px 8px; }
footer a { color: var(--accent); }
@media (max-width: 720px) {
  .hero { grid-template-columns: 1fr; }
  .hero-image img { max-height: 70vw; }
  .hero-body { padding: 26px 24px 30px; }
  header { padding-top: 40px; }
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
    count.textContent = visible + ' 件の姿';
  }

  search.addEventListener('input', apply);
  sort.addEventListener('change', apply);
  apply();
})();
"""


def main() -> None:
    entries = json.loads(FORMS_PATH.read_text(encoding="utf-8"))
    entries = sorted(entries, key=lambda e: e.get("entryNo", 0))
    latest = entries[-1] if entries else None
    newest_first = list(reversed(entries))

    hero = hero_html(latest) if latest else ""
    cards = "\n".join(card_html(e) for e in newest_first)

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
<header>
  <h1>{esc(TITLE)}</h1>
  <p class="lead">{esc(DESCRIPTION)}</p>
  <a class="x-link" href="{esc(X_URL)}" target="_blank" rel="noopener">@muse_zukan をフォロー</a>
</header>
<main class="wrap">
{hero}
  <div class="controls">
    <h2>これまでの姿</h2>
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
  <p class="empty" id="empty">該当する姿が見つかりませんでした。</p>
</main>
<footer>
  <p>{esc(TITLE)} ― <a href="{esc(X_URL)}" target="_blank" rel="noopener">X: @muse_zukan</a></p>
</footer>
<script>{JS}</script>
</body>
</html>
"""
    OUTPUT_PATH.write_text(page, encoding="utf-8")
    print(f"index.html generated: {len(entries)} entries")


if __name__ == "__main__":
    main()
