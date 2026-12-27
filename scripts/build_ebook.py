#!/usr/bin/env python3
"""
Builds:
1. Clean structured chapter JSON + semantic HTML for the interactive eBook Reader
2. A valid EPUB3 file (Speak-Like-a-Leader.epub) with zero external dependencies
"""
import html
import json
import os
import re
import uuid
import zipfile
from datetime import datetime, timezone

SRC_MD = "/home/antigravity/speak-like-a-leader/book/speak-like-a-leader-final.md"
OUT_EPUB = "/home/antigravity/speak-like-a-leader/book/Speak-Like-a-Leader.epub"
OUT_JSON = "/home/antigravity/speak-like-a-leader/scripts/chapters.json"


def inline_md(text: str, interactive: bool = True) -> str:
    """Convert inline markdown (bold, italic, code, blanks) to safe HTML."""
    # Escape HTML first
    s = html.escape(text, quote=False)

    # Convert inline code `...` — special handling for long blank lines `_____`
    def code_repl(m):
        inner = m.group(1)
        if re.fullmatch(r"[_/\s0-9()]+", inner) and "_" * 4 in inner:
            if interactive:
                width = "w-full mt-1" if len(inner) >= 24 else "w-44 inline-block mx-1"
                placeholder = "Write here..." if len(inner) >= 20 else "___"
                return (
                    f'<input type="text" placeholder="{placeholder}" '
                    f'class="slal-blank {width} bg-transparent border-b border-dashed '
                    f'border-[var(--muted-foreground)] text-[var(--foreground)] '
                    f'px-1.5 py-0.5 text-sm focus:outline-none focus:border-[var(--primary)]" />'
                )
            else:
                return f'<span class="blank-line">{inner}</span>'
        if re.fullmatch(r"\[\s*\]\s*Yes\s*\[\s*\]\s*No", inner):
            if interactive:
                return (
                    '<span class="inline-flex items-center gap-3 whitespace-nowrap">'
                    '<label class="inline-flex items-center gap-1 cursor-pointer">'
                    '<input type="checkbox" class="slal-check accent-[var(--primary)] rounded" /> Yes</label>'
                    '<label class="inline-flex items-center gap-1 cursor-pointer">'
                    '<input type="checkbox" class="slal-check accent-[var(--primary)] rounded" /> No</label>'
                    '</span>'
                )
            else:
                return "&#9744; Yes &#160;&#160; &#9744; No"
        if inner.startswith("[ ] "):
            label = inner[4:]
            if interactive:
                return (
                    '<label class="inline-flex items-center gap-1.5 mr-3 cursor-pointer">'
                    '<input type="checkbox" class="slal-check accent-[var(--primary)] rounded" />'
                    f'<span>{label}</span></label>'
                )
            else:
                return f"&#9744; {label}"
        return f'<code class="px-1.5 py-0.5 rounded bg-[var(--secondary)] text-[var(--code-foreground)] text-[0.88em] font-mono">{inner}</code>'

    s = re.sub(r"`([^`]+)`", code_repl, s)
    # Bold + italic ***...***
    s = re.sub(r"\*\*\*([^*]+)\*\*\*", r"<strong><em>\1</em></strong>", s)
    # Bold **...**
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    # Italic *...*
    s = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", s)
    return s


