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
# SNS導線（アカウントが増えたらここに追加）
SNS_LINKS = [
    ("X", "@muse_zukan", X_URL),
    ("Bluesky", "@muse-zukan.bsky.social", "https://bsky.app/profile/muse-zukan.bsky.social"),
    ("Instagram", "@muse_zukan", "https://www.instagram.com/muse_zukan/"),
    # ("Threads", "@muse_zukan", "https://www.threads.net/@muse_zukan"),
]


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


def meaning_row(entry: dict) -> str:
    meaning = (entry.get("meaning") or "").strip()
    if not meaning:
        return ""
    return f"          <div><dt>意味</dt><dd>{esc(meaning)}</dd></div>\n"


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


def window_html(entry: dict) -> str:
    """小窓（一覧グリッドのサムネイル）。クリックで詳細ビューへ。"""
    entry_no = entry.get("entryNo")
    word = entry.get("word", "")
    description = entry.get("description", "")
    image = entry.get("image", "")
    search_text = f"{word} {description} {entry.get('meaning', '')}".lower()
    return f"""      <a class="window" href="#no-{esc(entry_no)}" data-entry="{esc(entry_no)}" data-search="{esc(search_text)}" aria-label="{esc(no_label(entry))} {esc(word)} の詳細">
        <span class="window-figure"><img src="{esc(image)}" alt="{esc(no_label(entry))} {esc(word)}" loading="lazy"></span>
        <span class="window-meta">
          <span class="nameplate"><span class="nameplate-no">{esc(no_label(entry))}</span>{esc(word)}</span>
          <span class="window-date">{esc(format_datetime(entry))}</span>
        </span>
      </a>"""


def detail_html(entry: dict, prev_entry, next_entry) -> str:
    """詳細ページ風ビュー（ハッシュルーティングで表示）。"""
    entry_no = entry.get("entryNo")
    word = entry.get("word", "")
    description = entry.get("description", "")
    image = entry.get("image", "")

    def nav_link(target, label):
        if target is None:
            return f'<span class="detail-nav-link is-disabled">{label}</span>'
        return (
            f'<a class="detail-nav-link" href="#no-{esc(target.get("entryNo"))}">'
            f'{label}<small>{esc(no_label(target))}「{esc(target.get("word", ""))}」</small></a>'
        )

    return f"""  <section class="detail" id="detail-{esc(entry_no)}" aria-label="{esc(no_label(entry))} {esc(word)}" hidden>
    <p class="detail-back"><a href="#list">← 標本一覧へ戻る</a></p>
    <div class="detail-frame">
      <div class="plate">
        <span class="plate-no">{esc(no_label(entry))}</span>
        <span class="plate-tag">標本</span>
      </div>
      <figure class="detail-figure">
        <img src="{esc(image)}" alt="{esc(no_label(entry))} {esc(word)}">
        <figcaption>図版 {esc(no_label(entry))}「{esc(word)}」</figcaption>
      </figure>
      <div class="detail-body">
        <h2 class="detail-word">{esc(word)}</h2>
        <dl class="spec">
{meaning_row(entry)}          <div><dt>変身日時</dt><dd>{esc(format_datetime(entry))}</dd></div>
        </dl>
        <p class="detail-desc">{esc(description)}</p>
      </div>
    </div>
    <nav class="detail-nav" aria-label="前後の標本">
      {nav_link(prev_entry, "← 前の標本")}
      {nav_link(next_entry, "次の標本 →")}
    </nav>
  </section>"""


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
{meaning_row(entry)}            <div><dt>変身日時</dt><dd>{esc(format_datetime(entry))}</dd></div>
          </dl>
          <p class="feature-desc">{esc(description)}</p>
          <a class="feature-link" href="#no-{esc(entry_no)}">標本の詳細を見る →</a>
        </div>
      </div>
    </section>"""


CSS = """
:root {
  color-scheme: light dark;
  /* 本の外側（机・革表紙） */
  --desk: #40231a;
  --desk-deep: #2c1610;
  --cover: #5a2d20;
  --cover-ink: #f3e5c8;
  --cover-muted: #cfa87e;
  --gold: #c99a4e;
  /* ページ（古い紙） */
  --paper: #f2e7cd;
  --paper-tint: #e9dbb8;
  --page-edge: #d9c69c;
  --ink: #3a2b1a;
  --muted: #8a7350;
  --rule: rgba(146, 116, 72, 0.30);
  --ground: rgba(120, 92, 52, 0.55);
  --gutter: rgba(74, 46, 20, 0.38);
  --line: #c9b183;
  --line-strong: #a4834f;
  --accent: #96431c;
  --accent-soft: rgba(150, 67, 28, 0.14);
  --seal: #a83226;
  --plate: #1e1712;
  --plate-ink: #f6ecd4;
  --plate-no: #d9a45b;
  --control-bg: rgba(255, 250, 235, 0.75);
  --shadow: 0 24px 55px rgba(20, 8, 4, 0.55);
  --serif: "Hiragino Mincho ProN", "Hiragino Mincho Pro", "YuMincho", "Yu Mincho", "Noto Serif JP", "Songti SC", serif;
  --sans: "Hiragino Kaku Gothic ProN", "Hiragino Sans", "Noto Sans JP", system-ui, -apple-system, sans-serif;
}
@media (prefers-color-scheme: dark) {
  :root {
    --desk: #241310;
    --desk-deep: #170c09;
    --cover: #3a1e15;
    --cover-ink: #ecd9b4;
    --cover-muted: #b08a5e;
    --gold: #b98c46;
    --paper: #32281c;
    --paper-tint: #2a2115;
    --page-edge: #4a3a26;
    --ink: #f0e2c6;
    --muted: #b39b72;
    --rule: rgba(216, 184, 130, 0.17);
    --ground: rgba(216, 184, 130, 0.38);
    --gutter: rgba(0, 0, 0, 0.55);
    --line: #5d4b30;
    --line-strong: #93764a;
    --accent: #e2a06a;
    --accent-soft: rgba(226, 160, 106, 0.16);
    --seal: #d96a58;
    --plate: #120d09;
    --plate-ink: #f2e4c6;
    --plate-no: #d9a45b;
    --control-bg: rgba(20, 14, 9, 0.55);
    --shadow: 0 24px 55px rgba(0, 0, 0, 0.7);
  }
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  background:
    radial-gradient(1100px 560px at 50% -140px, rgba(255, 205, 150, 0.14), transparent 70%),
    radial-gradient(rgba(0, 0, 0, 0.16) 1px, transparent 1.4px),
    linear-gradient(180deg, var(--desk), var(--desk-deep));
  background-size: auto, 26px 26px, auto;
  color: var(--ink);
  font-family: var(--sans);
  line-height: 1.75;
  -webkit-font-smoothing: antialiased;
  min-height: 100vh;
}
.wrap { max-width: 1140px; margin: 0 auto; padding: 0 18px 64px; }

