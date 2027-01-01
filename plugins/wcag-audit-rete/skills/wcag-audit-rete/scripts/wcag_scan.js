/*
 * wcag_scan.js — self-contained WCAG 2.2 page + media scanner.
 *
 * Responsibility: MEASURE only. It counts what it can detect in the DOM and
 * lists media for the Media Inspector. It never decides pass/fail — the
 * ai-rete-rag `wcag` domain does that.
 *
 * Run it as the whole body of a browser javascript tool call (it is an
 * expression that evaluates to a JSON string), or in Playwright via
 * page.evaluate(fs.readFileSync(path, 'utf8')).
 *
 * No network access, no external libraries, no page mutation.
 *
 * Output: {
 *   url, title,
 *   facts:  { <rule field>: count },          // automated, pass straight to decide
 *   media:  [ { kind, src, ... } ],           // for the Media Inspector to judge
 *   needs_manual: [ <rule field>, ... ],      // fields this scanner cannot measure
 *   examples: { <rule field>: [selector,..] } // up to 5 offenders each, for the report
 * }
 */
(() => {
  const MAX_EX = 5;
  const facts = {};
  const examples = {};

  const sel = (el) => {
    if (!el || !el.tagName) return '';
    if (el.id) return `${el.tagName.toLowerCase()}#${el.id}`;
    const parts = [];
    let n = el;
    for (let i = 0; n && n.nodeType === 1 && i < 4; i++, n = n.parentElement) {
      let p = n.tagName.toLowerCase();
      if (n.classList && n.classList.length) p += '.' + [...n.classList].slice(0, 2).join('.');
      const sib = n.parentElement ? [...n.parentElement.children].filter((c) => c.tagName === n.tagName) : [];
      if (sib.length > 1) p += `:nth-of-type(${sib.indexOf(n) + 1})`;
      parts.unshift(p);
    }
    return parts.join(' > ');
  };
  const record = (field, els) => {
    facts[field] = els.length;
    if (els.length) examples[field] = els.slice(0, MAX_EX).map(sel);
  };
  const visible = (el) => {
    const s = getComputedStyle(el);
    if (s.display === 'none' || s.visibility === 'hidden' || el.closest('[hidden],[aria-hidden="true"]')) return false;
    const r = el.getBoundingClientRect();
    return r.width > 0 && r.height > 0;
  };
  const text = (el) => (el.textContent || '').replace(/\s+/g, ' ').trim();
  const byIdText = (ids) =>
    (ids || '').split(/\s+/).map((id) => document.getElementById(id)).filter(Boolean).map(text).join(' ').trim();

  // Approximate accessible name (enough for "is it empty?" checks).
  const accName = (el) => {
    const lb = byIdText(el.getAttribute('aria-labelledby'));
    if (lb) return lb;
    const al = (el.getAttribute('aria-label') || '').trim();
    if (al) return al;
    if (el.id) {
      const l = document.querySelector(`label[for="${CSS.escape(el.id)}"]`);
      if (l && text(l)) return text(l);
    }
    const wrap = el.closest('label');
    if (wrap && text(wrap)) return text(wrap);
    if (el.tagName === 'IMG' || (el.tagName === 'INPUT' && el.type === 'image')) return (el.getAttribute('alt') || '').trim();
    if (el.tagName === 'INPUT' && ['submit', 'button', 'reset'].includes(el.type)) return (el.value || el.type).trim();
    const t = text(el);
    if (t) return t;
    const imgAlt = [...el.querySelectorAll('img[alt],svg title,[aria-label]')]
      .map((c) => (c.getAttribute('alt') || c.getAttribute('aria-label') || c.textContent || '').trim())
      .join(' ').trim();
    if (imgAlt) return imgAlt;
    return (el.getAttribute('title') || el.getAttribute('placeholder') || '').trim();
  };

  // ---- Document-level --------------------------------------------------
  facts.page_missing_title = document.title && document.title.trim() ? 0 : 1;
  facts.page_missing_lang = (document.documentElement.getAttribute('lang') || '').trim() ? 0 : 1;

  const vp = document.querySelector('meta[name="viewport"]');
  const vpc = vp ? (vp.getAttribute('content') || '').toLowerCase().replace(/\s/g, '') : '';
  const maxScale = (vpc.match(/maximum-scale=([\d.]+)/) || [])[1];
  facts.viewport_zoom_disabled = /user-scalable=(no|0)/.test(vpc) || (maxScale && parseFloat(maxScale) < 2) ? 1 : 0;

  const hasMain = !!document.querySelector('main,[role="main"]');
  const skip = [...document.querySelectorAll('a[href^="#"]')].slice(0, 5).some((a) => {
    const id = a.getAttribute('href').slice(1);
    return id && document.getElementById(id) && /skip|main|content/i.test(accName(a) + id);
  });
  facts.missing_bypass_mechanism = hasMain || skip ? 0 : 1;

  // ---- Images ----------------------------------------------------------
  record('images_missing_alt', [...document.querySelectorAll('img, input[type="image"], [role="img"]')].filter((el) => {
    // Hidden images (display:none, aria-hidden, zero-size tracking pixels) are not presented to users.
    if (!visible(el)) return false;
    const r = el.getBoundingClientRect();
    if (r.width <= 1 && r.height <= 1) return false;
    if (el.getAttribute('role') === 'presentation' || el.getAttribute('role') === 'none') return false;
    if (el.tagName === 'IMG' && el.hasAttribute('alt')) return false; // alt="" = decorative, allowed
    if (el.getAttribute('role') === 'img' && accName(el)) return false;
    if (el.tagName === 'INPUT' && (el.getAttribute('alt') || '').trim()) return false;
    return !el.getAttribute('aria-label') && !el.getAttribute('aria-labelledby');
  }));

  // ---- Forms -----------------------------------------------------------
  const fields = [...document.querySelectorAll('input, select, textarea')].filter(
    (el) => !['hidden', 'submit', 'button', 'reset', 'image'].includes((el.type || '').toLowerCase()) && visible(el)
  );
  record('form_fields_without_label', fields.filter((el) => {
    const n = byIdText(el.getAttribute('aria-labelledby')) || (el.getAttribute('aria-label') || '').trim();
    if (n) return false;
    if (el.id && document.querySelector(`label[for="${CSS.escape(el.id)}"]`)) return false;
    if (el.closest('label')) return false;
    return !(el.getAttribute('title') || '').trim(); // placeholder alone is not a label
  }));
  // 4.1.2 asks a different question from 1.3.1: is there any name at all? A
  // field's own text (select options, textarea value) is never its name, so
  // accName() can't be used. A placeholder does give a text field a name.
  const TEXT_LIKE = ['text', 'search', 'url', 'tel', 'email', 'password', 'number', 'textarea'];
  const fieldName = (el) => {
    const n = byIdText(el.getAttribute('aria-labelledby')) || (el.getAttribute('aria-label') || '').trim();
    if (n) return n;
    const l = [...(el.labels || [])].map(text).join(' ').trim();
    if (l) return l;
    const t = (el.getAttribute('title') || '').trim();
    if (t) return t;
    return TEXT_LIKE.includes((el.type || '').toLowerCase()) ? (el.getAttribute('placeholder') || '').trim() : '';
  };
  record('form_fields_without_accessible_name', fields.filter((el) => !fieldName(el)));

  // ---- Links & controls -----------------------------------------------
  record('links_without_accessible_name',
    [...document.querySelectorAll('a[href]')].filter((a) => visible(a) && !accName(a)));
  const controls = [...document.querySelectorAll(
    'button, [role="button"], [role="link"], [role="checkbox"], [role="switch"], [role="tab"], [role="menuitem"], [role="slider"], input[type="submit"], input[type="button"], input[type="reset"], summary'
  )].filter(visible);
  record('controls_without_accessible_name', controls.filter((el) => !accName(el)));

  // 2.1.1 CANDIDATES only (method "review"): frameworks attach handlers with
  // addEventListener, which the DOM can't reveal, so a 0 here proves nothing and
  // merge_facts.py won't treat it as tested. Candidates: inline onclick, widget
  // roles, and pointer-cursor elements that are not keyboard-focusable.
  const FOCUSABLE = 'a[href],button,input,select,textarea,summary,iframe,[contenteditable="true"],[tabindex]:not([tabindex="-1"])';
  const kbCand = new Set();
  document.querySelectorAll('[onclick],[role="button"],[role="link"],[role="checkbox"],[role="switch"],[role="tab"],[role="menuitem"],[role="option"],[role="slider"]')
    .forEach((el) => kbCand.add(el));
  if (document.body) {
    const all = document.body.getElementsByTagName('*');
    for (let i = 0; i < all.length && i < 20000; i++) {
      const el = all[i];
      if (getComputedStyle(el).cursor !== 'pointer') continue;
      const p = el.parentElement;
      if (p && getComputedStyle(p).cursor === 'pointer') continue; // report the outermost pointer element only
      kbCand.add(el);
    }
  }
  record('keyboard_inaccessible_controls', [...kbCand].filter((el) =>
    visible(el) && !el.matches(FOCUSABLE) && !el.closest('a[href],button,label,summary') && !el.querySelector(FOCUSABLE)));

  // 2.5.3 candidates: aria-label that doesn't contain the visible text.
  const norm = (s) => s.toLowerCase().replace(/[^\p{L}\p{N} ]/gu, '').replace(/\s+/g, ' ').trim();
  record('label_not_in_accessible_name',
    [...document.querySelectorAll('a[href],button,[role="button"],[role="link"],input[type="submit"],input[type="button"]')].filter((el) => {
      if (!visible(el)) return false;
      const lab = (el.getAttribute('aria-label') || byIdText(el.getAttribute('aria-labelledby')) || '').trim();
      const vis = el.tagName === 'INPUT' ? el.value || '' : text(el);
      return lab && norm(vis) && norm(vis).length > 1 && !norm(lab).includes(norm(vis));
    }));

  // 1.3.5 candidates: personal-data fields without an autocomplete token.
  const PERSONAL = /(^|[^a-z])(e-?mail|phone|tel|mobile|first.?name|last.?name|full.?name|given|family|surname|address|street|city|postal|zip|postcode|country|birth|dob|cc-|card.?name|organi[sz]ation|username)/i;
  record('inputs_missing_autocomplete', fields.filter((el) => {
    if (['checkbox', 'radio', 'file', 'range', 'color'].includes((el.type || '').toLowerCase())) return false;
    const ac = (el.getAttribute('autocomplete') || '').trim().toLowerCase();
    if (ac && ac !== 'on' && ac !== 'off') return false;
    const hint = [el.name, el.id, el.type, el.getAttribute('placeholder'), accName(el)].join(' ');
    return el.type === 'email' || el.type === 'tel' || PERSONAL.test(hint);
  }));

  // 2.2.1 candidates: meta refresh redirects/reloads.
  record('time_limits_without_control',
    [...document.querySelectorAll('meta[http-equiv="refresh" i]')].filter((m) => parseFloat(m.getAttribute('content') || '') > 0));

  // ---- Headings --------------------------------------------------------
  record('empty_headings',
    // Empty headings have zero height, so test "rendered" rather than visible().
    [...document.querySelectorAll('h1,h2,h3,h4,h5,h6,[role="heading"]')].filter((h) => {
      const s = getComputedStyle(h);
      return s.display !== 'none' && s.visibility !== 'hidden' && !h.closest('[hidden],[aria-hidden="true"]') && !accName(h);
    }));

  // ---- Target size -----------------------------------------------------
  const targets = [...document.querySelectorAll('a[href],button,input:not([type="hidden"]),select,textarea,[role="button"],[role="link"],[role="checkbox"],[role="tab"]')]
    .filter(visible)
    .filter((el) => {
      // Inline links inside a sentence are exempt from 2.5.8 / 2.5.5.
      if (el.tagName === 'A' && getComputedStyle(el).display === 'inline') {
        const p = el.parentElement;
        if (p && text(p).length > text(el).length + 20) return false;
      }
      return true;
    });
  const rect = (el) => el.getBoundingClientRect();
  // 2.5.8 spacing exception: an undersized target passes if a 24 px circle centred
  // on it doesn't intersect another target, or the 24 px circle of another
  // undersized target. Approximation: distance to other targets' boxes >= 12 px,
  // and to other undersized targets' centres >= 24 px.
  const small = (r) => r.width < 24 || r.height < 24;
  const boxes = targets.map((el) => ({ el, r: rect(el) }));
  const centre = (r) => ({ x: r.left + r.width / 2, y: r.top + r.height / 2 });
  const distToBox = (p, r) => Math.hypot(Math.max(r.left - p.x, 0, p.x - r.right), Math.max(r.top - p.y, 0, p.y - r.bottom));
  const nested = (a, b) => a.contains(b) || b.contains(a);
  record('targets_below_24px', boxes.filter(({ el, r }) => {
    if (!small(r)) return false;
    const c = centre(r);
    return boxes.some((o) => o.el !== el && !nested(o.el, el) &&
      (small(o.r) ? Math.hypot(c.x - centre(o.r).x, c.y - centre(o.r).y) < 24 : distToBox(c, o.r) < 12));
  }).map((b) => b.el));
  record('targets_below_44px', targets.filter((el) => { const r = rect(el); return r.width < 44 || r.height < 44; }));

  // ---- Text contrast ---------------------------------------------------
  const parseColor = (c) => {
    const m = (c || '').match(/rgba?\(([^)]+)\)/);
    if (!m) return null;
    const p = m[1].split(/[,\s/]+/).filter(Boolean).map(Number);
    return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 };
  };
  const lum = ({ r, g, b }) => {
    const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b);
  };
  const blend = (fg, bg) => ({ r: fg.r * fg.a + bg.r * (1 - fg.a), g: fg.g * fg.a + bg.g * (1 - fg.a), b: fg.b * fg.a + bg.b * (1 - fg.a), a: 1 });
  // ---- What is painted under and over a text ---------------------------
  // A background can belong to an element, or to its ::before or ::after, which has
  // no node to walk to. Each part below has one job. What can't be read for certain
  // (an image, a colour format that parseColor doesn't know, or a panel that meets
  // only part of the text) gives null, "not measured", never a guess.
  const num = (v) => parseFloat(v);
  const off = (v) => !v || v === 'none';

  // These make an element the frame for everything positioned inside it.
  const frames = (s) =>
    [s.transform, s.filter, s.backdropFilter, s.perspective, s.translate, s.rotate, s.scale].some((v) => !off(v)) ||
    /transform|filter|perspective/.test(s.willChange) || /paint|layout|strict|content/.test(s.contain);

  // Layer order: the z-index, where it has any effect, and whether a new stack starts here.
  const zOf = (n, s) => {
    const p = n.parentElement;
    const counts = s.position !== 'static' || (p && /flex|grid/.test(getComputedStyle(p).display));
    return counts && s.zIndex !== 'auto' ? num(s.zIndex) : null;
  };
  const stacks = (n, s) =>
    n === document.documentElement || zOf(n, s) !== null || frames(s) ||
    s.position === 'fixed' || s.position === 'sticky' || num(s.opacity) < 1 ||
    s.isolation === 'isolate' || s.mixBlendMode !== 'normal' || !off(s.clipPath) || !off(s.maskImage) ||
    /opacity|isolation|clip-path|mask/.test(s.willChange);

  // Where a positioned panel's offsets are counted from, or null if that is scaled or turned.
  const originOf = (n, fixed) => {
    for (let a = n; a; a = a.parentElement) {
      const s = getComputedStyle(a);
      if (!frames(s) && (fixed || s.position === 'static')) continue;
      const r = a.getBoundingClientRect();
      if (a.offsetWidth && Math.max(Math.abs(r.width - a.offsetWidth), Math.abs(r.height - a.offsetHeight)) > 1) return null;
      const scrolls = a !== document.documentElement && a !== document.body;
      return { x: r.x + a.clientLeft - (scrolls ? a.scrollLeft : 0), y: r.y + a.clientTop - (scrolls ? a.scrollTop : 0) };
    }
    return fixed ? { x: 0, y: 0 } : { x: -window.scrollX, y: -window.scrollY };
  };

  // Panel finder: a ::before or ::after that is painted and taken out of the flow. One
  // that stays in the flow has a place of its own beside the text, so it is left out.
  const panelOf = (n, which) => {
    const s = getComputedStyle(n, which);
    if (off(s.content) || s.content === 'normal' || s.display === 'none' || s.visibility !== 'visible') return null;
    if (s.position !== 'absolute' && s.position !== 'fixed') return null;
    const c = parseColor(s.backgroundColor), plain = off(s.backgroundImage);
    const strength = num(s.opacity) * (plain && c ? c.a : 1);
    if (!strength || (!plain && strength < 0.05)) return null; // see-through, or a faint texture
    const m = off(s.transform) ? [1, 0, 0, 1, 0, 0] : ((s.transform.match(/^matrix\(([^)]+)\)/) || [])[1] || '').split(',').map(num);
    if (m[0] === 0 || m[3] === 0) return null; // squashed flat, as panels that wait for a hover are
    const panel = { z: s.zIndex === 'auto' ? 0 : num(s.zIndex), colour: null, rect: null };
    const clear = off(s.clipPath) && off(s.maskImage) && off(s.filter) && s.mixBlendMode === 'normal';
    if (plain && c && clear) panel.colour = { ...c, a: strength };
    const from = originOf(n, s.position === 'fixed');
    const upright = m.length === 6 && !m[1] && !m[2] && m[0] > 0 && m[3] > 0 && off(s.translate) && off(s.rotate) && off(s.scale);
    if (!from || !upright) return panel;
    const size = (main, edges) => num(s[main]) + (s.boxSizing === 'border-box' ? 0 : edges.reduce((sum, k) => sum + num(s[k]), 0));
    const w = size('width', ['paddingLeft', 'paddingRight', 'borderLeftWidth', 'borderRightWidth']);
    const h = size('height', ['paddingTop', 'paddingBottom', 'borderTopWidth', 'borderBottomWidth']);
    const [ox, oy] = s.transformOrigin.split(' ').map(num);
    const x = from.x + num(s.left) + num(s.marginLeft) + ox * (1 - m[0]) + m[4];
    const y = from.y + num(s.getPropertyValue('top')) + num(s.marginTop) + oy * (1 - m[3]) + m[5];
    const spill = 3 * (num((s.filter.match(/blur\(([\d.]+)px/) || [])[1]) || 0); // a blur paints past its own box
    if (Number.isFinite(x + y + w + h)) panel.rect = { x: x - spill * m[0], y: y - spill * m[3], w: (w + 2 * spill) * m[0], h: (h + 2 * spill) * m[3] };
    return panel;
  };
  const found = new Map();
  const panelsOf = (n) => {
    if (!found.has(n)) found.set(n, [panelOf(n, '::before'), panelOf(n, '::after')]);
    return found.get(n);
  };

  // How much of the text meets the panel: 'all', 'part' or '' (beside it, or too thin to hold a letter).
  const overlap = ({ rect: p }, t) => {
    if (!p) return 'part';
    const w = Math.min(p.x + p.w, t.x + t.width) - Math.max(p.x, t.x);
    const h = Math.min(p.y + p.h, t.y + t.height) - Math.max(p.y, t.y);
    if (w > 0 && h > 0 && w >= t.width - 1 && h >= t.height - 1) return 'all';
    return w < 8 || h < 8 ? '' : 'part';
  };

  // Background reader: walk up from the text and keep what is painted in the current
  // stack in order, top layer first. Levels follow the painting order of CSS: negative
  // z-index, then content in the flow, then positioned content from 0 upwards.
  const FLOW = -0.5;
  const paintOf = (el, t) => {
    const under = [], over = [];
    let pile = [{ level: FLOW, text: true }];
    const put = (level, colour, last) => {
      const i = pile.findIndex((q) => (last ? q.level <= level : q.level < level));
      pile.splice(i < 0 ? pile.length : i, 0, { level, colour });
    };
    for (let n = el; n; n = n.parentElement) {
      const s = getComputedStyle(n);
      panelsOf(n).forEach((p, i) => {
        const how = p ? overlap(p, t) : '';
        if (how) put(p.z, how === 'all' ? p.colour : null, i === 1); // ::after is painted last
      });
      const c = off(s.backgroundImage) ? parseColor(s.backgroundColor) : null; // null: an image, or a colour format it can't read
      const painted = !c || c.a > 0;
      if (!stacks(n, s)) {
        const level = s.position === 'static' ? FLOW : 0;
        for (const q of pile) if (q.level === FLOW) q.level = level;
        if (painted) put(level, c);
        continue;
      }
      if (painted) pile.push({ colour: c });
      const at = pile.findIndex((q) => q.text);
      for (const { colour } of pile.slice(0, at).reverse()) {
        if (!colour || colour.a >= 1) return null; // unreadable, or the text is hidden
        over.push(colour);
      }
      for (const { colour } of pile.slice(at + 1)) {
        if (under.some((u) => u.a >= 1)) break;
        if (!colour) return null;
        under.push(colour);
      }
      pile = [{ level: zOf(n, s) || 0, text: true }];
    }
    const page = { r: 255, g: 255, b: 255, a: 1 };
    return { backdrop: under.reduceRight((below, c) => blend(c, below), page), over };
  };

  const contrastFail = [], enhancedFail = [];
  let contrastUnknown = 0;
  const measureText = (el, s, box, alpha = 1) => {
    let fg = parseColor(s.color);
    const paint = paintOf(el, box);
    if (!fg || !paint) { contrastUnknown++; return; }
    let bg = paint.backdrop;
    fg.a *= alpha;
    if (fg.a < 1) fg = blend(fg, bg);
    for (const c of paint.over) { fg = blend(c, fg); bg = blend(c, bg); }
    const L1 = lum(fg), L2 = lum(bg);
    const ratio = (Math.max(L1, L2) + 0.05) / (Math.min(L1, L2) + 0.05);
    const px = parseFloat(s.fontSize);
    const bold = parseInt(s.fontWeight, 10) >= 700;
    const large = px >= 24 || (bold && px >= 18.66);
    if (ratio < (large ? 3 : 4.5)) contrastFail.push(el);
    if (ratio < (large ? 4.5 : 7)) enhancedFail.push(el);
  };
  const boxOf = (t) => { const g = document.createRange(); g.selectNodeContents(t); return g.getBoundingClientRect(); };
  const seen = new Set();
  const walker = document.createTreeWalker(document.body || document.documentElement, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const t = walker.currentNode;
    if (!t.textContent.trim()) continue;
    const el = t.parentElement;
    if (!el || seen.has(el) || !visible(el) || el.closest('script,style,noscript,[aria-hidden="true"]')) continue;
    seen.add(el);
    if (el.closest('button:disabled,input:disabled,[aria-disabled="true"]')) continue; // inactive UI exempt
    measureText(el, getComputedStyle(el), boxOf(t));
  }
  // A placeholder is text too, but it lives in an attribute, so the walker misses it.
  for (const el of fields) {
    if (!TEXT_LIKE.includes((el.type || '').toLowerCase()) || el.value || el.disabled) continue;
    if (!(el.getAttribute('placeholder') || '').trim()) continue;
    const s = getComputedStyle(el, '::placeholder');
    measureText(el, s, rect(el), parseFloat(s.opacity) || 1);
  }
  record('text_contrast_failures', contrastFail);
  record('enhanced_contrast_failures', enhancedFail);

  // ---- Media inventory -------------------------------------------------
  const media = [];
  const nearbyText = (el) => {
    const box = el.closest('figure,section,article,div') || el.parentElement;
    return box ? text(box).slice(0, 2000) : '';
  };
  const transcriptNear = (el) => {
    const box = el.closest('figure,section,article,div') || el.parentElement;
    if (!box) return false;
    if (/transcript/i.test(text(box))) return true;
    return [...box.querySelectorAll('a,button,details summary')].some((a) => /transcript|text version|described/i.test(accName(a)));
  };
  document.querySelectorAll('video, audio').forEach((m) => {
    const tracks = [...m.querySelectorAll('track')].map((t) => ({ kind: (t.getAttribute('kind') || 'subtitles').toLowerCase(), srclang: t.getAttribute('srclang') || '', label: t.getAttribute('label') || '' }));
    const src = m.currentSrc || m.getAttribute('src') || (m.querySelector('source') || {}).src || '';
    const dur = Number.isFinite(m.duration) ? Math.round(m.duration) : null;
    let hasAudio = null; // null = unknown; Media Inspector decides
    if (m.tagName === 'AUDIO') hasAudio = true;
    else if (typeof m.mozHasAudio === 'boolean') hasAudio = m.mozHasAudio;
    else if (m.audioTracks) hasAudio = m.audioTracks.length > 0;
    else if (typeof m.webkitAudioDecodedByteCount === 'number' && m.webkitAudioDecodedByteCount > 0) hasAudio = true;
    media.push({
      kind: m.tagName.toLowerCase(),
      selector: sel(m),
      src,
      live: !Number.isFinite(m.duration) && m.duration === Infinity,
      duration_s: dur,
      autoplay: m.autoplay,
      muted: m.muted || m.hasAttribute('muted'),
      loop: m.loop,
      controls: m.controls,
      has_audio: hasAudio,
      captions_track: tracks.some((t) => t.kind === 'captions' || t.kind === 'subtitles'),
      descriptions_track: tracks.some((t) => t.kind === 'descriptions'),
      tracks,
      transcript_nearby: transcriptNear(m),
      accessible_name: accName(m),
      context: nearbyText(m).slice(0, 300),
    });
  });
  const EMBED = /youtube\.com|youtu\.be|youtube-nocookie|vimeo\.com|wistia|brightcove|jwplayer|soundcloud|spotify|dailymotion|loom\.com|vidyard|twitch\.tv|kaltura|anchor\.fm|podbean|buzzsprout|libsyn|simplecast|player\./i;
  document.querySelectorAll('iframe[src], embed[src], object[data]').forEach((f) => {
    const src = f.getAttribute('src') || f.getAttribute('data') || '';
    if (!EMBED.test(src)) return;
    let params = {};
    try { new URL(src, location.href).searchParams.forEach((v, k) => { params[k] = v; }); } catch (e) {}
    media.push({
      kind: 'embed',
      selector: sel(f),
      src,
      provider: (src.match(/(youtube|vimeo|wistia|brightcove|jwplayer|soundcloud|spotify|dailymotion|loom|vidyard|twitch|kaltura|podbean|buzzsprout|libsyn|simplecast)/i) || [])[1] || 'unknown',
      autoplay: params.autoplay === '1' || params.autoplay === 'true',
      muted: params.mute === '1' || params.muted === '1' || params.muted === 'true',
      captions_param: params.cc_load_policy === '1' || params.texttrack != null,
      title_attr: (f.getAttribute('title') || '').trim(),
      transcript_nearby: transcriptNear(f),
      context: nearbyText(f).slice(0, 300),
    });
  });
  // Embeds without a title are unnamed frames (4.1.2).
  const untitledFrames = [...document.querySelectorAll('iframe')].filter((f) => visible(f) && !(f.getAttribute('title') || '').trim() && !(f.getAttribute('aria-label') || '').trim());
  if (untitledFrames.length) {
    facts.controls_without_accessible_name += untitledFrames.length;
    examples.controls_without_accessible_name = (examples.controls_without_accessible_name || []).concat(untitledFrames.slice(0, MAX_EX).map(sel)).slice(0, MAX_EX);
  }

  // Autoplaying sound with no visible control: a strong 1.4.2 candidate. The
  // Media Inspector confirms duration > 3 s and whether a page-level control exists.
  const autoplayCandidates = media.filter((m) =>
    m.autoplay && !m.muted && m.has_audio !== false && (m.kind === 'embed' || !m.controls));
  facts.autoplay_audio_without_control = autoplayCandidates.length;
  if (autoplayCandidates.length) examples.autoplay_audio_without_control = autoplayCandidates.slice(0, MAX_EX).map((m) => m.selector);

  // Moving content: autoplaying looping video, marquee/blink (2.2.2 candidates).
  const moving = [...document.querySelectorAll('marquee, blink')].concat(
    [...document.querySelectorAll('video[autoplay]')].filter((v) => v.loop || !Number.isFinite(v.duration) || v.duration > 5)
  ).filter((el) => {
    // A visible pause button anywhere near it counts as a mechanism.
    const box = el.closest('section,div,figure') || el.parentElement;
    return !(box && [...box.querySelectorAll('button,[role="button"]')].some((b) => /pause|stop/i.test(accName(b))));
  });
  record('auto_moving_content_without_pause', moving);

  return JSON.stringify({
    url: location.href,
    title: document.title,
    scanned_at: new Date().toISOString(),
    facts,
    media,
    contrast_not_measured: contrastUnknown,
    // Which fields are final, candidates or manual is defined in criteria.py
    // (method auto/review/manual); merge_facts.py lists what still needs checking.
    examples,
  });
})()