def md_to_html(md_text: str, interactive: bool = True) -> str:
    """Convert chapter markdown into clean, publication-grade HTML."""
    lines = md_text.splitlines()
    out = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        # Skip horizontal rules or empty lines
        if not stripped:
            i += 1
            continue
        if stripped in ("---", "***"):
            out.append('<hr class="my-8 border-[var(--border)]" />')
            i += 1
            continue

        # Headings
        hm = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if hm:
            level = len(hm.group(1))
            title_html = inline_md(hm.group(2), interactive)
            if level == 1:
                out.append(f'<h1 class="text-2xl sm:text-3xl font-bold tracking-tight mb-2 text-[var(--foreground)]">{title_html}</h1>')
            elif level == 2:
                if "Action Arena" in hm.group(2):
                    out.append(
                        f'<div class="mt-10 mb-4 pt-6 border-t-2 border-[var(--primary)]">'
                        f'<span class="text-xs font-semibold uppercase tracking-widest text-[var(--primary)]">Workbook Exercise</span>'
                        f'<h2 class="text-xl font-bold mt-1 text-[var(--foreground)]">{title_html}</h2>'
                        f'</div>'
                    )
                else:
                    out.append(f'<h2 class="text-xl font-bold mt-8 mb-3 text-[var(--foreground)]">{title_html}</h2>')
            elif level == 3:
                out.append(f'<h3 class="text-base sm:text-lg font-semibold mt-6 mb-2 text-[var(--foreground)]">{title_html}</h3>')
            else:
                out.append(f'<h4 class="text-base font-semibold mt-4 mb-1.5 text-[var(--foreground)]">{title_html}</h4>')
            i += 1
            continue

        # Blockquote / Accountability Gate / Callout
        if stripped.startswith(">"):
            bq_lines = []
            while i < n and lines[i].strip().startswith(">"):
                bq_lines.append(re.sub(r"^>\s?", "", lines[i].strip()))
                i += 1
            is_caution = False
            if bq_lines and bq_lines[0].strip().startswith("[!CAUTION]"):
                is_caution = True
                bq_lines = bq_lines[1:]
            inner_html = md_to_html("\n".join(bq_lines), interactive)
            if is_caution:
                out.append(
                    '<div class="gate-box my-6 rounded-xl border-2 border-[var(--warning)] '
                    'bg-[var(--card)] p-5 shadow-sm">'
                    '<div class="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-[var(--warning)] mb-2">'
                    '<span>&#9888; Accountability Gate</span></div>'
                    f'<div class="space-y-2.5 text-[0.95em]">{inner_html}</div>'
                    '</div>'
                )
            else:
                out.append(
                    '<blockquote class="my-5 pl-4 py-3 pr-4 border-l-4 border-[var(--primary)] '
                    'bg-[var(--card)] rounded-r-lg text-[0.96em] space-y-2">'
                    f'{inner_html}</blockquote>'
                )
            continue

        # Markdown Table
        if stripped.startswith("|") and i + 1 < n and re.match(r"^\|[\s:\-|]+\|$", lines[i + 1].strip()):
            header_cells = [c.strip() for c in stripped.strip("|").split("|")]
            i += 2  # skip header + separator
            body_rows = []
            while i < n and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                body_rows.append(cells)
                i += 1

            tbl = ['<div class="my-5 overflow-x-auto rounded-lg border border-[var(--border)] bg-[var(--card)]">']
            tbl.append('<table class="w-full text-left border-collapse text-sm">')
            tbl.append('<thead><tr class="border-b border-[var(--border)] bg-[var(--secondary)]">')
            for hc in header_cells:
                tbl.append(f'<th class="px-3.5 py-2.5 font-semibold text-[var(--foreground)]">{inline_md(hc, interactive)}</th>')
            tbl.append('</tr></thead><tbody class="divide-y divide-[var(--border)]">')
            for row in body_rows:
                tbl.append('<tr>')
                for cell in row:
                    tbl.append(f'<td class="px-3.5 py-3 align-top text-[var(--foreground)]">{inline_md(cell, interactive)}</td>')
                tbl.append('</tr>')
            tbl.append('</tbody></table></div>')
            out.append("".join(tbl))
            continue

        # Unordered / Checklist List
        if re.match(r"^[-*]\s+", stripped):
            items = []
            while i < n and re.match(r"^\s*[-*]\s+", lines[i]):
                item_raw = re.sub(r"^\s*[-*]\s+", "", lines[i])
                # Handle indented sub-items cleanly
                is_sub = lines[i].startswith("  ")
                chk = re.match(r"^\[([ xX])\]\s+(.*)$", item_raw)
                if chk:
                    checked = "checked" if chk.group(1).lower() == "x" else ""
                    txt = inline_md(chk.group(2), interactive)
                    if interactive:
                        items.append(
                            f'<li class="flex items-start gap-2.5 {"ml-6" if is_sub else ""}">'
                            f'<input type="checkbox" {checked} class="slal-check mt-1.5 h-4 w-4 shrink-0 accent-[var(--primary)] cursor-pointer rounded" />'
                            f'<span class="flex-1">{txt}</span></li>'
                        )
                    else:
                        box = "&#9745;" if checked else "&#9744;"
                        items.append(f'<li class="checklist-item">{box} {txt}</li>')
                else:
                    txt = inline_md(item_raw, interactive)
                    cls = "ml-6 list-circle" if is_sub else "list-disc ml-5"
                    items.append(f'<li class="{cls}">{txt}</li>')
                i += 1
            is_checklist = any("slal-check" in it or "checklist-item" in it for it in items)
            ul_cls = "my-4 space-y-2.5 list-none pl-0" if is_checklist else "my-4 space-y-2"
            out.append(f'<ul class="{ul_cls}">{"".join(items)}</ul>')
            continue

        # Ordered List
        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < n and re.match(r"^\s*\d+\.\s+", lines[i]):
                item_raw = re.sub(r"^\s*\d+\.\s+", "", lines[i])
                i += 1
                # Collect indented bullet lines belonging to this numbered item
                sub_bullets = []
                while i < n and re.match(r"^\s{2,}[-*]\s+", lines[i]):
                    sub_bullets.append(inline_md(re.sub(r"^\s*[-*]\s+", "", lines[i]), interactive))
                    i += 1
                sub_html = ""
                if sub_bullets:
                    sub_html = '<ul class="mt-1.5 space-y-1 list-disc ml-5 text-[0.95em]">' + "".join(
                        f"<li>{sb}</li>" for sb in sub_bullets
                    ) + "</ul>"
                items.append(f'<li>{inline_md(item_raw, interactive)}{sub_html}</li>')
            out.append(f'<ol class="my-4 space-y-2.5 list-decimal ml-5">{"".join(items)}</ol>')
            continue

        # Standalone consecutive blank-line writing box (`_______`)
        if re.fullmatch(r"`_{10,}`", stripped):
            blank_count = 0
            while i < n and re.fullmatch(r"`_{10,}`", lines[i].strip()):
                blank_count += 1
                i += 1
            if interactive:
                rows = max(2, blank_count)
                out.append(
                    f'<textarea rows="{rows}" placeholder="Apni script / reflection yahan likho..." '
                    'class="slal-textarea w-full my-3 rounded-lg border border-dashed border-[var(--border)] '
                    'bg-[var(--card)] p-3 text-sm text-[var(--foreground)] placeholder-[var(--placeholder)] '
                    'focus:outline-none focus:border-[var(--primary)] leading-relaxed"></textarea>'
                )
            else:
                out.append('<div class="writing-box">' + ("<p class=\"write-line\">&#160;</p>" * blank_count) + "</div>")
            continue

        # Normal paragraph (merge contiguous plain lines)
        para_lines = [stripped]
        i += 1
        while i < n:
            nxt = lines[i].strip()
            if (
                not nxt
                or nxt.startswith("#")
                or nxt.startswith(">")
                or nxt.startswith("|")
                or nxt in ("---", "***")
                or re.match(r"^[-*]\s+", nxt)
                or re.match(r"^\d+\.\s+", nxt)
                or re.fullmatch(r"`_{10,}`", nxt)
            ):
                break
            para_lines.append(nxt)
            i += 1
        para_html = "<br />".join(inline_md(p, interactive) for p in para_lines)
        out.append(f'<p class="my-3.5 leading-relaxed">{para_html}</p>')

    return "\n".join(out)