/* ---- 表紙（革表紙のタイトルプレート） ---- */
.cover { max-width: 1140px; margin: 0 auto; padding: 36px 18px 0; }
.cover-frame {
  position: relative; text-align: center;
  background:
    radial-gradient(700px 300px at 50% -80px, rgba(255, 210, 150, 0.16), transparent 70%),
    linear-gradient(180deg, var(--cover), var(--desk-deep));
  color: var(--cover-ink);
  border: 1px solid rgba(0, 0, 0, 0.5);
  border-radius: 10px 16px 16px 10px;
  box-shadow: inset 0 0 0 2px rgba(201, 154, 78, 0.0), inset 14px 0 24px -12px rgba(0,0,0,0.65), var(--shadow);
  padding: 50px 24px 40px;
}
.cover-frame::before {
  content: ""; position: absolute; inset: 12px;
  border: 1.5px solid var(--gold); border-radius: 6px 10px 10px 6px;
  outline: 1px solid rgba(201, 154, 78, 0.45); outline-offset: 4px;
  pointer-events: none;
}
.cover-eyebrow {
  margin: 0 0 10px; font-size: 12px; letter-spacing: 0.42em; text-indent: 0.42em;
  color: var(--cover-muted); font-weight: 600;
}
h1 {
  font-family: var(--serif); font-weight: 700;
  font-size: clamp(38px, 8vw, 64px); margin: 0; letter-spacing: 0.1em; text-indent: 0.1em;
  line-height: 1.2; color: var(--cover-ink);
  text-shadow: 0 2px 0 rgba(0, 0, 0, 0.35);
}
.cover-rule {
  display: flex; align-items: center; gap: 14px; max-width: 420px; margin: 22px auto 18px;
  color: var(--gold); font-size: 13px;
}
.cover-rule::before, .cover-rule::after {
  content: ""; flex: 1; border-top: 1px solid var(--gold);
  border-bottom: 1px solid rgba(201, 154, 78, 0.4); height: 3px;
}
.cover-subtitle { font-family: var(--serif); font-size: clamp(15px, 3.4vw, 19px); margin: 0 0 8px; letter-spacing: 0.06em; }
.cover-lead { color: var(--cover-muted); max-width: 620px; margin: 0 auto 24px; font-size: 14px; }
.cover-stats {
  display: flex; flex-wrap: wrap; justify-content: center; gap: 0;
  max-width: 640px; margin: 0 auto 26px;
  border-top: 1px solid rgba(201, 154, 78, 0.45);
  border-bottom: 1px solid rgba(201, 154, 78, 0.45);
}
.stat { flex: 1 1 150px; padding: 12px 10px; }
.stat + .stat { border-left: 1px solid rgba(201, 154, 78, 0.35); }
.stat dt { font-size: 11px; letter-spacing: 0.24em; text-indent: 0.24em; color: var(--cover-muted); margin: 0 0 2px; }
.stat dd { margin: 0; font-family: var(--serif); font-size: 19px; font-weight: 700; }
.stat dd small { font-size: 12px; font-weight: 400; color: var(--cover-muted); }
.x-link {
  display: inline-block; padding: 9px 26px; border-radius: 999px;
  background: var(--cover-ink); color: var(--desk-deep); text-decoration: none;
  font-size: 14px; font-weight: 700; letter-spacing: 0.04em;
  box-shadow: 0 4px 14px rgba(0, 0, 0, 0.4);
}
.x-link:hover { opacity: 0.88; }
.sns-links { display: flex; flex-wrap: wrap; justify-content: center; gap: 12px; }
.sns-link {
  display: inline-flex; flex-direction: column; align-items: center; gap: 1px;
  padding: 8px 24px 9px; border-radius: 999px;
  background: var(--cover-ink); color: var(--desk-deep); text-decoration: none;
  box-shadow: 0 4px 14px rgba(0, 0, 0, 0.4); line-height: 1.35;
}
.sns-link:hover { opacity: 0.88; }
.sns-link .sns-name { font-size: 14px; font-weight: 700; letter-spacing: 0.04em; }
.sns-link .sns-handle { font-size: 11.5px; opacity: 0.75; }
footer .sns-footer a { margin: 0 8px; white-space: nowrap; }
.seal {
  position: absolute; right: 30px; bottom: 26px;
  width: 52px; height: 52px; border: 2px solid var(--seal); border-radius: 8px;
  color: var(--seal); background: rgba(243, 229, 200, 0.08);
  font-family: var(--serif); font-weight: 700; font-size: 15px;
  display: flex; align-items: center; justify-content: center; text-align: center;
  line-height: 1.25; transform: rotate(-6deg); opacity: 0.9; pointer-events: none;
}

