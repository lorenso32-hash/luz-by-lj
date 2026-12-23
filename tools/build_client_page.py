"""
Generate a new client gallery page from Raul.html's template (hero + portrait grids +
neon CTA + Web Share API downloads). Run from the Luz By LJ root directory.
"""

import re
from pathlib import Path

CLOUD = "diitxd6ou"
BASE = f"https://res.cloudinary.com/{CLOUD}/image/upload"

def cld(public_id, transform):
    return f"{BASE}/{transform}/{public_id}"

def build(title, page_title, hero_id, grid_ids, download_all_url, out_path, subdir=True,
          closer_id=None, second_hero_id=None, third_hero_id=None, scroll_card_bg_id=None,
          sections=None, landscape_ids=None, square_ids=None, manual_swaps=None,
          flat_order=False, download_parts=None,
          drive_link=None, hover_dim=True, mini_galleries=False, dims=None,
          message=None, book_now_url=None):
    """
    sections: optional list of {"label": str, "ids": [public_id, ...]} rendered after the
    main grid, each with its own header. The scroll-card lands in the last group overall
    (last section if any, else the main grid).
    landscape_ids: optional set of public_ids that are naturally landscape orientation —
    these span the full row width instead of being cropped into the portrait grid box.
    square_ids: optional set of public_ids that are naturally square (1:1) — these stay
    in the normal 2-per-row grouping (no full-width span needed) but get centered,
    uncropped display instead of being force-cropped into the taller portrait box.
    manual_swaps: optional list of (pos_a, pos_b) 1-indexed *final* positions (hero = 1)
    to force-swap after the automatic portrait/landscape grouping — an explicit override
    for when the user wants two specific slots swapped regardless of orientation grouping.
    flat_order: if True, grid_ids is rendered exactly as given (no portrait/landscape
    regrouping) in one continuous grid — use when the caller needs landscape and
    portrait photos interleaved in a specific custom sequence.
    A section may give "groups": [[ids], [ids], ...] instead of "ids" — each group (e.g.
    one person) renders as its own portraits-then-landscapes block under the section's
    header, so one person's photos stay together instead of being split by orientation.
    download_parts: optional list of {"url": signed_zip_url, "ids": [...]} — renders one
    "Download All — Part N of M" button per part (Cloudinary caps a zip at ~100MB), each
    sharing only its own subset on iOS. When given, download_all_url is ignored.
    drive_link: optional Google Drive folder URL — adds a teal "Download Full Res" button
    under Download All and points the top download note at it.
    hover_dim: if False, desktop hover still reveals the photo number + Download button
    but without the dark gradient over the photo (mobile overlay is unchanged).
    mini_galleries: if True, each section group renders as its own mini gallery — a header
    (name, photo count, per-group Download All, View all toggle), then on desktop a 4-photo
    preview row that expands into a full masonry grid, and on mobile a sideways swipe
    carousel. Groups may be dicts: {"name": str, "ids": [...], "downloads": [{"url", "ids",
    "label"}]} (downloads split per Cloudinary's ~100MB zip cap). Group order is kept as
    given (no portrait/landscape regrouping). No scroll card in this mode.
    dims: {public_id: (width, height)} — used for each photo's natural aspect ratio.
    message: optional note under the page title; blank lines split paragraphs, and any
    email address becomes a mailto link.
    book_now_url: optional — adds a teal "Book Now" button right under the message.
    """
    template = Path("Raul.html").read_text()
    prefix = "../" if subdir else ""
    sections = sections or []
    landscape_ids = landscape_ids or set()
    square_ids = square_ids or set()
    manual_swaps = manual_swaps or []

    def by_orientation(ids):
        """Portraits first (own order), then landscapes (own order) — keeps portraits
        grouped in clean rows instead of getting split up by a landscape photo landing
        in the middle of them."""
        portraits = [i for i in ids if i not in landscape_ids]
        landscapes = [i for i in ids if i in landscape_ids]
        return portraits + landscapes, len(portraits)

    if not flat_order:
        grid_ids, _grid_split = by_orientation(grid_ids)
    for s in sections:
        if "groups" in s and mini_galleries:
            s["_mg"] = [g if isinstance(g, dict) else {"ids": list(g)} for g in s["groups"]]
            s["ids"] = [pid for g in s["_mg"] for pid in g["ids"]]
        elif "groups" in s:
            s["_groups"] = [by_orientation(list(g)) for g in s["groups"]]
            s["ids"] = [pid for g, _ in s["_groups"] for pid in g]
        else:
            s["ids"], s["_split"] = by_orientation(s["ids"])

    base_offset = 1 + (1 if second_hero_id else 0) + (1 if third_hero_id else 0)

    if manual_swaps:
        # map every id-list that contributes to the final rendered order, in order,
        # so a global 1-indexed position can be traced back to the exact list+index
        # holding it (regardless of which section or portrait/landscape sub-run it's in)
        # +1 because photo_num is 0-indexed (hero has photo_num 0) but the user-facing
        # "position"/"Photo N of Total" numbering is 1-indexed (hero = position 1)
        containers = [grid_ids] + [s["ids"] for s in sections]
        flat_offsets = []
        pos = base_offset + 1
        for c in containers:
            flat_offsets.append(pos)
            pos += len(c)

        def locate(global_pos):
            for c, start in zip(containers, flat_offsets):
                if start <= global_pos < start + len(c):
                    return c, global_pos - start
            raise ValueError(f"position {global_pos} is out of range (hero/closer can't be swapped this way)")

        for a, b in manual_swaps:
            c_a, i_a = locate(a)
            c_b, i_b = locate(b)
            c_a[i_a], c_b[i_b] = c_b[i_b], c_a[i_a]

    section_ids = [pid for s in sections for pid in s["ids"]]
    all_ids = [hero_id] + ([second_hero_id] if second_hero_id else []) + ([third_hero_id] if third_hero_id else []) + grid_ids + section_ids + ([closer_id] if closer_id else [])
    total = len(all_ids)

    # portrait photos in rows of 2 instead of 3 — bigger, and avoids a lone portrait
    # getting stranded on one side of a row when a landscape photo breaks up the grouping
    template = template.replace(
        "    .portrait-grid {\n"
        "      display: grid;\n"
        "      grid-template-columns: repeat(3, 1fr);",
        "    .portrait-grid {\n"
        "      display: grid;\n"
        "      grid-template-columns: repeat(2, 1fr);"
    )

    # fix hardcoded scroll-card background (carried over verbatim from Raul.html's own photo)
    bg_id = scroll_card_bg_id or hero_id
    template = re.sub(
        r"background: url\('[^']*'\) center/cover no-repeat;",
        f"background: url('{cld(bg_id, 'w_600,f_auto,q_auto')}') center/cover no-repeat;",
        template
    )

    # square (1:1) photos: stay in the normal 2-per-row grouping, but show centered
    # and uncropped instead of being force-cropped into the taller 2:3 portrait box
    template = template.replace(
        ".carousel-swipe-hint { display: none; }",
        ".carousel-swipe-hint { display: none; }\n\n"
        "    .portrait-item.square-full { aspect-ratio: 1 / 1; background: var(--navy-light); }\n"
        "    .portrait-item.square-full img { object-fit: contain; }"
    )

    # center the scroll-card, or a lone leftover portrait photo, when it lands alone
    # in its own row — otherwise it's stuck on the left with empty space on the right
    template = template.replace(
        ".carousel-swipe-hint { display: none; }",
        ".carousel-swipe-hint { display: none; }\n\n"
        "    .portrait-grid .scroll-card:only-child,\n"
        "    .portrait-grid .portrait-item:only-child:not(.landscape-full) {\n"
        "      grid-column: 1 / -1; max-width: 50%; margin: 0 auto;\n"
        "    }\n"
        "    @media (max-width: 600px) {\n"
        "      .portrait-grid .scroll-card:only-child,\n"
        "      .portrait-grid .portrait-item:only-child:not(.landscape-full) { grid-column: auto; max-width: none; margin: 0; }\n"
        "    }"
    )

    # mobile scroll-perf fixes: backdrop-filter blur and box-shadow star animations
    # are both expensive repaint work during scroll on mid-range/older mobile GPUs
    template = template.replace(
        "    .carousel-swipe-hint { display: none; }",
        "    .carousel-swipe-hint { display: none; }\n\n"
        "    @media (max-width: 600px) {\n"
        "      nav { backdrop-filter: none; background: rgba(5,1,33,0.95); }\n"
        "      .star { animation-name: twinkle !important; }\n"
        "    }\n\n"
        "    /* mobile: landscape photos show in full within their grid cell, no crop */\n"
        "    .landscape-full { aspect-ratio: 3 / 2; background: var(--navy-light); }\n"
        "    .landscape-full img { object-fit: contain; }\n\n"
        "    /* desktop: landscape photos instead span the full row width as their own */\n"
        "    /* hero-sized block, so they don't visually clash with the portrait grid */\n"
        "    @media (min-width: 601px) {\n"
        "      .portrait-item.landscape-full { grid-column: 1 / -1; }\n"
        "      .portrait-item.landscape-full img { object-fit: cover; }\n"
        "    }"
    )

    # mobile always shows the photo-overlay (no hover state on touch) so the download
    # button stays reachable, but the desktop gradient is too dark/tall to leave on
    # permanently — lighten and shorten it just for mobile so photos don't look dim
    template = template.replace(
        "      .photo-overlay { opacity: 1; }",
        "      .photo-overlay {\n"
        "        opacity: 1;\n"
        "        background: linear-gradient(to top, rgba(5,1,33,0.85) 0%, rgba(5,1,33,0.15) 30%, transparent 55%);\n"
        "      }"
    )

    # --- head ---
    template = template.replace(
        "<title>Raul Pacheco — Session | Luz by LJ</title>",
        f"<title>{title}</title>"
    )
    template = template.replace('href="Luz By LJ Logo 2.png"', f'href="{prefix}Luz By LJ Logo 2.png"')
    template = template.replace('href="index.html"', f'href="{prefix}index.html"')
    template = template.replace('src="Luz By LJ Logo 2.png"', f'src="{prefix}Luz By LJ Logo 2.png"')
    template = template.replace(
        '<h1 class="page-title">Raul Pacheco</h1>',
        f'<h1 class="page-title">{page_title}</h1>'
    )

    # --- personal message under the title ---
    if message:
        import html as _html
        def _para(t):
            t = _html.escape(t.strip()).replace("\n", "<br>")
            return re.sub(r"([\w.+-]+@[\w-]+(?:\.[\w-]+)+)",
                          r'<a href="mailto:\1" style="color: var(--teal); text-decoration: none;">\1</a>', t)
        paras = [_para(x) for x in message.split("\n\n") if x.strip()]
        gap = ' style="margin-top: 14px;"'
        msg_html = "\n    ".join(
            f'<p class="page-subtitle"{gap if k else ""}>{t}</p>' for k, t in enumerate(paras))
        if book_now_url:
            msg_html += ('\n    <div style="margin-top: 26px;">'
                         f'<a href="{book_now_url}" target="_blank" rel="noopener" class="neon-cta-btn book-now-glow">'
                         'Book Now &rarr;</a></div>')
            template = template.replace(
                "    .btn-download svg { width: 16px; height: 16px; fill: currentColor; }",
                "    .btn-download svg { width: 16px; height: 16px; fill: currentColor; }\n"
                "    .book-now-glow { animation: book-now-pulse 2.6s ease-in-out infinite; }\n"
                "    @keyframes book-now-pulse {\n"
                "      0%, 100% { box-shadow: 0 0 4px 0 rgba(0,180,204,0.15); text-shadow: 0 0 2px rgba(0,180,204,0.2); }\n"
                "      50% { box-shadow: 0 0 22px 5px rgba(0,180,204,0.55), inset 0 0 12px rgba(0,180,204,0.25);\n"
                "            text-shadow: 0 0 10px rgba(0,180,204,0.9); }\n"
                "    }\n"
                "    @media (prefers-reduced-motion: reduce) { .book-now-glow { animation: none; } }", 1)
        template = template.replace(
            '<div class="rule-accent"></div>\n  </div>',
            '<div class="rule-accent"></div>\n    ' + msg_html + '\n  </div>', 1)

    # --- hero + grids ---
    dl_icon = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>'

    def dl_btn(pid):
        return f'<a class="dl-btn-sm" href="{cld(pid, "fl_attachment")}" target="_blank" onclick="event.stopPropagation()">{dl_icon} Download</a>'

    hero_html = f'''<div class="hero-photo-wrap" data-index="0" onclick="openLightbox(0)">
        <img src="{cld(hero_id, "w_1200,f_auto,q_auto")}" alt="{page_title} — 1">
        <div class="photo-overlay">
          <div class="photo-num">Photo 1 of {total}</div>
          {dl_btn(hero_id)}
        </div>
      </div>'''

    second_hero_html = ''
    if second_hero_id:
        second_hero_html = f'''

      <div class="hero-photo-wrap" data-index="1" onclick="openLightbox(1)">
        <img data-src="{cld(second_hero_id, "w_1200,f_auto,q_auto")}" alt="{page_title} — 2">
        <div class="photo-overlay">
          <div class="photo-num">Photo 2 of {total}</div>
          {dl_btn(second_hero_id)}
        </div>
      </div>'''

    third_hero_html = ''
    if third_hero_id:
        third_idx = 1 + (1 if second_hero_id else 0)
        third_hero_html = f'''

      <div class="hero-photo-wrap" data-index="{third_idx}" onclick="openLightbox({third_idx})">
        <img data-src="{cld(third_hero_id, "w_1200,f_auto,q_auto")}" alt="{page_title} — {third_idx + 1}">
        <div class="photo-overlay">
          <div class="photo-num">Photo {third_idx + 1} of {total}</div>
          {dl_btn(third_hero_id)}
        </div>
      </div>'''

    def render_grid(ids, start_num, add_scroll_card, cols):
        rows = []
        idx = 1
        n = len(ids)
        while idx <= n:
            chunk = ids[idx - 1: idx - 1 + cols]
            is_last_row = (idx - 1 + cols) >= n
            items = []
            for j, pid in enumerate(chunk):
                photo_num = start_num + idx + j - 1
                if pid in landscape_ids:
                    extra_class = ' landscape-full'
                elif pid in square_ids:
                    extra_class = ' square-full'
                else:
                    extra_class = ''
                items.append(f'''<div class="portrait-item{extra_class}" data-index="{photo_num}" onclick="openLightbox({photo_num})">
          <img data-src="{cld(pid, "w_600,f_auto,q_auto")}" alt="{page_title} — {photo_num + 1}">
          <div class="photo-overlay">
            <div class="photo-num">Photo {photo_num + 1} of {total}</div>
            {dl_btn(pid)}
          </div>
        </div>''')
            if is_last_row and add_scroll_card:
                items.append('''<div class="scroll-card" onclick="document.getElementById('download-all').scrollIntoView({behavior:'smooth'})">
          <span class="scroll-card-label">Scroll Down to Download All</span>
          <span class="scroll-card-arrow">↓</span>
        </div>''')
            rows.append('<div class="portrait-grid">\n        ' + '\n        '.join(items) + '\n      </div>')
            idx += cols
        return rows

    def render_flat(ids, start_num, add_scroll_card):
        """Renders ids in exactly the given order, one continuous grid — landscape
        items still get the full-width CSS treatment via their own class, and the
        browser's grid auto-flow handles the row breaks, so custom interleaved
        orders (unlike render_group) don't get split into portrait/landscape groups."""
        items = []
        for j, pid in enumerate(ids):
            photo_num = start_num + j
            if pid in landscape_ids:
                extra_class = ' landscape-full'
            elif pid in square_ids:
                extra_class = ' square-full'
            else:
                extra_class = ''
            items.append(f'''<div class="portrait-item{extra_class}" data-index="{photo_num}" onclick="openLightbox({photo_num})">
          <img data-src="{cld(pid, "w_600,f_auto,q_auto")}" alt="{page_title} — {photo_num + 1}">
          <div class="photo-overlay">
            <div class="photo-num">Photo {photo_num + 1} of {total}</div>
            {dl_btn(pid)}
          </div>
        </div>''')
        if add_scroll_card:
            items.append('''<div class="scroll-card" onclick="document.getElementById('download-all').scrollIntoView({behavior:'smooth'})">
          <span class="scroll-card-label">Scroll Down to Download All</span>
          <span class="scroll-card-arrow">↓</span>
        </div>''')
        return ['<div class="portrait-grid">\n        ' + '\n        '.join(items) + '\n      </div>']

    def render_group(ids, start_num, add_scroll_card, split_at):
        """Renders a group's portraits (2/row) followed by its landscapes (1/row,
        full-width) — split_at marks where the landscapes begin in `ids`."""
        portraits, landscapes = ids[:split_at], ids[split_at:]
        rows = render_grid(portraits, start_num, add_scroll_card=(add_scroll_card and not landscapes), cols=2)
        rows += render_grid(landscapes, start_num + len(portraits), add_scroll_card=add_scroll_card, cols=1)
        return rows

    dims = dims or {}
    def render_mg(g, start_num):
        n = len(g["ids"])
        items = []
        for j, pid in enumerate(g["ids"]):
            num = start_num + j
            w, h = dims.get(pid, (2, 3))
            more = (f'<div class="mg-more" onclick="mgToggle(event, this)">+{n - 4} more</div>'
                    if j == 3 and n > 4 else '')
            land = " is-land" if w > h else ""
            items.append(f'''<div class="mg-item{land}" style="--ar: {w} / {h}" data-index="{num}" onclick="openLightbox({num})">
            <img data-mg-src="{cld(pid, "w_600,f_auto,q_auto")}" alt="{page_title} — {num + 1}">
            <div class="photo-overlay">
              <div class="photo-num">Photo {num + 1} of {total}</div>
              {dl_btn(pid)}
            </div>{more}
          </div>''')
        dls = g.get("downloads", [])
        dl_html = "".join(
            f'<a class="btn-mg-dl" href="{d["url"]}" target="_blank" rel="noopener" data-ids="{",".join(d["ids"])}">'
            f'{dl_icon} {d.get("label", "Download All")}</a>' for d in dls)
        toggle = (f'<button class="mg-toggle" type="button" onclick="mgToggle(event, this)" data-n="{n}">View all {n}</button>'
                  if n > 4 else '')
        name = g.get("name", "")
        return f'''<div class="mg">
        <div class="mg-head">
          {f'<span class="mg-title">{name}</span>' if name else ''}
          <span class="mg-count">{n} photo{"s" if n != 1 else ""}</span>
          <div class="mg-actions">{dl_html}{toggle}</div>
        </div>
        <div class="mg-strip">
          {"".join(items)}
        </div>
      </div>'''

    if flat_order:
        grids_html = render_flat(grid_ids, base_offset, add_scroll_card=not sections)
    else:
        grids_html = render_group(grid_ids, base_offset, add_scroll_card=not sections, split_at=_grid_split)

    sections_html = ''
    running_start = base_offset + len(grid_ids)
    for i, section in enumerate(sections):
        is_final_section = (i == len(sections) - 1)
        header = f'''<div style="text-align:center; margin: 56px 0 24px;">
        <p class="eyebrow" style="margin-bottom:0;">{section["label"]}</p>
      </div>'''
        if "_mg" in section:
            rows, g_start = [], running_start
            for g in section["_mg"]:
                rows.append(render_mg(g, g_start))
                g_start += len(g["ids"])
        elif "_groups" in section:
            rows, g_start = [], running_start
            for gi, (g_ids, g_split) in enumerate(section["_groups"]):
                last = is_final_section and gi == len(section["_groups"]) - 1
                rows += render_group(g_ids, g_start, add_scroll_card=last, split_at=g_split)
                g_start += len(g_ids)
        else:
            rows = render_group(section["ids"], running_start, add_scroll_card=is_final_section, split_at=section["_split"])
        if not section.get("label"):
            header = '<div style="height: 32px;"></div>'
        sections_html += '\n\n      ' + header + '\n\n      ' + '\n\n      '.join(rows)
        running_start += len(section["ids"])

    closer_html = ''
    if closer_id:
        closer_idx = total - 1
        closer_html = f'''

      <div class="hero-photo-wrap" data-index="{closer_idx}" onclick="openLightbox({closer_idx})">
        <img data-src="{cld(closer_id, "w_1200,f_auto,q_auto")}" alt="{page_title} — {total}">
        <div class="photo-overlay">
          <div class="photo-num">Photo {total} of {total}</div>
          {dl_btn(closer_id)}
        </div>
      </div>'''

    body_block = hero_html + second_hero_html + third_hero_html + '\n\n      ' + '\n\n      '.join(grids_html) + sections_html + closer_html

    template = re.sub(
        r'<!-- Hero -->.*?<!-- /\.portrait-carousel-wrap -->',
        body_block + '\n\n        <div id="carousel-swipe-hint" class="carousel-swipe-hint">Swipe &nbsp;&#8594;</div>\n      </div><!-- /.portrait-carousel-wrap -->',
        template,
        flags=re.DOTALL
    )

    # --- download-all button(s) ---
    if download_parts:
        n_parts = len(download_parts)
        btns = "\n".join(
            f'''    <a href="{part["url"]}" target="_blank" rel="noopener" class="btn-download" data-part="{k+1}" data-ids="{",".join(part["ids"])}">
      <svg viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path d="M12 16l-5-5h3V4h4v7h3l-5 5zm-7 2h14v2H5v-2z"/></svg>
      Download All &mdash; Part {k+1} of {n_parts}
    </a>''' for k, part in enumerate(download_parts))
        parts_block = (f'''<div class="download-wrap" id="download-all">
    <p class="download-wrap-note">Gallery is split into {n_parts} parts to keep each download working reliably.</p>
{btns}
  </div>

  <footer>''')
        template = re.sub(r'<div class="download-wrap" id="download-all">.*?</div>\n\n  <footer>',
                          lambda m: parts_block, template, flags=re.DOTALL)
        template = template.replace(
            "    .btn-download svg { width: 16px; height: 16px; fill: currentColor; }",
            "    .btn-download svg { width: 16px; height: 16px; fill: currentColor; }\n"
            "    .download-wrap { flex-direction: column; gap: 14px; }\n"
            "    .download-wrap-note { text-align: center; font-size: 0.8rem; font-style: italic; color: rgba(255,255,255,0.5); margin: -4px 0 6px; }")
        old_js = re.search(r"      // Download All — share all photos at once on iOS\n.*?\n      \}\n    \}\)\(\);", template, flags=re.DOTALL)
        assert old_js, "Download All JS block not found in template"
        new_js = '''      // Download All — each part shares just its own photo subset on iOS
      document.querySelectorAll('#download-all .btn-download').forEach(function(dlAllBtn) {
        const partIds = (dlAllBtn.dataset.ids || '').split(',').filter(Boolean);
        dlAllBtn.dataset.zipHref = dlAllBtn.getAttribute('href');
        dlAllBtn.removeAttribute('href');
        dlAllBtn.removeAttribute('target');
        dlAllBtn.style.cursor = 'pointer';
        dlAllBtn.addEventListener('click', async function(e) {
          e.preventDefault();
          const original = dlAllBtn.innerHTML;
          dlAllBtn.textContent = 'Loading...';
          try {
            let done = 0;
            const files = await Promise.all(partIds.map(async (id) => {
              const resp = await fetch(`https://res.cloudinary.com/diitxd6ou/image/upload/fl_attachment/${id}`);
              const blob = await resp.blob();
              dlAllBtn.textContent = `Loading... (${++done}/${partIds.length})`;
              return new File([blob], id + '.jpg', { type: blob.type });
            }));
            await navigator.share({ files });
          } catch(e) {
            if (e.name !== 'AbortError') window.location.href = dlAllBtn.dataset.zipHref;
          }
          dlAllBtn.innerHTML = original;
        });
      });
    })();'''
        template = template[:old_js.start()] + new_js + template[old_js.end():]
    else:
      template = re.sub(
        r'<div class="download-wrap" id="download-all">.*?</div>\n\n  <footer>',
        f'''<div class="download-wrap" id="download-all">
    <a href="{download_all_url}" target="_blank" rel="noopener" class="btn-download">
      <svg viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path d="M12 16l-5-5h3V4h4v7h3l-5 5zm-7 2h14v2H5v-2z"/></svg>
      Download All Photos
    </a>
  </div>

  <footer>''',
        template,
        flags=re.DOTALL
    )

    # --- no hover dim: transparent overlay on desktop, text kept readable with a shadow ---
    if not hover_dim:
        template = template.replace(
            "    .hero-photo-wrap:hover .photo-overlay,",
            "    @media (min-width: 601px) {\n"
            "      .photo-overlay, .hero-photo-wrap .photo-overlay { background: none; }\n"
            "      .photo-num { text-shadow: 0 1px 4px rgba(0,0,0,0.9); }\n"
            "    }\n"
            "    .hero-photo-wrap:hover .photo-overlay,", 1)

    # --- mini gallery styles + behavior ---
    if mini_galleries:
        mg_css = """
    /* MINI GALLERIES — one per person/group */
    .mg { margin: 0 0 40px; }
    .mg-head { display: flex; align-items: center; gap: 14px; flex-wrap: wrap; margin-bottom: 12px; }
    .mg-title { font-family: var(--font-display); font-size: 24px; letter-spacing: 2px; color: var(--white); }
    .mg-count { font-family: var(--font-body); font-size: 0.65rem; letter-spacing: 2px; text-transform: uppercase; color: var(--white-60); }
    .mg-actions { margin-left: auto; display: flex; gap: 8px; flex-wrap: wrap; }
    .btn-mg-dl, .mg-toggle {
      display: inline-flex; align-items: center; gap: 6px; padding: 8px 14px; cursor: pointer;
      font-family: var(--font-body); font-size: 0.62rem; font-weight: 500; letter-spacing: 1.5px;
      text-transform: uppercase; text-decoration: none; border: 1px solid; border-radius: 2px;
      transition: background 0.2s, color 0.2s, box-shadow 0.2s;
    }
    .btn-mg-dl { color: var(--white); background: var(--pink); border-color: var(--pink); }
    .btn-mg-dl:hover { box-shadow: 0 0 16px 3px var(--pink-glow); }
    .btn-mg-dl svg { width: 12px; height: 12px; }
    .mg-toggle { color: var(--teal); border-color: var(--teal); background: transparent; }
    .mg-toggle:hover { background: var(--teal); color: var(--navy); }
    .mg-strip { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }
    .mg-item { position: relative; overflow: hidden; border-radius: 3px; cursor: pointer;
      background: var(--navy-light); aspect-ratio: var(--ar); }
    .mg-item img { width: 100%; height: 100%; object-fit: cover; display: block; transition: transform 0.5s ease; }
    .mg-item:hover img { transform: scale(1.03); }
    .mg-item:hover .photo-overlay { opacity: 1; }
    .mg:not(.open) .mg-item { aspect-ratio: 4 / 5; }
    .mg:not(.open) .mg-item:nth-child(n+5) { display: none; }
    .mg-more {
      position: absolute; inset: 0; z-index: 2; display: flex; align-items: center; justify-content: center;
      background: rgba(5,1,33,0.6); color: var(--white);
      font-family: var(--font-display); font-size: 30px; letter-spacing: 3px;
    }
    .mg.open .mg-more { display: none; }
    .mg:not(.open) .mg-item:has(.mg-more) .photo-overlay { display: none; }
    .mg.open .mg-strip { display: block; column-count: 4; column-gap: 10px; }
    .mg.open .mg-item { break-inside: avoid; margin-bottom: 10px; }
    @media (max-width: 900px) { .mg.open .mg-strip { column-count: 3; } }
    @media (max-width: 600px) {
      .mg { margin-bottom: 32px; }
      .mg-head { gap: 10px; }
      .mg-actions { margin-left: 0; width: 100%; }
      .mg-toggle, .mg-more { display: none !important; }
      .mg .mg-strip, .mg.open .mg-strip {
        display: flex; gap: 8px; overflow-x: auto; column-count: auto;
        scroll-snap-type: x mandatory; -webkit-overflow-scrolling: touch;
        scrollbar-width: none; padding-bottom: 4px;
      }
      .mg-strip::-webkit-scrollbar { display: none; }
      .mg .mg-item, .mg:not(.open) .mg-item, .mg:not(.open) .mg-item:nth-child(n+5) {
        display: block; flex: 0 0 auto; height: 300px; max-width: 85vw; aspect-ratio: var(--ar);
        margin: 0; scroll-snap-align: start;
      }
    }
"""
        template = template.replace("    .carousel-swipe-hint { display: none; }",
                                    "    .carousel-swipe-hint { display: none; }\n" + mg_css, 1)
        mg_js = '''
    // Mini galleries: load a group's thumbnails when it nears the viewport (and all of
    // them on expand) — swipe-carousel items are clipped by their scroller, so the
    // page-level lazy observer can't see them
    function mgLoad(mg, all) {
      mg.querySelectorAll('img[data-mg-src]').forEach(img => {
        if (all || img.closest('.mg-item').offsetParent !== null) {
          img.src = img.dataset.mgSrc; img.removeAttribute('data-mg-src');
        }
      });
    }
    const mgObserver = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) { mgLoad(entry.target, window.innerWidth <= 600); }
      });
    }, { rootMargin: '800px 0px' });
    document.querySelectorAll('.mg').forEach(mg => mgObserver.observe(mg));
    function mgToggle(e, el) {
      e.stopPropagation();
      const mg = el.closest('.mg');
      const open = mg.classList.toggle('open');
      const t = mg.querySelector('.mg-toggle');
      if (t) t.textContent = open ? 'Show less' : 'View all ' + t.dataset.n;
      if (open) mgLoad(mg, true);
      else mg.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
'''
        idx = template.rindex('</script>')
        template = template[:idx] + mg_js + '  ' + template[idx:]
        # per-group Download All buttons share the same iOS share-sheet path as the parts
        template = template.replace("document.querySelectorAll('#download-all .btn-download')",
                                    "document.querySelectorAll('#download-all .btn-download, .btn-mg-dl')")

    # --- Google Drive full-res button ---
    if drive_link:
        template = template.replace(
            "    .btn-download svg { width: 16px; height: 16px; fill: currentColor; }",
            "    .btn-download svg { width: 16px; height: 16px; fill: currentColor; }\n"
            "    .btn-download-fullres {\n"
            "      display: inline-flex; align-items: center; gap: 10px; padding: 15px 40px;\n"
            "      font-family: var(--font-display); font-size: 17px; letter-spacing: 3px;\n"
            "      text-decoration: none; border-radius: 2px; white-space: nowrap;\n"
            "      color: var(--teal); border: 1px solid var(--teal); transition: all 0.25s ease;\n"
            "    }\n"
            "    .btn-download-fullres:hover { background: var(--teal); color: var(--navy);\n"
            "      box-shadow: 0 0 20px 4px var(--teal-glow), 0 0 40px 8px rgba(0,180,204,0.12); }\n"
            "    .btn-download-fullres svg { width: 16px; height: 16px; fill: currentColor; }\n"
            "    .fullres-note { display: block; text-align: center; margin-top: 10px;\n"
            "      font-size: 0.75rem; color: var(--white-60); letter-spacing: 1px; }", 1)
        drive_block = f'''  <div class="download-wrap" style="flex-direction: column; align-items: center; gap: 12px; padding-top: 0; padding-bottom: 80px;">
    <a href="{drive_link}" target="_blank" rel="noopener" class="btn-download-fullres">
      <svg viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path d="M12 16l-5-5h3V4h4v7h3l-5 5zm-7 2h14v2H5v-2z"/></svg>
      Download Full Res
    </a>
    <p class="fullres-note">Full resolution files via Google Drive</p>
  </div>

  <footer>'''
        i = template.index('<div class="download-wrap" id="download-all">')
        j = template.index("  <footer>", i)
        template = template[:j] + drive_block + template[j + len("  <footer>"):]
        template = template.replace("Full resolution files available upon request.)",
                                    "Full resolution files at the bottom via Google Drive.)")

    # --- Download All: fall back to the zip link if the native share actually fails ---
    # --- (not just when the user cancels the share sheet, which should stay silent) ---
    template = template.replace(
        "            await navigator.share({ files });\n"
        "          } catch(e) { /* cancelled */ }",
        "            await navigator.share({ files });\n"
        "          } catch(e) {\n"
        "            if (e.name !== 'AbortError') window.location.href = dlAllBtn.dataset.zipHref;\n"
        "          }"
    )
    template = template.replace(
        "        dlAllBtn.removeAttribute('href');\n"
        "        dlAllBtn.removeAttribute('target');",
        "        dlAllBtn.dataset.zipHref = dlAllBtn.getAttribute('href');\n"
        "        dlAllBtn.removeAttribute('href');\n"
        "        dlAllBtn.removeAttribute('target');"
    )

    # --- preconnect to Cloudinary (reduces first-request latency for lazy images) ---
    template = template.replace(
        '<link rel="preconnect" href="https://fonts.googleapis.com">',
        '<link rel="preconnect" href="https://res.cloudinary.com" crossorigin>\n'
        '  <link rel="preconnect" href="https://fonts.googleapis.com">'
    )

    # --- manual lazy-load with a large rootMargin: starts fetching well before the image ---
    # --- is visible (unlike native loading="lazy"), so it's already loaded by the time you scroll to it ---
    lazy_js = '''
    // Lazy-load images ahead of viewport so they're ready before you scroll to them
    const lazyImgs = document.querySelectorAll('img[data-src]');
    const lazyObserver = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          const img = entry.target;
          img.src = img.dataset.src;
          img.removeAttribute('data-src');
          lazyObserver.unobserve(img);
        }
      });
    }, { rootMargin: '800px 0px' });
    lazyImgs.forEach(img => lazyObserver.observe(img));
'''
    template = template.replace('</script>', lazy_js + '  </script>')

    # --- lightbox photos JS array ---
    photos_js = ',\n      '.join(
        f"{{ id: '{pid}', alt: '{page_title} — {i+1}' }}" for i, pid in enumerate(all_ids)
    )
    template = re.sub(
        r"const photos = \[.*?\];",
        f"const photos = [\n      {photos_js}\n    ];",
        template,
        count=1,
        flags=re.DOTALL
    )

    Path(out_path).write_text(template)
    print(f"Wrote {out_path} ({total} photos)")