def split_chapters(raw_md: str):
    """Split manuscript into structured sections (Ch 0..10 + Bonus Appendix)."""
    # Find all top-level headings after the cover
    pattern = re.compile(r"(?=^# (?:CHAPTER \d+|BONUS APPENDIX):)", re.MULTILINE)
    parts = pattern.split(raw_md)
    chapters = []

    for idx, part in enumerate(parts):
        part = part.strip()
        if not part:
            continue
        first_line = part.splitlines()[0].lstrip("#").strip()
        if idx == 0:
            # Cover / Front Matter — we'll render a bespoke cover page
            continue

        # Extract subtitle if line 2 is ### *...*
        lines = part.splitlines()
        subtitle = ""
        body_lines = lines[1:]
        if body_lines and body_lines[0].strip().startswith("### "):
            subtitle = body_lines[0].strip().lstrip("#").strip().strip("*")
            body_lines = body_lines[1:]

        # Remove leading/trailing horizontal rules
        body_md = "\n".join(body_lines).strip()
        body_md = re.sub(r"^(?:---\s*\n)+", "", body_md)
        body_md = re.sub(r"(?:\n\s*---)+$", "", body_md)

        # Short label for sidebar
        m = re.match(r"^(CHAPTER \d+):\s*(.*)$", first_line)
        if m:
            badge = m.group(1).title()
            short_title = m.group(2).strip()
            ch_id = m.group(1).lower().replace(" ", "-")
        else:
            badge = "Appendix"
            short_title = first_line.replace("BONUS APPENDIX:", "").strip()
            ch_id = "appendix"

        words = len(re.findall(r"\w+", body_md))
        read_min = max(2, round(words / 180))

        chapters.append(
            {
                "id": ch_id,
                "badge": badge,
                "title": short_title,
                "fullTitle": first_line,
                "subtitle": subtitle,
                "words": words,
                "readMin": read_min,
                "html": md_to_html(body_md, interactive=True),
                "epubHtml": md_to_html(body_md, interactive=False),
            }
        )
    return chapters