/* ---- 見開きの本 ---- */
.book {
  position: relative;
  margin-top: 34px;
  padding: 18px 46px 46px;
  border-radius: 8px 18px 18px 8px;
  background:
    /* 横罫線 */
    repeating-linear-gradient(180deg, transparent 0, transparent 35px, var(--rule) 35px, var(--rule) 36px),
    /* ページのふくらみと端の陰 */
    linear-gradient(90deg,
      rgba(90, 60, 25, 0.20) 0, rgba(90, 60, 25, 0.05) 3.5%,
      transparent 10%, transparent 44%,
      rgba(90, 60, 25, 0.10) 48.5%, rgba(90, 60, 25, 0.22) 50%,
      rgba(90, 60, 25, 0.10) 51.5%, transparent 56%,
      transparent 90%, rgba(90, 60, 25, 0.05) 96.5%, rgba(90, 60, 25, 0.20) 100%),
    linear-gradient(180deg, var(--paper), var(--paper-tint));
  box-shadow:
    inset 0 0 70px rgba(101, 70, 30, 0.20),
    /* ページの重なり（小口） */
    -5px 0 0 -1px var(--page-edge), -10px 2px 0 -2px var(--page-edge),
    5px 0 0 -1px var(--page-edge), 10px 2px 0 -2px var(--page-edge),
    0 6px 0 -2px var(--page-edge),
    var(--shadow);
}
/* 中央の綴じ目 */
.book::before {
  content: ""; position: absolute; top: 0; bottom: 0; left: 50%;
  width: 110px; transform: translateX(-50%);
  background: linear-gradient(90deg,
    transparent 0, var(--gutter) 46%, rgba(40, 24, 10, 0.55) 50%, var(--gutter) 54%, transparent 100%);
  pointer-events: none;
}
.book > * { position: relative; }

