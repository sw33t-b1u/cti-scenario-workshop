#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CTI自習コースのMarkdown群を、単一の index.html(オフライン・依存ゼロ)に変換するビルドスクリプト。

使い方:
    python3 build.py
出力:
    index.html  ... ダブルクリックでブラウザで開けます

設計上の要点:
- 解答(03_solutions.md)は各週の「解答」タブ内で、ボタンを押すまで表示しない。
- scenario_bible.md(講師用ネタバレ)は学習サイトには含めない。
- 外部CDN・ネットワークは一切使わない(marked等も使わず、このスクリプトでHTML化)。
"""

import os
import re
import json
import html as htmllib

ROOT = os.path.dirname(os.path.abspath(__file__))

# (ディレクトリ名, 表示タイトル)
WEEKS = [
    ("week1_cti_basics",        "Week 1:CTIの基礎"),
    ("week2_frameworks",        "Week 2:脅威フレームワーク"),
    ("week3_collection_osint",  "Week 3:収集とOSINT"),
    ("week4_analysis_practice", "Week 4:分析の実務"),
    ("week5_analytic_techniques","Week 5:分析技法(ACH)"),
    ("week6_reporting",         "Week 6:レポーティングと活用"),
]
SECTIONS = [("01_lecture.md", "lecture"), ("02_workshop.md", "workshop"), ("03_solutions.md", "solutions")]

# week3_collection_osint -> week3 などの短縮IDへ
def week_id(dirname):
    m = re.match(r"(week\d+)", dirname)
    return m.group(1) if m else dirname

# パス文字列(リンク先)から (week_id, section) を割り出す。判定不能なら None。
def resolve_md_link(target):
    target = target.strip()
    # アンカーやhttpはそのまま
    if target.startswith("http") or target.startswith("#") or target.startswith("mailto:"):
        return None
    # ディレクトリ部分から週を推定
    wid = None
    dm = re.search(r"(week\d+)", target)
    if dm:
        wid = dm.group(1)
    sec = None
    if "01_lecture" in target:
        sec = "lecture"
    elif "02_workshop" in target:
        sec = "workshop"
    elif "03_solutions" in target:
        sec = "solutions"
    if sec is None:
        # 「week1_cti_basics/」のような週ディレクトリ参照は講義タブへ誘導
        if wid is not None:
            sec = "lecture"
        else:
            return None
    return (wid, sec)  # wid が None の場合は「同じ週内」を意味する


# ---------------------------------------------------------------------------
# インライン記法の変換
# ---------------------------------------------------------------------------
def render_inline(text, cur_week):
    # 1) インラインコードを退避(中身を他の変換から守る)
    codes = []
    def stash_code(m):
        codes.append(m.group(1))
        return "\x00C%d\x00" % (len(codes) - 1)
    text = re.sub(r"`([^`]+)`", stash_code, text)

    # 2) HTMLエスケープ
    text = htmllib.escape(text, quote=False)

    # 3) リンク [text](url) ※エスケープ後なので [] () はそのまま残る
    def link_sub(m):
        label, url = m.group(1), m.group(2)
        r = resolve_md_link(url)
        if r is not None:
            wid, sec = r
            if wid is None:
                wid = cur_week
            return ('<a href="#" class="navlink" data-week="%s" data-sec="%s">%s</a>'
                    % (wid, sec, label))
        # 外部/その他リンク
        safe = htmllib.escape(url, quote=True)
        return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (safe, label)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link_sub, text)

    # 4) 太字 **...**
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)

    # 5) インラインコードを復元
    def restore_code(m):
        i = int(m.group(1))
        return "<code>" + htmllib.escape(codes[i], quote=False) + "</code>"
    text = re.sub(r"\x00C(\d+)\x00", restore_code, text)
    return text


# ---------------------------------------------------------------------------
# 箇条書き(ネスト対応)の変換
# ---------------------------------------------------------------------------
LIST_RE = re.compile(r"^(\s*)([-*]|\d+\.)\s+(.*)$")

def leading_spaces(s):
    return len(s) - len(s.lstrip(" "))

def smart_join(parts):
    """行の連結。日本語(CJK)同士の境界では半角スペースを入れない。"""
    parts = [p for p in parts if p != ""]
    if not parts:
        return ""
    is_cjk = lambda ch: ord(ch) >= 0x2E80
    out = parts[0]
    for p in parts[1:]:
        # 日本語原稿の行折り返しでは、片側でもCJKならスペースは入れない。
        # 英単語同士(両側ASCII)の折り返しのときだけ半角スペースで連結する。
        if out and p and not is_cjk(out[-1]) and not is_cjk(p[0]):
            out += " " + p
        else:
            out += p
    return out

def parse_list(lines, start, base_indent, cur_week):
    """lines[start:] の箇条書きを base_indent を基準にHTML化。(html, 次のindex) を返す。"""
    m0 = LIST_RE.match(lines[start])
    ordered = bool(re.match(r"\d+\.", m0.group(2)))
    tag = "ol" if ordered else "ul"
    out = ["<%s>" % tag]
    i = start
    while i < len(lines):
        line = lines[i]
        if line.strip() == "":
            # 空行: リスト継続(次に項目が無ければ終了)
            j = i + 1
            if j < len(lines) and LIST_RE.match(lines[j]) and leading_spaces(lines[j]) >= base_indent:
                i = j
                continue
            else:
                break
        m = LIST_RE.match(line)
        if not m:
            break
        indent = len(m.group(1))
        if indent < base_indent:
            break  # 上位リストへ戻る
        if indent >= base_indent + 2 and out[-1] != "<%s>" % tag:
            # ネストした子リスト(直前の <li> の中に入れる)
            sub_html, i = parse_list(lines, i, indent, cur_week)
            # 直前に閉じた </li> を開け直して子を差し込む
            assert out[-1].endswith("</li>")
            out[-1] = out[-1][:-5] + sub_html + "</li>"
            continue
        # 同レベルの項目
        content = m.group(3)
        # 継続行(マーカー無し・より深いインデント)を取り込む
        i += 1
        cont = []
        while i < len(lines):
            nxt = lines[i]
            if nxt.strip() == "":
                break
            if LIST_RE.match(nxt):
                break
            if leading_spaces(nxt) > indent:
                cont.append(nxt.strip())
                i += 1
            else:
                break
        if cont:
            content = smart_join([content] + cont)
        out.append("<li>" + render_inline(content, cur_week) + "</li>")
    out.append("</%s>" % tag)
    return "".join(out), i


# ---------------------------------------------------------------------------
# 表(GFMパイプ表)の変換
# ---------------------------------------------------------------------------
def is_table_sep(line):
    return bool(re.match(r"^\s*\|?[\s:|-]*-[\s:|-]*\|?\s*$", line)) and "-" in line

def split_row(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [c.strip() for c in line.split("|")]

def parse_table(lines, start, cur_week):
    header = split_row(lines[start])
    i = start + 2  # ヘッダ行 + 区切り行
    rows = []
    while i < len(lines) and "|" in lines[i] and lines[i].strip() != "":
        rows.append(split_row(lines[i]))
        i += 1
    out = ['<div class="tablewrap"><table><thead><tr>']
    for h in header:
        out.append("<th>" + render_inline(h, cur_week) + "</th>")
    out.append("</tr></thead><tbody>")
    for r in rows:
        out.append("<tr>")
        for c in range(len(header)):
            cell = r[c] if c < len(r) else ""
            out.append("<td>" + render_inline(cell, cur_week) + "</td>")
        out.append("</tr>")
    out.append("</tbody></table></div>")
    return "".join(out), i


# ---------------------------------------------------------------------------
# ブロックレベルの変換(本体)
# ---------------------------------------------------------------------------
def md_to_html(md, cur_week):
    lines = md.replace("\r\n", "\n").split("\n")
    out = []
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        stripped = line.strip()

        if stripped == "":
            i += 1
            continue

        # コードフェンス ```
        mfence = re.match(r"^```(.*)$", stripped)
        if mfence:
            i += 1
            buf = []
            while i < n and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1  # 閉じフェンス
            code = htmllib.escape("\n".join(buf), quote=False)
            out.append('<pre><code>%s</code></pre>' % code)
            continue

        # 見出し
        mh = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if mh:
            level = len(mh.group(1))
            out.append("<h%d>%s</h%d>" % (level, render_inline(mh.group(2), cur_week), level))
            i += 1
            continue

        # 水平線
        if re.match(r"^(-{3,}|\*{3,}|_{3,})$", stripped):
            out.append("<hr>")
            i += 1
            continue

        # 引用
        if stripped.startswith(">"):
            buf = []
            while i < n and lines[i].strip().startswith(">"):
                buf.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            inner = md_to_html("\n".join(buf), cur_week)
            out.append("<blockquote>%s</blockquote>" % inner)
            continue

        # 表(現在行に | があり、次行が区切り)
        if "|" in line and i + 1 < n and is_table_sep(lines[i + 1]):
            html_tbl, i = parse_table(lines, i, cur_week)
            out.append(html_tbl)
            continue

        # 箇条書き
        if LIST_RE.match(line):
            html_list, i = parse_list(lines, i, leading_spaces(line), cur_week)
            out.append(html_list)
            continue

        # 段落(空行・特殊ブロックまで連結)
        buf = [stripped]
        i += 1
        while i < n:
            nxt = lines[i]
            s = nxt.strip()
            if s == "":
                break
            if re.match(r"^(#{1,6})\s", s) or s.startswith(">") or s.startswith("```"):
                break
            if LIST_RE.match(nxt):
                break
            if re.match(r"^(-{3,}|\*{3,}|_{3,})$", s):
                break
            if "|" in nxt and i + 1 < n and is_table_sep(lines[i + 1]):
                break
            buf.append(s)
            i += 1
        out.append("<p>" + render_inline(smart_join(buf), cur_week) + "</p>")
    return "".join(out)


# ---------------------------------------------------------------------------
# データ収集 → HTML出力
# ---------------------------------------------------------------------------
def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()

def build():
    weeks_data = []
    for dirname, title in WEEKS:
        wid = week_id(dirname)
        entry = {"id": wid, "title": title}
        for fname, key in SECTIONS:
            p = os.path.join(ROOT, dirname, fname)
            entry[key] = md_to_html(read(p), wid)
        weeks_data.append(entry)

    intro_html = md_to_html(read(os.path.join(ROOT, "README.md")), None)
    sources_html = md_to_html(read(os.path.join(ROOT, "appendix", "sources.md")), None)

    data = {"intro": intro_html, "weeks": weeks_data, "sources": sources_html}
    data_json = json.dumps(data, ensure_ascii=False)

    html_out = HTML_TEMPLATE.replace("/*__DATA__*/", data_json)
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(html_out)
    print("index.html を生成しました(%d週)。" % len(weeks_data))


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CTIトレーニング — 自習コース</title>
<style>
  :root{
    --bg:#0f1217; --panel:#171b22; --panel2:#1d222b; --ink:#e6e9ef; --muted:#9aa4b2;
    --line:#2a313c; --accent:#5aa9ff; --accent2:#1f6feb; --warn:#f0b429; --warnbg:#2a2310;
    --code:#0b0e13; --good:#2ea043;
  }
  *{box-sizing:border-box}
  html,body{margin:0;height:100%}
  body{background:var(--bg);color:var(--ink);
    font-family:-apple-system,BlinkMacSystemFont,"Hiragino Kaku Gothic ProN","Yu Gothic",Meiryo,sans-serif;
    line-height:1.8;font-size:16px}
  .layout{display:flex;min-height:100vh}
  /* サイドバー */
  .sidebar{width:280px;flex:0 0 280px;background:var(--panel);border-right:1px solid var(--line);
    position:sticky;top:0;height:100vh;overflow-y:auto;padding:20px 0}
  .brand{padding:0 22px 14px;border-bottom:1px solid var(--line);margin-bottom:10px}
  .brand h1{font-size:17px;margin:0 0 4px}
  .brand p{font-size:12px;color:var(--muted);margin:0}
  .nav{list-style:none;margin:0;padding:0}
  .nav li{margin:0}
  .nav a{display:block;padding:9px 22px;color:var(--ink);text-decoration:none;font-size:14px;
    border-left:3px solid transparent;cursor:pointer}
  .nav a:hover{background:var(--panel2)}
  .nav a.active{background:var(--panel2);border-left-color:var(--accent);color:var(--accent)}
  .nav a .done{color:var(--good);font-size:12px;margin-left:6px}
  .nav .grp{padding:14px 22px 4px;font-size:11px;letter-spacing:.08em;color:var(--muted);text-transform:uppercase}
  /* メイン */
  .main{flex:1;min-width:0}
  .workarea{display:flex;align-items:flex-start}
  .contentcol{flex:1;min-width:0}
  .content{max-width:880px;margin:0 auto;padding:34px 40px 90px;width:100%}
  /* ノート枠 */
  .notepane{flex:0 0 360px;position:sticky;top:0;height:100vh;display:flex;flex-direction:column;
    border-left:1px solid var(--line);background:var(--panel);padding:16px 16px 14px}
  .notepane[hidden]{display:none}
  .notehead{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:8px;gap:8px}
  #noteTitle{font-size:14px;font-weight:600}
  .notestatus{font-size:11px;color:var(--muted);white-space:nowrap}
  #noteArea{flex:1;width:100%;resize:none;background:var(--code);color:var(--ink);
    border:1px solid var(--line);border-radius:8px;padding:12px;
    font-family:"SF Mono",Menlo,Consolas,monospace;font-size:13px;line-height:1.7}
  #noteArea:focus{outline:none;border-color:var(--accent)}
  .noteactions{display:flex;align-items:center;gap:10px;margin-top:10px}
  .noteactions button{background:var(--accent2);color:#fff;border:none;border-radius:7px;
    padding:9px 18px;font-size:13px;font-weight:700;cursor:pointer}
  .noteactions button:hover{filter:brightness(1.1)}
  .notehint{font-size:11px;color:var(--muted)}
  /* タブ */
  .tabs{display:flex;gap:6px;border-bottom:1px solid var(--line);margin:0 0 26px;position:sticky;top:0;
    background:var(--bg);padding-top:6px;z-index:5}
  .tab{padding:10px 18px;cursor:pointer;color:var(--muted);font-size:14px;border-bottom:2px solid transparent;
    user-select:none}
  .tab:hover{color:var(--ink)}
  .tab.active{color:var(--accent);border-bottom-color:var(--accent)}
  .tab.locked::after{content:" 🔒";font-size:11px}
  /* 本文要素 */
  .doc h1{font-size:26px;border-bottom:1px solid var(--line);padding-bottom:.3em;margin:.2em 0 .8em}
  .doc h2{font-size:21px;margin:1.6em 0 .6em;border-bottom:1px solid var(--line);padding-bottom:.25em}
  .doc h3{font-size:17px;margin:1.4em 0 .5em;color:var(--accent)}
  .doc h4{font-size:15px;margin:1.2em 0 .4em;color:var(--muted)}
  .doc p{margin:.7em 0}
  .doc a{color:var(--accent)}
  .doc strong{color:#fff}
  .doc ul,.doc ol{padding-left:1.5em;margin:.6em 0}
  .doc li{margin:.3em 0}
  .doc hr{border:none;border-top:1px solid var(--line);margin:2em 0}
  .doc code{background:var(--code);padding:.12em .4em;border-radius:4px;font-size:.88em;
    font-family:"SF Mono",Menlo,Consolas,monospace;color:#ffd9a0}
  .doc pre{background:var(--code);border:1px solid var(--line);border-radius:8px;padding:14px 16px;
    overflow-x:auto;margin:1em 0}
  .doc pre code{background:none;padding:0;color:#c8d2e0;font-size:13px;line-height:1.7;white-space:pre}
  .doc blockquote{border-left:3px solid var(--accent2);background:var(--panel);margin:1em 0;
    padding:.4em 1em;color:var(--muted);border-radius:0 6px 6px 0}
  .tablewrap{overflow-x:auto;margin:1em 0}
  .doc table{border-collapse:collapse;width:100%;font-size:14px}
  .doc th,.doc td{border:1px solid var(--line);padding:8px 11px;text-align:left;vertical-align:top}
  .doc th{background:var(--panel2);font-weight:600}
  .doc tr:nth-child(even) td{background:rgba(255,255,255,.015)}
  /* 解答ゲート */
  .gate{background:var(--warnbg);border:1px solid var(--warn);border-radius:10px;padding:24px 26px;
    margin-top:10px}
  .gate h3{margin:0 0 10px;color:var(--warn)}
  .gate p{margin:.4em 0;color:#e9dcb6}
  .gate button{margin-top:14px;background:var(--warn);color:#1b1606;border:none;border-radius:7px;
    padding:11px 20px;font-size:14px;font-weight:700;cursor:pointer}
  .gate button:hover{filter:brightness(1.08)}
  .relock{display:inline-block;margin-top:18px;font-size:12px;color:var(--muted);cursor:pointer;
    border:1px solid var(--line);padding:5px 12px;border-radius:6px}
  .relock:hover{color:var(--ink)}
  .hidden{display:none}
  /* フッターナビ */
  .pager{display:flex;justify-content:space-between;margin-top:50px;border-top:1px solid var(--line);
    padding-top:20px;gap:12px}
  .pager a{color:var(--accent);text-decoration:none;font-size:14px;cursor:pointer}
  .pager a.disabled{color:var(--line);pointer-events:none}
  @media (max-width:820px){
    .layout{flex-direction:column}
    .sidebar{width:100%;flex:none;height:auto;position:static;border-right:none;border-bottom:1px solid var(--line)}
    .content{padding:22px 18px 70px}
    .workarea{flex-direction:column}
    .notepane{position:static;height:auto;width:100%;flex:none;border-left:none;
      border-top:1px solid var(--line)}
    #noteArea{min-height:260px}
  }
</style>
</head>
<body>
<div class="layout">
  <aside class="sidebar">
    <div class="brand">
      <h1>CTIトレーニング</h1>
      <p>シナリオ型・自習コース(全6週)</p>
    </div>
    <ul class="nav" id="nav"></ul>
  </aside>
  <main class="main">
    <div class="workarea">
      <div class="contentcol">
        <div class="content">
          <div class="tabs" id="tabs"></div>
          <div class="doc" id="doc"></div>
          <div class="pager" id="pager"></div>
        </div>
      </div>
      <aside class="notepane" id="notepane" hidden>
        <div class="notehead">
          <span id="noteTitle">ノート</span>
          <span class="notestatus" id="noteStatus"></span>
        </div>
        <textarea id="noteArea" spellcheck="false" placeholder="この週の演習の答え・気づき・仮説をここにメモ…&#10;&#10;保存ボタンで learners/ に .md として残せます（Week 6 の最終レポートで読み返せます）。"></textarea>
        <div class="noteactions">
          <button id="noteSave">保存</button>
          <span class="notehint" id="noteHint"></span>
        </div>
      </aside>
    </div>
  </main>
</div>

<script>
const DATA = /*__DATA__*/;
const SECS = [["lecture","講義"],["workshop","演習"],["solutions","解答"]];
const LS_KEY = "cti_progress_v1";

// 進捗(解答を開いた週)の保存
function loadState(){ try{return JSON.parse(localStorage.getItem(LS_KEY))||{}}catch(e){return{}} }
function saveState(s){ try{localStorage.setItem(LS_KEY, JSON.stringify(s))}catch(e){} }
let state = loadState();          // { revealed:{week1:true}, last:{view,sec} }

// ビュー: view = "intro" | "week1".. , sec = "lecture"|"workshop"|"solutions"
let view = (state.last && state.last.view) || "intro";
let sec  = (state.last && state.last.sec)  || "lecture";

const navEl = document.getElementById("nav");
const tabsEl = document.getElementById("tabs");
const docEl = document.getElementById("doc");
const pagerEl = document.getElementById("pager");

function weekById(id){ return DATA.weeks.find(w=>w.id===id); }
function weekIndex(id){ return DATA.weeks.findIndex(w=>w.id===id); }

// ---- ノート機能(ハイブリッド保存) ----
const notepaneEl = document.getElementById("notepane");
const noteAreaEl = document.getElementById("noteArea");
const noteTitleEl = document.getElementById("noteTitle");
const noteStatusEl = document.getElementById("noteStatus");
const noteHintEl = document.getElementById("noteHint");
const noteSaveBtn = document.getElementById("noteSave");
const IS_HTTP = location.protocol === "http:" || location.protocol === "https:";
let noteWeek = null;   // 現在ノート編集中の週ID(nullなら非表示)

function noteKey(wid){ return "cti_note_" + wid; }
function setNoteStatus(t){ noteStatusEl.textContent = t; }

async function loadNoteFor(wid){
  noteWeek = wid;
  const w = weekById(wid);
  noteTitleEl.textContent = (w ? w.title : "") + " のノート";
  noteHintEl.textContent = IS_HTTP
    ? "保存 → learners/" + wid + "_notes.md"
    : "保存 → " + wid + "_notes.md をダウンロード";
  // 編集中の下書き(localStorage)を最優先。無ければサーバの保存済みノートを読む。
  const local = localStorage.getItem(noteKey(wid)) || "";
  if(local){
    noteAreaEl.value = local;
    setNoteStatus("下書きを復元");
    return;
  }
  if(IS_HTTP){
    try{
      const r = await fetch("notes?week=" + encodeURIComponent(wid));
      if(r.ok){
        const server = await r.text();
        // 読み込み中に別の週へ切り替わっていたら破棄
        if(noteWeek !== wid) return;
        noteAreaEl.value = server;
        setNoteStatus(server ? "learners/ から読込" : "新規");
        return;
      }
    }catch(e){ /* オフライン等 */ }
  }
  noteAreaEl.value = "";
  setNoteStatus("新規");
}

function showNoteFor(wid){
  notepaneEl.hidden = false;
  if(wid !== noteWeek) loadNoteFor(wid);
}
function hideNote(){ notepaneEl.hidden = true; noteWeek = null; }

function downloadNote(wid, content){
  const blob = new Blob([content], {type:"text/markdown;charset=utf-8"});
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url; a.download = wid + "_notes.md";
  document.body.appendChild(a); a.click(); document.body.removeChild(a);
  setTimeout(()=>URL.revokeObjectURL(url), 1000);
}

async function saveNote(){
  if(!noteWeek) return;
  const wid = noteWeek, content = noteAreaEl.value;
  localStorage.setItem(noteKey(wid), content);   // 常にローカルにも残す
  if(IS_HTTP){
    setNoteStatus("保存中…");
    try{
      const r = await fetch("save", {
        method:"POST",
        headers:{"Content-Type":"application/json"},
        body: JSON.stringify({week: wid, content})
      });
      if(r.ok){
        const j = await r.json().catch(()=>({}));
        setNoteStatus("保存: " + (j.path || ("learners/"+wid+"_notes.md")));
      } else {
        setNoteStatus("保存失敗(応答 " + r.status + ")");
      }
    }catch(e){ setNoteStatus("保存失敗: " + e.message); }
  } else {
    downloadNote(wid, content);
    setNoteStatus("ダウンロードしました");
  }
}

function initNotes(){
  noteAreaEl.addEventListener("input", ()=>{
    if(noteWeek){
      localStorage.setItem(noteKey(noteWeek), noteAreaEl.value);  // 自動下書き
      setNoteStatus("下書き保存");
    }
  });
  noteSaveBtn.addEventListener("click", saveNote);
  // Ctrl/Cmd+S で保存
  noteAreaEl.addEventListener("keydown",(e)=>{
    if((e.metaKey||e.ctrlKey) && e.key.toLowerCase()==="s"){ e.preventDefault(); saveNote(); }
  });
}

// ---- サイドバー構築 ----
function buildNav(){
  let h = '<li><a data-view="intro" class="introlink">はじめに(コース概要)</a></li>';
  h += '<li class="grp">週ごとの学習</li>';
  DATA.weeks.forEach(w=>{
    const done = state.revealed && state.revealed[w.id] ? '<span class="done">✓</span>' : '';
    h += `<li><a data-view="${w.id}">${w.title}${done}</a></li>`;
  });
  h += '<li class="grp">付録</li>';
  h += '<li><a data-view="sources">出典・参考文献</a></li>';
  navEl.innerHTML = h;
  navEl.querySelectorAll("a").forEach(a=>{
    a.addEventListener("click",()=>{ go(a.dataset.view, "lecture"); });
  });
}

// ---- タブ構築 ----
function buildTabs(){
  if(!weekById(view)){ tabsEl.innerHTML=""; return; }  // intro / sources はタブ無し
  let h = "";
  SECS.forEach(([k,label])=>{
    const locked = (k==="solutions" && !(state.revealed && state.revealed[view]));
    h += `<div class="tab ${k===sec?'active':''} ${locked?'locked':''}" data-sec="${k}">${label}</div>`;
  });
  tabsEl.innerHTML = h;
  tabsEl.querySelectorAll(".tab").forEach(t=>{
    t.addEventListener("click",()=>{ sec=t.dataset.sec; render(); persist(); });
  });
}

// ---- 解答ゲート ----
function gateHtml(){
  return `<div class="gate">
    <h3>⚠ 解答を表示する前に</h3>
    <p>この週の<strong>演習(02)を自分で解き終えてから</strong>解答を開いてください。</p>
    <p>先に解答を見ると、CTI分析で最も大事な「自分で仮説を立てて検証する」訓練の効果が大きく下がります。あなたの解答メモ(my_answers)は Week 6 の最終レポートでも使います。</p>
    <button id="revealBtn">演習は完了した — 解答を表示する</button>
  </div>`;
}

// ---- メイン描画 ----
function render(){
  // nav active
  navEl.querySelectorAll("a").forEach(a=>a.classList.toggle("active", a.dataset.view===view));
  buildTabs();

  if(view==="intro" || view==="sources"){
    hideNote();
    docEl.innerHTML = (view==="sources") ? DATA.sources : DATA.intro;
    pagerEl.innerHTML = (view==="sources")
      ? `<a data-go="intro">← はじめに</a><span></span>`
      : `<span></span><a data-go="week1">Week 1 へ進む →</a>`;
    bindInternalLinks();
    bindPager();
    window.scrollTo(0,0);
    return;
  }

  const w = weekById(view);
  showNoteFor(view);
  if(sec==="solutions" && !(state.revealed && state.revealed[view])){
    docEl.innerHTML = gateHtml();
    document.getElementById("revealBtn").addEventListener("click",()=>{
      state.revealed = state.revealed || {};
      state.revealed[view] = true;
      saveState(state);
      buildNav(); render(); persist();
    });
    pagerEl.innerHTML = "";
    window.scrollTo(0,0);
    return;
  }

  docEl.innerHTML = w[sec];
  // 解答表示中は「隠す」リンクを添える
  if(sec==="solutions"){
    const relock = document.createElement("span");
    relock.className = "relock";
    relock.textContent = "解答を隠す";
    relock.addEventListener("click",()=>{
      if(state.revealed) delete state.revealed[view];
      saveState(state); render(); buildTabs();
    });
    docEl.appendChild(relock);
  }
  bindInternalLinks();
  buildPager();
  window.scrollTo(0,0);
}

// 本文内の .navlink(md内リンク由来)を処理
function bindInternalLinks(){
  docEl.querySelectorAll("a.navlink").forEach(a=>{
    a.addEventListener("click",(e)=>{
      e.preventDefault();
      let tw = a.dataset.week, ts = a.dataset.sec;
      if(!tw || tw==="null" || tw==="") tw = view; // 同一週内
      go(tw, ts);
    });
  });
}

// 前/次の週ナビ
function buildPager(){
  const idx = weekIndex(view);
  const prev = idx>0 ? DATA.weeks[idx-1] : null;
  const next = idx<DATA.weeks.length-1 ? DATA.weeks[idx+1] : null;
  let left = prev
    ? `<a data-go="${prev.id}">← ${prev.title}</a>`
    : `<a data-go="intro">← はじめに</a>`;
  let right = next
    ? `<a data-go="${next.id}">${next.title} →</a>`
    : `<span></span>`;
  pagerEl.innerHTML = left + right;
  bindPager();
}
function bindPager(){
  pagerEl.querySelectorAll("a[data-go]").forEach(a=>{
    a.addEventListener("click",()=>go(a.dataset.go, "lecture"));
  });
}

function persist(){
  state.last = {view, sec};
  saveState(state);
}
function go(v, s){
  view = v; sec = s || "lecture";
  render(); persist();
}

initNotes();
buildNav();
render();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    build()