def build_epub(chapters, out_path: str):
    """Generate a clean, standards-compliant EPUB 3 file."""
    book_uuid = str(uuid.uuid4())
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    epub_css = """
body { font-family: Georgia, "Times New Roman", serif; line-height: 1.75; margin: 1.2em; color: #1c1917; }
h1 { font-size: 1.7em; line-height: 1.25; margin-bottom: 0.25em; color: #111827; }
h2 { font-size: 1.25em; margin-top: 1.6em; margin-bottom: 0.5em; border-bottom: 1px solid #e5e7eb; padding-bottom: 0.25em; color: #111827; }
h3 { font-size: 1.05em; margin-top: 1.2em; margin-bottom: 0.35em; color: #1f2937; }
p { margin: 0.7em 0; }
.subtitle { font-style: italic; color: #57534e; margin-top: 0; margin-bottom: 1.5em; }
.badge { font-family: sans-serif; font-size: 0.75em; text-transform: uppercase; letter-spacing: 0.1em; color: #b45309; font-weight: bold; }
.gate-box { border: 2px solid #d97706; background: #fffbeb; padding: 1em; border-radius: 8px; margin: 1.2em 0; }
blockquote { border-left: 4px solid #b45309; background: #fafaf9; padding: 0.7em 1em; margin: 1em 0; }
table { width: 100%; border-collapse: collapse; margin: 1em 0; font-size: 0.9em; }
th, td { border: 1px solid #d6d3d1; padding: 0.55em; text-align: left; vertical-align: top; }
th { background: #f5f5f4; font-weight: bold; }
ul, ol { margin: 0.8em 0; padding-left: 1.4em; }
li { margin: 0.35em 0; }
.checklist-item { list-style: none; margin-left: -1.2em; }
.writing-box { border: 1px dashed #a8a29e; padding: 0.5em 0.8em; margin: 0.8em 0; }
.write-line { border-bottom: 1px solid #d6d3d1; margin: 0.9em 0; }
.blank-line { color: #78716c; }
.cover { text-align: center; padding-top: 25%; }
.cover h1 { font-size: 2.3em; letter-spacing: 0.04em; }
.cover .tagline { font-style: italic; font-size: 1.15em; color: #b45309; margin-top: 0.5em; }
.cover .sub { font-family: sans-serif; font-size: 0.95em; color: #57534e; margin-top: 2em; }
"""

    def xhtml_wrap(title: str, body: str) -> str:
        # Ensure HTML void tags are valid XHTML self-closing tags
        body = re.sub(r"<br\s*/?>", "<br />", body)
        body = re.sub(r"<hr([^>]*)/?>", lambda m: f"<hr{m.group(1).rstrip('/')} />", body)
        return (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<!DOCTYPE html>\n'
            '<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="en">\n'
            f'<head><meta charset="UTF-8" /><title>{html.escape(title)}</title>'
            '<link rel="stylesheet" type="text/css" href="styles.css" /></head>\n'
            f'<body>{body}</body>\n</html>'
        )

    cover_body = (
        '<div class="cover">'
        '<p class="badge">Action-First Leadership Playbook</p>'
        '<h1>SPEAK LIKE A LEADER</h1>'
        '<p class="tagline">Padhne Wali Nahi, Bolne Wali Book</p>'
        '<p class="sub">No Gyaan. Only Action.<br />10 Chapters to Sound, Think, and Lead Like a Leader.</p>'
        '</div>'
    )

    nav_items = ['<li><a href="cover.xhtml">Cover</a></li>']
    manifest_items = [
        '<item id="css" href="styles.css" media-type="text/css"/>',
        '<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
        '<item id="cover" href="cover.xhtml" media-type="application/xhtml+xml"/>',
    ]
    spine_items = ['<itemref idref="cover"/>']
    chapter_files = []

    for idx, ch in enumerate(chapters):
        fname = f"ch{idx:02d}.xhtml"
        item_id = f"ch{idx:02d}"
        nav_items.append(f'<li><a href="{fname}">{html.escape(ch["badge"] + ": " + ch["title"])}</a></li>')
        manifest_items.append(f'<item id="{item_id}" href="{fname}" media-type="application/xhtml+xml"/>')
        spine_items.append(f'<itemref idref="{item_id}"/>')
        sub_html = f'<p class="subtitle">{html.escape(ch["subtitle"])}</p>' if ch["subtitle"] else ""
        ch_body = (
            f'<p class="badge">{html.escape(ch["badge"])}</p>'
            f'<h1>{html.escape(ch["title"])}</h1>'
            f'{sub_html}'
            f'{ch["epubHtml"]}'
        )
        chapter_files.append((fname, xhtml_wrap(ch["fullTitle"], ch_body)))

    nav_xhtml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<!DOCTYPE html>\n'
        '<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops">\n'
        '<head><meta charset="UTF-8" /><title>Table of Contents</title>'
        '<link rel="stylesheet" type="text/css" href="styles.css" /></head>\n'
        '<body><nav epub:type="toc" id="toc"><h1>Contents</h1><ol>'
        + "".join(nav_items)
        + '</ol></nav></body></html>'
    )

    content_opf = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="pub-id">\n'
        '  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">\n'
        f'    <dc:identifier id="pub-id">urn:uuid:{book_uuid}</dc:identifier>\n'
        '    <dc:title>Speak Like a Leader: Padhne Wali Nahi, Bolne Wali Book</dc:title>\n'
        '    <dc:language>en</dc:language>\n'
        '    <dc:creator>Speak Like a Leader</dc:creator>\n'
        f'    <meta property="dcterms:modified">{now_iso}</meta>\n'
        '  </metadata>\n'
        '  <manifest>\n    ' + "\n    ".join(manifest_items) + '\n  </manifest>\n'
        '  <spine>\n    ' + "\n    ".join(spine_items) + '\n  </spine>\n'
        '</package>'
    )

    container_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">\n'
        '  <rootfiles>\n'
        '    <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>\n'
        '  </rootfiles>\n'
        '</container>'
    )

    with zipfile.ZipFile(out_path, "w") as zf:
        # mimetype MUST be first and uncompressed
        zf.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        zf.writestr("META-INF/container.xml", container_xml, compress_type=zipfile.ZIP_DEFLATED)
        zf.writestr("OEBPS/styles.css", epub_css, compress_type=zipfile.ZIP_DEFLATED)
        zf.writestr("OEBPS/content.opf", content_opf, compress_type=zipfile.ZIP_DEFLATED)
        zf.writestr("OEBPS/nav.xhtml", nav_xhtml, compress_type=zipfile.ZIP_DEFLATED)
        zf.writestr("OEBPS/cover.xhtml", xhtml_wrap("Speak Like a Leader", cover_body), compress_type=zipfile.ZIP_DEFLATED)
        for fname, xhtml in chapter_files:
            zf.writestr(f"OEBPS/{fname}", xhtml, compress_type=zipfile.ZIP_DEFLATED)


def main():
    with open(SRC_MD, "r", encoding="utf-8") as f:
        raw_md = f.read()

    chapters = split_chapters(raw_md)
    build_epub(chapters, OUT_EPUB)

    # Save web JSON (without epubHtml to keep size clean)
    web_chapters = [{k: v for k, v in ch.items() if k != "epubHtml"} for ch in chapters]
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(web_chapters, f, ensure_ascii=False)

    print(f"Built {len(chapters)} chapters -> {OUT_EPUB} ({os.path.getsize(OUT_EPUB)} bytes) and {OUT_JSON} ({os.path.getsize(OUT_JSON)} bytes)")


if __name__ == "__main__":
    main()