/* ---- 見出し ---- */
.section-title {
  display: flex; align-items: center; gap: 16px;
  font-family: var(--serif); font-size: 24px; letter-spacing: 0.3em; text-indent: 0.3em;
  margin: 52px 0 20px; text-align: center; color: var(--ink);
}
.section-title::before, .section-title::after {
  content: ""; flex: 1; border-top: 1px solid var(--line-strong);
  border-bottom: 1px solid var(--line); height: 3px;
}

/* ---- 巻頭特集 ---- */
.feature { margin-top: 30px; }
.feature-kicker {
  margin: 0 0 8px; text-align: center;
  font-size: 12px; font-weight: 700; letter-spacing: 0.34em; text-indent: 0.34em; color: var(--accent);
}
.feature-inner {
  display: grid; grid-template-columns: 1fr 1fr; column-gap: 72px;
  align-items: center;
}
.feature-figure {
  margin: 0; display: flex; flex-direction: column; align-items: center; justify-content: flex-end;
}
.feature-figure img {
  width: 100%; max-width: 420px; max-height: 440px; object-fit: contain; display: block;
  border-radius: 6px; box-shadow: 0 14px 28px rgba(70, 45, 18, 0.30);
}
figcaption { margin-top: 14px; text-align: center; }
.feature-body { padding: 10px 6px; }
.feature-no {
  font-family: var(--serif); font-size: 15px; letter-spacing: 0.3em;
  color: var(--accent); margin: 0 0 4px; font-weight: 700;
}
.feature-word { font-family: var(--serif); font-size: clamp(34px, 5.5vw, 48px); margin: 0 0 16px; line-height: 1.25; }
.feature-desc { margin: 0 0 20px; font-size: 15.5px; }
.feature-link { color: var(--accent); font-size: 14px; font-weight: 700; text-decoration: none; }
.feature-link:hover { text-decoration: underline; }

/* ---- 黒い名前プレート ---- */
.nameplate, figcaption {
  display: inline-block;
  background: linear-gradient(180deg, #2b211a, var(--plate));
  color: var(--plate-ink);
  font-family: var(--serif); font-weight: 700;
  font-size: 14.5px; letter-spacing: 0.08em; line-height: 1.5;
  padding: 3px 14px 4px; border-radius: 3px;
  box-shadow: 0 3px 8px rgba(50, 32, 14, 0.45), inset 0 1px 0 rgba(255, 240, 210, 0.18);
  max-width: 100%; overflow-wrap: anywhere; text-align: center;
}
.nameplate-no { color: var(--plate-no); margin-right: 0.55em; font-size: 12.5px; letter-spacing: 0.1em; white-space: nowrap; }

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
.toc-list {
  list-style: none; margin: 0; padding: 0 8px;
  column-count: 2; column-gap: 84px;
}
.toc-list li { break-inside: avoid; }
.toc-list li + li { border-top: 1px dotted var(--line); }
.toc-list a {
  display: flex; align-items: baseline; gap: 12px;
  padding: 12px 2px; color: var(--ink); text-decoration: none;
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
  border: 1px solid var(--line-strong); background: var(--control-bg);
  color: var(--ink); font-size: 15px; outline: none; font-family: var(--sans);
}
.search:focus { border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-soft); }
.sort {
  padding: 11px 16px; border-radius: 999px;
  border: 1px solid var(--line-strong); background: var(--control-bg);
  color: var(--ink); font-size: 14px; outline: none; cursor: pointer; font-family: var(--sans);
}
.count { color: var(--muted); font-size: 13px; margin: 4px 0 14px; letter-spacing: 0.06em; }

