#!/usr/bin/env python3
"""
Builds a 100% self-contained, zero-CDN standalone index.html eBook Reader
optimized for GitHub Pages (with Light, Sepia, and Dark Kindle reading themes).
"""
import json
import pathlib

CHAPTERS_JSON = pathlib.Path("/home/antigravity/speak-like-a-leader/scripts/chapters.json")
OUT_HTML = pathlib.Path("/home/antigravity/speak-like-a-leader/index.html")

TEMPLATE = r"""<!DOCTYPE html>
<html lang="en" data-theme="sepia">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Speak Like a Leader — Padhne Wali Nahi, Bolne Wali Book</title>
  <meta name="description" content="Speak Like a Leader — Action-First Leadership Playbook in Hinglish. Read online or download EPUB." />
  <style>
    :root, [data-theme="light"] {
      --bg: #ffffff;
      --sidebar: #f8fafc;
      --card: #f8fafc;
      --surface-2: #f1f5f9;
      --border: #e2e8f0;
      --fg: #0f172a;
      --muted: #475569;
      --placeholder: #94a3b8;
      --primary: #b45309;
      --primary-fg: #ffffff;
      --warning: #d97706;
      --gate-bg: #fffbeb;
      --code-fg: #9a3412;
      --shadow: 0 4px 20px rgba(15, 23, 42, 0.06);
    }
    [data-theme="sepia"] {
      --bg: #fbf7ef;
      --sidebar: #f4eee1;
      --card: #f6f0e4;
      --surface-2: #ece3d2;
      --border: #dfd4be;
      --fg: #2b2318;
      --muted: #6b5c47;
      --placeholder: #9b8c74;
      --primary: #9a4408;
      --primary-fg: #fffcf7;
      --warning: #b45309;
      --gate-bg: #fef3dc;
      --code-fg: #7c2d12;
      --shadow: 0 4px 20px rgba(43, 35, 24, 0.06);
    }
    [data-theme="dark"] {
      --bg: #121215;
      --sidebar: #18181c;
      --card: #1b1b20;
      --surface-2: #24242b;
      --border: #2e2e38;
      --fg: #ececf1;
      --muted: #a1a1b0;
      --placeholder: #6b6b7a;
      --primary: #f59e0b;
      --primary-fg: #181208;
      --warning: #fbbf24;
      --gate-bg: #241d12;
      --code-fg: #fcd34d;
      --shadow: 0 4px 24px rgba(0, 0, 0, 0.35);
    }

    *, *::before, *::after { box-sizing: border-box; }
    html, body {
      margin: 0;
      padding: 0;
      background: var(--bg);
      color: var(--fg);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
      -webkit-font-smoothing: antialiased;
      transition: background-color 0.2s ease, color 0.2s ease;
    }

    .app { min-height: 100vh; display: flex; flex-direction: column; }

    /* Header */
    .topbar {
      position: sticky;
      top: 0;
      z-index: 30;
      background: var(--card);
      border-bottom: 1px solid var(--border);
    }
    .progress-track { height: 3px; background: var(--surface-2); width: 100%; }
    .progress-fill { height: 100%; background: var(--primary); width: 0%; transition: width 0.25s ease; }
    .topbar-inner {
      max-width: 1280px;
      margin: 0 auto;
      padding: 10px 16px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
    }
    .topbar-left { display: flex; align-items: center; gap: 10px; min-width: 0; }
    .topbar-right { display: flex; align-items: center; gap: 8px; flex-shrink: 0; }
    .title-wrap { min-width: 0; }
    .header-title { font-size: 14px; font-weight: 700; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .header-meta { font-size: 12px; color: var(--muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

    /* Buttons */
    .btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      padding: 7px 12px;
      border-radius: 10px;
      border: 1px solid var(--border);
      background: var(--bg);
      color: var(--fg);
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
      text-decoration: none;
      transition: opacity 0.15s ease, background-color 0.15s ease;
    }
    .btn:hover { background: var(--surface-2); }
    .btn:disabled { opacity: 0.4; cursor: not-allowed; }
    .btn-primary {
      background: var(--primary);
      color: var(--primary-fg);
      border-color: transparent;
    }
    .btn-primary:hover { background: var(--primary); opacity: 0.9; }
    .btn-lg { padding: 11px 20px; font-size: 14px; border-radius: 12px; }
    .badge-pill {
      display: inline-block;
      padding: 2px 7px;
      border-radius: 999px;
      background: var(--bg);
      color: var(--fg);
      font-size: 11px;
      font-family: ui-monospace, monospace;
    }
    .hidden { display: none !important; }

    /* Popover */
    .popover-wrap { position: relative; }
    .popover {
      position: absolute;
      right: 0;
      top: calc(100% + 8px);
      width: 260px;
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 16px;
      box-shadow: var(--shadow);
      z-index: 60;
      display: flex;
      flex-direction: column;
      gap: 14px;
    }
    .pop-label { font-size: 12px; font-weight: 600; color: var(--muted); margin-bottom: 6px; display: flex; justify-content: space-between; }
    .grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }
    .grid-3 { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 6px; }
    .seg-btn {
      padding: 7px 8px;
      border-radius: 8px;
      border: 1px solid var(--border);
      background: var(--bg);
      color: var(--fg);
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
    }
    .seg-btn.active {
      background: var(--primary);
      color: var(--primary-fg);
      border-color: transparent;
    }

    /* Main Shell */
    .shell {
      flex: 1;
      display: flex;
      position: relative;
      max-width: 1280px;
      width: 100%;
      margin: 0 auto;
    }
    .backdrop {
      position: fixed;
      inset: 0;
      background: rgba(0, 0, 0, 0.45);
      z-index: 35;
    }

    /* Sidebar TOC */
    .toc-sidebar {
      width: 280px;
      flex-shrink: 0;
      background: var(--sidebar);
      border-right: 1px solid var(--border);
      position: sticky;
      top: 57px;
      height: calc(100vh - 57px);
      overflow-y: auto;
    }
    .toc-header {
      padding: 14px 16px;
      border-bottom: 1px solid var(--border);
      display: flex;
      align-items: center;
      justify-content: space-between;
    }
    .toc-kicker { font-size: 11px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.08em; color: var(--primary); }
    .toc-sub { font-size: 12px; color: var(--muted); margin-top: 2px; }
    .toc-list { padding: 8px; display: flex; flex-direction: column; gap: 4px; }
    .toc-item {
      width: 100%;
      text-align: left;
      padding: 10px 12px;
      border-radius: 10px;
      border: none;
      background: transparent;
      color: var(--fg);
      cursor: pointer;
      transition: background-color 0.15s ease;
    }
    .toc-item:hover { background: var(--surface-2); }
    .toc-item.active { background: var(--primary); color: var(--primary-fg); }
    .toc-item-top { display: flex; justify-content: space-between; align-items: center; font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; color: var(--muted); }
    .toc-item.active .toc-item-top { color: var(--primary-fg); opacity: 0.9; }
    .toc-item-title { font-size: 13px; font-weight: 600; margin-top: 3px; line-height: 1.35; }

    /* Reader Main */
    .reader-main {
      flex: 1;
      min-width: 0;
      padding: 28px 20px 64px;
    }
    @media (min-width: 640px) { .reader-main { padding: 40px 44px 72px; } }
    .book-page { max-width: 700px; margin: 0 auto; }
    .book-serif { font-family: Georgia, Cambria, "Times New Roman", Times, serif; }

    /* Cover */
    .cover-card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 20px;
      padding: 40px 24px;
      text-align: center;
      box-shadow: var(--shadow);
    }
    @media (min-width: 640px) { .cover-card { padding: 56px 48px; } }
    .cover-pill {
      display: inline-block;
      padding: 5px 14px;
      border-radius: 999px;
      background: var(--surface-2);
      color: var(--primary);
      font-size: 11px;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 0.1em;
    }
    .cover-title {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      font-size: clamp(28px, 6vw, 46px);
      font-weight: 900;
      letter-spacing: -0.02em;
      margin: 18px 0 8px;
      line-height: 1.1;
    }
    .cover-subtitle {
      font-size: 20px;
      font-style: italic;
      color: var(--primary);
      margin: 0 0 16px;
    }
    .cover-desc {
      max-width: 480px;
      margin: 0 auto 20px;
      font-size: 15px;
      line-height: 1.65;
      color: var(--muted);
    }
    .cover-stats {
      display: flex;
      flex-wrap: wrap;
      justify-content: center;
      gap: 12px;
      font-size: 13px;
      color: var(--muted);
      margin-bottom: 24px;
    }
    .cover-actions { display: flex; flex-wrap: wrap; justify-content: center; gap: 10px; }
    .jump-heading {
      font-size: 12px;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--muted);
      margin: 32px 0 12px;
    }
    .jump-grid { display: grid; grid-template-columns: 1fr; gap: 10px; }
    @media (min-width: 640px) { .jump-grid { grid-template-columns: 1fr 1fr; } }
    .jump-card {
      text-align: left;
      padding: 14px 16px;
      border-radius: 14px;
      border: 1px solid var(--border);
      background: var(--card);
      color: var(--fg);
      cursor: pointer;
      transition: border-color 0.15s ease;
    }
    .jump-card:hover { border-color: var(--primary); }
    .jump-card-top { display: flex; justify-content: space-between; font-size: 11px; color: var(--muted); }
    .jump-card-badge { font-weight: 800; text-transform: uppercase; letter-spacing: 0.06em; color: var(--primary); }
    .jump-card-title { font-size: 14px; font-weight: 700; margin-top: 4px; line-height: 1.35; }

    /* Chapter Typography */
    .chapter-head {
      margin-bottom: 28px;
      padding-bottom: 20px;
      border-bottom: 1px solid var(--border);
    }
    .chapter-head-top {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
      font-size: 12px;
    }
    .chapter-badge { font-weight: 800; text-transform: uppercase; letter-spacing: 0.1em; color: var(--primary); }
    .chapter-meta { color: var(--muted); }
    .chapter-title {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      font-size: clamp(24px, 4vw, 34px);
      font-weight: 800;
      letter-spacing: -0.02em;
      margin: 8px 0 6px;
      line-height: 1.2;
    }
    .chapter-subtitle { font-size: 16px; font-style: italic; color: var(--muted); margin: 0; }

    /* Book Content Styling (works cleanly with existing generated HTML classes) */
    .book-content h1, .book-content h2, .book-content h3, .book-content h4 {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      color: var(--fg);
      line-height: 1.3;
    }
    .book-content h2 { font-size: 1.3em; font-weight: 800; margin: 2em 0 0.7em; }
    .book-content h3 { font-size: 1.08em; font-weight: 700; margin: 1.5em 0 0.5em; }
    .book-content p { margin: 0.9em 0; line-height: 1.82; }
    .book-content ul, .book-content ol { margin: 0.9em 0; padding-left: 1.4em; }
    .book-content li { margin: 0.45em 0; line-height: 1.72; }
    .book-content ul.list-none { list-style: none; padding-left: 0; }
    .book-content ul.list-none li { display: flex; align-items: flex-start; gap: 10px; }
    .book-content hr { border: none; border-top: 1px solid var(--border); margin: 2em 0; }
    .book-content code {
      background: var(--surface-2);
      color: var(--code-fg);
      padding: 2px 6px;
      border-radius: 5px;
      font-size: 0.86em;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    }
    .book-content blockquote {
      margin: 1.4em 0;
      padding: 14px 18px;
      border-left: 4px solid var(--primary);
      background: var(--card);
      border-radius: 0 12px 12px 0;
    }
    .book-content blockquote p:first-child { margin-top: 0; }
    .book-content blockquote p:last-child { margin-bottom: 0; }
    .book-content .gate-box {
      margin: 1.5em 0;
      padding: 18px 20px;
      border-radius: 14px;
      border: 2px solid var(--warning);
      background: var(--gate-bg);
    }
    .book-content .gate-box > div:first-child {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      font-size: 12px;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--warning);
      margin-bottom: 8px;
    }
    .book-content .gate-box h3 { margin-top: 4px; color: var(--fg); }

    /* Workbook section header */
    .book-content div.border-t-2 {
      margin-top: 2.5em;
      margin-bottom: 1em;
      padding-top: 1.4em;
      border-top: 2px solid var(--primary);
    }
    .book-content div.border-t-2 > span {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      font-size: 11px;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 0.1em;
      color: var(--primary);
    }
    .book-content div.border-t-2 > h2 { margin-top: 4px; margin-bottom: 0; }

    /* Tables */
    .book-content div.overflow-x-auto {
      margin: 1.4em 0;
      overflow-x: auto;
      border: 1px solid var(--border);
      border-radius: 12px;
      background: var(--card);
    }
    .book-content table { width: 100%; border-collapse: collapse; font-size: 0.88em; text-align: left; }
    .book-content th, .book-content td { padding: 11px 14px; border-bottom: 1px solid var(--border); vertical-align: top; line-height: 1.55; }
    .book-content thead th { background: var(--surface-2); font-weight: 700; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
    .book-content tbody tr:last-child td { border-bottom: none; }

    /* Interactive Workbook Inputs */
    .slal-check { width: 16px; height: 16px; margin-top: 5px; accent-color: var(--primary); cursor: pointer; flex-shrink: 0; }
    .slal-blank {
      background: transparent;
      border: none;
      border-bottom: 1.5px dashed var(--muted);
      color: var(--fg);
      padding: 3px 6px;
      font-size: 0.92em;
      font-family: inherit;
      max-width: 100%;
    }
    .slal-blank.w-full { width: 100%; display: block; margin-top: 4px; }
    .slal-blank.w-44 { width: 180px; display: inline-block; margin: 0 4px; }
    .slal-blank:focus, .slal-textarea:focus { outline: none; border-color: var(--primary); }
    .slal-textarea {
      width: 100%;
      margin: 12px 0;
      padding: 12px;
      border-radius: 12px;
      border: 1.5px dashed var(--border);
      background: var(--card);
      color: var(--fg);
      font-size: 0.92em;
      font-family: inherit;
      line-height: 1.65;
      resize: vertical;
    }

    /* Pager */
    .pager {
      max-width: 700px;
      margin: 44px auto 0;
      padding-top: 24px;
      border-top: 1px solid var(--border);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
    }

    /* Proofread Notes Drawer */
    .notes-drawer {
      width: 320px;
      flex-shrink: 0;
      background: var(--card);
      border-left: 1px solid var(--border);
      position: sticky;
      top: 57px;
      height: calc(100vh - 57px);
      display: flex;
      flex-direction: column;
    }
    .notes-body { flex: 1; overflow-y: auto; padding: 16px; display: flex; flex-direction: column; gap: 14px; }
    .notes-footer { padding: 14px 16px; border-top: 1px solid var(--border); background: var(--sidebar); }
    .review-toggle-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 10px 12px;
      border-radius: 10px;
      border: 1px solid var(--border);
      background: var(--bg);
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
    }
    .tag-row { display: flex; flex-wrap: wrap; gap: 6px; }
    .note-textarea {
      width: 100%;
      min-height: 220px;
      padding: 12px;
      border-radius: 12px;
      border: 1px solid var(--border);
      background: var(--bg);
      color: var(--fg);
      font-size: 13px;
      line-height: 1.6;
      font-family: inherit;
      resize: vertical;
    }
    .note-textarea:focus { outline: none; border-color: var(--primary); }

    /* Mobile Responsive Overlays */
    .desktop-only { display: inline; }
    .mobile-only { display: none; }
    @media (max-width: 1023px) {
      .toc-sidebar {
        position: fixed;
        top: 57px;
        left: 0;
        z-index: 45;
        transform: translateX(-100%);
        transition: transform 0.2s ease;
      }
      .toc-sidebar.open { transform: translateX(0); }
      .notes-drawer {
        position: fixed;
        top: 57px;
        right: 0;
        z-index: 45;
        width: min(100vw, 340px);
        box-shadow: var(--shadow);
      }
      .mobile-only { display: inline-flex; }
    }
    @media (max-width: 639px) {
      .desktop-only { display: none; }
    }
  </style>
</head>
<body>
  <div class="app">
    <header class="topbar">
      <div class="progress-track"><div id="progressBar" class="progress-fill"></div></div>
      <div class="topbar-inner">
        <div class="topbar-left">
          <button id="tocToggle" class="btn" type="button" title="Table of Contents">
            <span>&#9776;</span>
            <span class="desktop-only">Contents</span>
          </button>
          <div class="title-wrap">
            <div id="headerTitle" class="header-title">Speak Like a Leader</div>
            <div id="headerMeta" class="header-meta">Padhne Wali Nahi, Bolne Wali Book</div>
          </div>
        </div>

        <div class="topbar-right">
          <a href="book/Speak-Like-a-Leader.epub" download class="btn desktop-only" title="Download EPUB for Kindle / Apple Books">
            &#8595; EPUB
          </a>

          <div class="popover-wrap">
            <button id="aaToggle" class="btn" type="button" title="Reading Settings">Aa</button>
            <div id="aaPopover" class="popover hidden">
              <div>
                <div class="pop-label"><span>Theme</span></div>
                <div class="grid-3">
                  <button type="button" data-theme-opt="light" class="seg-btn theme-btn">Light</button>
                  <button type="button" data-theme-opt="sepia" class="seg-btn theme-btn">Sepia</button>
                  <button type="button" data-theme-opt="dark" class="seg-btn theme-btn">Dark</button>
                </div>
              </div>
              <div>
                <div class="pop-label"><span>Font Size</span><span id="fontSizeVal">17px</span></div>
                <input id="fontSizeSlider" type="range" min="15" max="22" value="17" style="width:100%; accent-color: var(--primary); cursor:pointer;" />
              </div>
              <div>
                <div class="pop-label"><span>Font Style</span></div>
                <div class="grid-2">
                  <button id="fontSerifBtn" type="button" class="seg-btn book-serif">Book Serif</button>
                  <button id="fontSansBtn" type="button" class="seg-btn">Clean Sans</button>
                </div>
              </div>
            </div>
          </div>

          <button id="notesToggle" class="btn btn-primary" type="button">
            <span>&#9998;</span>
            <span class="desktop-only">Notes</span>
            <span id="notesCountBadge" class="badge-pill hidden">0</span>
          </button>
        </div>
      </div>
    </header>

    <div class="shell">
      <div id="tocBackdrop" class="backdrop hidden"></div>

      <aside id="tocSidebar" class="toc-sidebar">
        <div class="toc-header">
          <div>
            <div class="toc-kicker">Table of Contents</div>
            <div id="reviewedSummary" class="toc-sub">0 / 12 reviewed</div>
          </div>
          <button id="tocClose" class="btn mobile-only" type="button">&times;</button>
        </div>
        <nav id="tocList" class="toc-list"></nav>
      </aside>

      <main class="reader-main">
        <article id="bookPage" class="book-page"></article>

        <div class="pager">
          <button id="prevBtn" class="btn" type="button">
            <span>&larr;</span>
            <span id="prevLabel">Previous</span>
          </button>

          <button id="markReviewedInline" class="btn desktop-only" type="button">
            <span id="reviewedIcon">&#9744;</span>
            <span>Mark Reviewed</span>
          </button>

          <button id="nextBtn" class="btn btn-primary" type="button">
            <span id="nextLabel">Next</span>
            <span>&rarr;</span>
          </button>
        </div>
      </main>

      <aside id="notesDrawer" class="notes-drawer hidden">
        <div class="toc-header">
          <div>
            <div class="toc-kicker">Proofreading Notes</div>
            <div id="notesChapterLabel" class="toc-sub">Cover</div>
          </div>
          <button id="notesClose" class="btn" type="button">&times;</button>
        </div>

        <div class="notes-body">
          <label class="review-toggle-row">
            <span>Chapter Proofread Done</span>
            <input id="chapterReviewedToggle" type="checkbox" style="width:16px; height:16px; accent-color:var(--primary);" />
          </label>

          <div>
            <div class="pop-label"><span>Quick Tags</span></div>
            <div class="tag-row">
              <button type="button" data-tag="[Typo] " class="btn quick-tag">+ Typo</button>
              <button type="button" data-tag="[Hinglish/Tone] " class="btn quick-tag">+ Tone</button>
              <button type="button" data-tag="[Add My Story] " class="btn quick-tag">+ Story</button>
              <button type="button" data-tag="[Shorten] " class="btn quick-tag">+ Shorten</button>
            </div>
          </div>

          <div>
            <div class="pop-label"><span>Edits &amp; Feedback (Auto-saved)</span></div>
            <textarea id="chapterNoteInput" class="note-textarea" placeholder="Write line edits, tone tweaks, or personal stories to add..."></textarea>
          </div>
        </div>

        <div class="notes-footer">
          <button id="copyAllNotesBtn" class="btn btn-primary" style="width:100%; padding:10px;" type="button">
            Copy All Proofread Notes
          </button>
          <p id="copyFeedback" style="font-size:11px; text-align:center; color:var(--muted); margin:8px 0 0;">
            Saved in your browser. Copy &amp; share anytime.
          </p>
        </div>
      </aside>
    </div>
  </div>

  <script>
    const CHAPTERS = __CHAPTERS_JSON__;
    const STORAGE_KEY = "slal_web_ebook_v1";

    const defaultState = {
      currentIdx: -1,
      theme: "sepia",
      fontSize: 17,
      serif: true,
      reviewed: {},
      notes: {},
      inputs: {},
      checks: {}
    };

    function loadState() {
      try {
        const raw = localStorage.getItem(STORAGE_KEY);
        return raw ? { ...defaultState, ...JSON.parse(raw) } : { ...defaultState };
      } catch {
        return { ...defaultState };
      }
    }

    let state = loadState();
    function saveState() {
      try { localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); } catch {}
    }

    // URL hash support (#ch0, #chapter-3, etc.)
    function readHash() {
      const h = (location.hash || "").replace(/^#/, "");
      if (!h) return;
      if (h === "cover") { state.currentIdx = -1; return; }
      const idx = CHAPTERS.findIndex(c => c.id === h);
      if (idx !== -1) state.currentIdx = idx;
    }
    readHash();

    const tocList = document.getElementById("tocList");
    const tocSidebar = document.getElementById("tocSidebar");
    const tocBackdrop = document.getElementById("tocBackdrop");
    const bookPage = document.getElementById("bookPage");
    const progressBar = document.getElementById("progressBar");
    const headerTitle = document.getElementById("headerTitle");
    const headerMeta = document.getElementById("headerMeta");
    const prevBtn = document.getElementById("prevBtn");
    const nextBtn = document.getElementById("nextBtn");
    const prevLabel = document.getElementById("prevLabel");
    const nextLabel = document.getElementById("nextLabel");
    const markReviewedInline = document.getElementById("markReviewedInline");
    const reviewedIcon = document.getElementById("reviewedIcon");
    const reviewedSummary = document.getElementById("reviewedSummary");
    const notesDrawer = document.getElementById("notesDrawer");
    const notesChapterLabel = document.getElementById("notesChapterLabel");
    const chapterNoteInput = document.getElementById("chapterNoteInput");
    const chapterReviewedToggle = document.getElementById("chapterReviewedToggle");
    const notesCountBadge = document.getElementById("notesCountBadge");
    const fontSizeSlider = document.getElementById("fontSizeSlider");
    const fontSizeVal = document.getElementById("fontSizeVal");
    const fontSerifBtn = document.getElementById("fontSerifBtn");
    const fontSansBtn = document.getElementById("fontSansBtn");

    function totalWords() { return CHAPTERS.reduce((a, c) => a + (c.words || 0), 0); }
    function totalReadMin() { return CHAPTERS.reduce((a, c) => a + (c.readMin || 0), 0); }
    function currentKey() { return state.currentIdx === -1 ? "cover" : CHAPTERS[state.currentIdx].id; }

    function applyAppearance() {
      document.documentElement.setAttribute("data-theme", state.theme);
      document.querySelectorAll(".theme-btn").forEach(b => {
        b.classList.toggle("active", b.dataset.themeOpt === state.theme);
      });
      bookPage.style.fontSize = state.fontSize + "px";
      fontSizeSlider.value = state.fontSize;
      fontSizeVal.textContent = state.fontSize + "px";
      bookPage.classList.toggle("book-serif", state.serif);
      fontSerifBtn.classList.toggle("active", state.serif);
      fontSansBtn.classList.toggle("active", !state.serif);
    }

    function updateNotesBadge() {
      const count = Object.values(state.notes).filter(v => v && v.trim()).length;
      notesCountBadge.textContent = count;
      notesCountBadge.classList.toggle("hidden", count === 0);
    }

    function renderTOC() {
      const revCount = CHAPTERS.filter(c => state.reviewed[c.id]).length;
      reviewedSummary.textContent = `${revCount} / ${CHAPTERS.length} reviewed`;

      const items = [
        { idx: -1, id: "cover", badge: "Cover", title: "Speak Like a Leader" },
        ...CHAPTERS.map((c, idx) => ({ idx, id: c.id, badge: c.badge, title: c.title }))
      ];

      tocList.innerHTML = items.map(item => {
        const active = item.idx === state.currentIdx ? "active" : "";
        const isRev = !!state.reviewed[item.id];
        const hasNote = !!(state.notes[item.id] && state.notes[item.id].trim());
        return `
          <button type="button" data-idx="${item.idx}" class="toc-item ${active}">
            <div class="toc-item-top">
              <span>${item.badge}</span>
              <span>${hasNote ? "&#9998; " : ""}${isRev ? "&#10003;" : ""}</span>
            </div>
            <div class="toc-item-title">${item.title}</div>
          </button>
        `;
      }).join("");

      tocList.querySelectorAll(".toc-item").forEach(btn => {
        btn.addEventListener("click", () => {
          goTo(parseInt(btn.dataset.idx, 10));
          closeMobileToc();
        });
      });
    }

    function renderCover() {
      return `
        <div class="cover-card">
          <div class="cover-pill">Action-First Leadership Playbook &bull; Hinglish Edition</div>
          <h1 class="cover-title">SPEAK LIKE A LEADER</h1>
          <p class="cover-subtitle">Padhne Wali Nahi, Bolne Wali Book</p>
          <p class="cover-desc">
            No Gyaan. Only Action. 10 chapters with blunt Accountability Gates, word-for-word corporate dialogues, interactive 2-page Action Arenas, and mandatory video practice.
          </p>
          <div class="cover-stats">
            <span><strong>${CHAPTERS.length - 1}</strong> Chapters + Cheat Sheet</span>
            <span>&bull;</span>
            <span><strong>~${Math.round(totalWords() / 100) * 100}</strong> Words</span>
            <span>&bull;</span>
            <span><strong>~${totalReadMin()} min</strong> Read</span>
          </div>
          <div class="cover-actions">
            <button id="startReadingBtn" class="btn btn-primary btn-lg" type="button">Start Reading (Chapter 0) &rarr;</button>
            <a href="book/Speak-Like-a-Leader.epub" download class="btn btn-lg">&#8595; Download EPUB</a>
          </div>
        </div>

        <h2 class="jump-heading">Chapters</h2>
        <div class="jump-grid">
          ${CHAPTERS.map((c, idx) => `
            <button type="button" data-jump="${idx}" class="jump-card">
              <div class="jump-card-top">
                <span class="jump-card-badge">${c.badge}</span>
                <span>${c.readMin} min</span>
              </div>
              <div class="jump-card-title">${c.title}</div>
            </button>
          `).join("")}
        </div>
      `;
    }

    function wireWorkbook(chId) {
      bookPage.querySelectorAll(".slal-check").forEach((el, idx) => {
        const key = `${chId}_chk_${idx}`;
        if (state.checks[key] !== undefined) el.checked = state.checks[key];
        el.addEventListener("change", () => { state.checks[key] = el.checked; saveState(); });
      });
      bookPage.querySelectorAll(".slal-blank, .slal-textarea").forEach((el, idx) => {
        const key = `${chId}_inp_${idx}`;
        if (state.inputs[key] !== undefined) el.value = state.inputs[key];
        el.addEventListener("input", () => { state.inputs[key] = el.value; saveState(); });
      });
    }

    function renderPage() {
      const idx = state.currentIdx;
      const key = currentKey();

      if (idx === -1) {
        headerTitle.textContent = "Speak Like a Leader";
        headerMeta.textContent = "Padhne Wali Nahi, Bolne Wali Book";
        progressBar.style.width = "0%";
        bookPage.innerHTML = renderCover();
        document.getElementById("startReadingBtn").addEventListener("click", () => goTo(0));
        bookPage.querySelectorAll(".jump-card").forEach(b => {
          b.addEventListener("click", () => goTo(parseInt(b.dataset.jump, 10)));
        });
        prevBtn.disabled = true;
        prevLabel.textContent = "Cover";
        nextBtn.disabled = false;
        nextLabel.textContent = CHAPTERS[0].badge;
        markReviewedInline.classList.add("hidden");
        notesChapterLabel.textContent = "General / Cover Notes";
      } else {
        const ch = CHAPTERS[idx];
        const pct = Math.round(((idx + 1) / CHAPTERS.length) * 100);
        headerTitle.textContent = `${ch.badge}: ${ch.title}`;
        headerMeta.textContent = `${ch.readMin} min read • ${pct}% complete`;
        progressBar.style.width = pct + "%";

        bookPage.innerHTML = `
          <div class="chapter-head">
            <div class="chapter-head-top">
              <span class="chapter-badge">${ch.badge}</span>
              <span class="chapter-meta">${ch.readMin} min read &bull; ${ch.words} words</span>
            </div>
            <h1 class="chapter-title">${ch.title}</h1>
            ${ch.subtitle ? `<p class="chapter-subtitle">${ch.subtitle}</p>` : ""}
          </div>
          <div class="book-content">${ch.html}</div>
        `;
        wireWorkbook(ch.id);

        prevBtn.disabled = false;
        prevLabel.textContent = idx === 0 ? "Cover" : CHAPTERS[idx - 1].badge;
        nextBtn.disabled = idx >= CHAPTERS.length - 1;
        nextLabel.textContent = idx < CHAPTERS.length - 1 ? CHAPTERS[idx + 1].badge : "End of Book";
        markReviewedInline.classList.remove("hidden");
        reviewedIcon.textContent = state.reviewed[ch.id] ? "☑" : "☐";
        notesChapterLabel.textContent = `${ch.badge}: ${ch.title}`;
      }

      chapterNoteInput.value = state.notes[key] || "";
      chapterReviewedToggle.checked = !!state.reviewed[key];
      updateNotesBadge();
      renderTOC();
      applyAppearance();
    }

    function goTo(newIdx) {
      if (newIdx < -1 || newIdx >= CHAPTERS.length) return;
      state.currentIdx = newIdx;
      saveState();
      const targetHash = newIdx === -1 ? "cover" : CHAPTERS[newIdx].id;
      try { history.replaceState(null, "", "#" + targetHash); } catch {}
      renderPage();
      window.scrollTo({ top: 0, behavior: "smooth" });
    }

    function openMobileToc() { tocSidebar.classList.add("open"); tocBackdrop.classList.remove("hidden"); }
    function closeMobileToc() { tocSidebar.classList.remove("open"); tocBackdrop.classList.add("hidden"); }

    document.getElementById("tocToggle").addEventListener("click", () => {
      if (window.innerWidth >= 1024) {
        tocSidebar.classList.toggle("hidden");
      } else {
        tocSidebar.classList.contains("open") ? closeMobileToc() : openMobileToc();
      }
    });
    document.getElementById("tocClose").addEventListener("click", closeMobileToc);
    tocBackdrop.addEventListener("click", closeMobileToc);

    const aaPopover = document.getElementById("aaPopover");
    document.getElementById("aaToggle").addEventListener("click", (e) => {
      e.stopPropagation();
      aaPopover.classList.toggle("hidden");
    });
    document.addEventListener("click", (e) => {
      if (!aaPopover.contains(e.target) && e.target.id !== "aaToggle") aaPopover.classList.add("hidden");
    });
    document.querySelectorAll(".theme-btn").forEach(b => {
      b.addEventListener("click", () => { state.theme = b.dataset.themeOpt; saveState(); applyAppearance(); });
    });
    fontSizeSlider.addEventListener("input", () => { state.fontSize = parseInt(fontSizeSlider.value, 10); saveState(); applyAppearance(); });
    fontSerifBtn.addEventListener("click", () => { state.serif = true; saveState(); applyAppearance(); });
    fontSansBtn.addEventListener("click", () => { state.serif = false; saveState(); applyAppearance(); });

    document.getElementById("notesToggle").addEventListener("click", () => notesDrawer.classList.toggle("hidden"));
    document.getElementById("notesClose").addEventListener("click", () => notesDrawer.classList.add("hidden"));

    chapterNoteInput.addEventListener("input", () => {
      state.notes[currentKey()] = chapterNoteInput.value;
      saveState();
      updateNotesBadge();
      renderTOC();
    });

    function toggleReviewed(val) {
      state.reviewed[currentKey()] = val;
      saveState();
      chapterReviewedToggle.checked = val;
      reviewedIcon.textContent = val ? "☑" : "☐";
      renderTOC();
    }
    chapterReviewedToggle.addEventListener("change", () => toggleReviewed(chapterReviewedToggle.checked));
    markReviewedInline.addEventListener("click", () => toggleReviewed(!state.reviewed[currentKey()]));

    document.querySelectorAll(".quick-tag").forEach(btn => {
      btn.addEventListener("click", () => {
        const tag = btn.dataset.tag;
        const val = chapterNoteInput.value;
        chapterNoteInput.value = val ? (val.endsWith("\n") ? val + tag : val + "\n" + tag) : tag;
        chapterNoteInput.focus();
        state.notes[currentKey()] = chapterNoteInput.value;
        saveState();
        updateNotesBadge();
        renderTOC();
      });
    });

    document.getElementById("copyAllNotesBtn").addEventListener("click", async () => {
      const lines = ["# Speak Like a Leader — Proofreading Notes\n"];
      const allKeys = [{ id: "cover", label: "General / Cover" }, ...CHAPTERS.map(c => ({ id: c.id, label: `${c.badge}: ${c.title}` }))];
      let hasAny = false;
      for (const item of allKeys) {
        const note = (state.notes[item.id] || "").trim();
        if (note) { hasAny = true; lines.push(`## ${item.label}\n${note}\n`); }
      }
      const fb = document.getElementById("copyFeedback");
      if (!hasAny) { fb.textContent = "No notes yet — add notes in any chapter first!"; return; }
      const txt = lines.join("\n");
      try { await navigator.clipboard.writeText(txt); } catch {
        const t = document.createElement("textarea"); t.value = txt; document.body.appendChild(t); t.select(); document.execCommand("copy"); document.body.removeChild(t);
      }
      fb.textContent = "Copied all notes to clipboard!";
      setTimeout(() => { fb.textContent = "Saved in your browser. Copy & share anytime."; }, 3000);
    });

    prevBtn.addEventListener("click", () => goTo(state.currentIdx - 1));
    nextBtn.addEventListener("click", () => goTo(state.currentIdx + 1));
    document.addEventListener("keydown", (e) => {
      const tag = (document.activeElement && document.activeElement.tagName) || "";
      if (["INPUT", "TEXTAREA", "SELECT"].includes(tag)) return;
      if (e.key === "ArrowRight") goTo(state.currentIdx + 1);
      if (e.key === "ArrowLeft") goTo(state.currentIdx - 1);
    });

    renderPage();
  </script>
</body>
</html>
"""


def main():
    chapters_raw = CHAPTERS_JSON.read_text(encoding="utf-8").replace("</", "<\\/")
    final_html = TEMPLATE.replace("__CHAPTERS_JSON__", chapters_raw, 1)
    OUT_HTML.write_text(final_html, encoding="utf-8")
    print(f"Generated standalone GitHub Pages index.html ({len(final_html)} chars)")


if __name__ == "__main__":
    main()