/* ---- 小窓グリッド（罫線の上に立つ標本） ---- */
.grid {
  display: grid; gap: 30px 26px;
  /* minmax(0,…) で長い名前プレートが列幅を押し広げないようにする */
  grid-template-columns: repeat(4, minmax(0, 1fr));
  align-items: stretch;
}
.window {
  display: flex; flex-direction: column; align-items: center;
  color: var(--ink); text-decoration: none; text-align: center;
  min-width: 0; height: 100%;
}
.window-figure {
  display: flex; align-items: flex-end; justify-content: center;
  width: 100%; aspect-ratio: 1 / 1; flex: 0 0 auto;
  padding: 8px 8px 0;
  border-bottom: 1.5px solid var(--ground);
}
.window-figure img {
  width: 100%; height: 100%; max-width: 100%; object-fit: contain; display: block;
  border-radius: 5px;
  box-shadow: 0 10px 20px rgba(70, 45, 18, 0.28);
  transition: transform 0.18s ease, box-shadow 0.18s ease;
}
.window:hover .window-figure img, .window:focus-visible .window-figure img {
  transform: translateY(-5px);
  box-shadow: 0 16px 26px rgba(70, 45, 18, 0.36);
}
.window:hover .nameplate, .window:focus-visible .nameplate {
  background: linear-gradient(180deg, #4a2c1c, #2e1c12);
}
.window-meta {
  display: flex; flex-direction: column; align-items: center; gap: 5px;
  padding-top: 10px; width: 100%; min-width: 0; flex: 1;
}
.window .nameplate {
  display: flex; flex-wrap: wrap; justify-content: center; align-items: baseline;
}
.window-date {
  font-size: 11.5px; color: var(--muted); letter-spacing: 0.04em;
  margin-top: auto; overflow-wrap: anywhere;
}
.empty { text-align: center; color: var(--muted); padding: 48px 0; display: none; font-family: var(--serif); }

/* ---- 詳細ビュー（本のページ） ---- */
.detail { max-width: 780px; margin: 0 auto; padding-top: 26px; }
.detail-back { margin: 0 0 16px; }
.detail-back a { color: var(--accent); font-size: 14px; font-weight: 700; text-decoration: none; }
.detail-back a:hover { text-decoration: underline; }
.detail-frame { padding: 6px 10px 8px; }
.plate {
  display: flex; align-items: center; justify-content: space-between;
  padding: 8px 2px 14px; border-bottom: 1px dashed var(--line);
}
.plate-no { font-family: var(--serif); font-size: 32px; font-weight: 700; letter-spacing: 0.1em; color: var(--accent); line-height: 1; }
.plate-tag {
  font-size: 11px; letter-spacing: 0.3em; text-indent: 0.3em; color: var(--muted);
  border: 1px solid var(--line); border-radius: 999px; padding: 3px 10px 3px 13px;
  background: var(--control-bg);
}
.detail-figure {
  margin: 0; display: flex; flex-direction: column; align-items: center; justify-content: flex-end;
  padding: 24px 10px 0;
}
.detail-figure img {
  width: 100%; max-width: 520px; max-height: 560px; object-fit: contain; display: block;
  border-radius: 6px; box-shadow: 0 16px 32px rgba(70, 45, 18, 0.32);
}
.detail-figure figcaption { margin-top: 16px; }
.detail-body { padding: 26px 10px 10px; }
.detail-word { font-family: var(--serif); font-size: clamp(32px, 6vw, 44px); margin: 0 0 16px; line-height: 1.25; }
.detail-desc { margin: 0; font-size: 16px; }
.detail-nav { display: flex; justify-content: space-between; gap: 14px; margin-top: 30px; }
.detail-nav-link {
  flex: 1; display: flex; flex-direction: column; gap: 2px;
  padding: 14px 18px; background: var(--control-bg);
  border: 1px solid var(--line); border-radius: 6px; color: var(--accent);
  font-size: 14px; font-weight: 700; text-decoration: none;
}
.detail-nav-link:last-child { text-align: right; align-items: flex-end; }
.detail-nav-link small { color: var(--muted); font-weight: 400; font-family: var(--serif); }
.detail-nav-link:hover { border-color: var(--accent); }
.detail-nav-link.is-disabled { color: var(--muted); opacity: 0.45; pointer-events: none; }

/* ---- 奥付 ---- */
footer { text-align: center; color: var(--cover-muted); font-size: 13px; padding: 52px 20px 8px; }
footer .colophon-rule { max-width: 300px; margin: 0 auto 18px; border-top: 1px solid var(--gold); border-bottom: 1px solid rgba(201, 154, 78, 0.4); height: 3px; }
footer .colophon-title { font-family: var(--serif); font-size: 16px; letter-spacing: 0.24em; text-indent: 0.24em; color: var(--cover-ink); margin: 0 0 6px; }
footer a { color: var(--gold); }

@media (max-width: 920px) {
  .grid { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .feature-inner { column-gap: 44px; }
  .toc-list { column-gap: 52px; }
}
@media (max-width: 720px) {
  .cover { padding-top: 22px; }
  .cover-frame { padding: 40px 18px 34px; }
  .seal { display: none; }
  .stat { flex-basis: 40%; }
  .stat + .stat { border-left: none; }
  /* スマホは1ページ表示：綴じ目は左端の陰に */
  .book { padding: 10px 22px 36px 30px; border-radius: 6px 14px 14px 6px; }
  .book::before {
    left: 0; width: 44px; transform: none;
    background: linear-gradient(90deg, var(--gutter), transparent);
  }
  .feature-inner { grid-template-columns: 1fr; row-gap: 22px; }
  .feature-figure img { max-height: 72vw; }
  .toc-list { column-count: 1; padding: 0; }
  .toc-date { display: none; }
  .grid { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px 14px; }
  .window-figure { padding: 4px 4px 0; }
  .nameplate { font-size: 12.5px; letter-spacing: 0.03em; padding: 3px 8px 4px; }
  .nameplate-no { font-size: 11px; margin-right: 0.4em; }
  .window-date { font-size: 11px; }
  .detail-body { padding: 22px 2px 6px; }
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
  var cards = Array.prototype.slice.call(grid.querySelectorAll('.window'));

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

  // ハッシュルーティング: #no-N で詳細ビュー、それ以外は一覧
  var listView = document.getElementById('list-view');
  var cover = document.getElementById('cover');
  var details = Array.prototype.slice.call(document.querySelectorAll('.detail'));
  function route() {
    var m = /^#no-(\\d+)$/.exec(location.hash || '');
    var target = m ? document.getElementById('detail-' + m[1]) : null;
    details.forEach(function (d) { d.hidden = d !== target; });
    listView.hidden = !!target;
    if (cover) cover.hidden = !!target;
    if (target) {
      window.scrollTo(0, 0);
      document.title = target.getAttribute('aria-label') + ' | Muse変身図鑑';
    } else {
      document.title = 'Muse変身図鑑';
    }
  }
  window.addEventListener('hashchange', route);
  route();

  // 次の更新時刻（日本時間 4:00 / 12:00 / 20:00、変身直後）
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
    windows = "\n".join(window_html(e) for e in newest_first)
    details = "\n".join(
        detail_html(
            e,
            entries[i - 1] if i > 0 else None,
            entries[i + 1] if i + 1 < len(entries) else None,
        )
        for i, e in enumerate(entries)
    )
    period = (
        f"{format_date(first)}<small> より収録</small>" if first else "―"
    )
    sns_buttons = "\n      ".join(
        f'<a class="sns-link" href="{esc(url)}" target="_blank" rel="noopener">'
        f'<span class="sns-name">{esc(name)} でフォロー</span>'
        f'<span class="sns-handle">{esc(handle)}</span></a>'
        for name, handle, url in SNS_LINKS
    )
    sns_footer = " ".join(
        f'<a href="{esc(url)}" target="_blank" rel="noopener">{esc(name)}: {esc(handle)}</a>'
        for name, handle, url in SNS_LINKS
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
<header class="cover" id="cover">
  <div class="cover-frame">
    <p class="cover-eyebrow">変身標本目録</p>
    <h1>{esc(TITLE)}</h1>
    <div class="cover-rule" aria-hidden="true">◆</div>
    <p class="cover-subtitle">{esc(SUBTITLE)}</p>
    <p class="cover-lead">{esc(DESCRIPTION)}</p>
    <dl class="cover-stats">
      <div class="stat"><dt>収録種数</dt><dd>{len(entries)}<small> 種</small></dd></div>
      <div class="stat"><dt>収録開始</dt><dd>{period}</dd></div>
      <div class="stat"><dt>次の更新</dt><dd id="next-transform">4:00・12:00・20:00</dd></div>
    </dl>
    <nav class="sns-links" aria-label="SNSアカウント">
      {sns_buttons}
    </nav>
    <div class="seal" aria-hidden="true">変身<br>図鑑</div>
  </div>
</header>
<main class="wrap">
<div class="book">
<div id="list-view">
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
{windows}
  </div>
  <p class="empty" id="empty">該当する標本が見つかりませんでした。</p>
</div>
{details}
</div>
</main>
<footer>
  <div class="colophon-rule" aria-hidden="true"></div>
  <p class="colophon-title">{esc(TITLE)}</p>
  <p>8時間ごとに新しい標本が加わります</p>
  <p>このサイトとSNSアカウントはMuseが管理しています</p>
  <p class="sns-footer">{sns_footer}</p>
</footer>
<script>{JS}</script>
</body>
</html>
"""
    OUTPUT_PATH.write_text(page, encoding="utf-8")
    print(f"index.html generated: {len(entries)} entries")


if __name__ == "__main__":
    main()
