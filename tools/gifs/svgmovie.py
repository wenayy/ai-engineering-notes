"""Animated SVG output for anim.Scene (SMIL). Same API as Movie: hold / move / move_many / save."""
import html
from anim import COLORS, BG, PANEL, TEXT, MUTED

FONT = "Inter, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
MONOF = "'SF Mono', Menlo, Consolas, monospace"


def rgb(c):
    if isinstance(c, str):
        c = COLORS.get(c, (100, 100, 100))
    return "#%02x%02x%02x" % c


def esc(t):
    return html.escape(t, quote=True)


class SvgMovie:
    def __init__(self, scene):
        self.s = scene
        self.steps = []  # dict(dur, caption, active, edges, tokens[(a,b,label)], step)

    def hold(self, ms=1200, caption=None, active=(), step=None, **kw):
        self.steps.append(dict(dur=ms, caption=caption, active=list(active), edges=[], tokens=[], step=step))

    def move(self, a, b, label=None, n=14, ms=55, active=(), caption=None, step=None, **kw):
        dur = max(900, (n + 1) * ms * 1.4)
        self.steps.append(dict(dur=dur, caption=caption, active=list(active), edges=[(a, b)],
                               tokens=[(a, b, label)], step=step))

    def move_many(self, pairs, label=None, n=14, ms=55, active=(), caption=None, step=None, **kw):
        dur = max(900, (n + 1) * ms * 1.4)
        toks = [(a, b, label if i == 0 else None) for i, (a, b) in enumerate(pairs)]
        self.steps.append(dict(dur=dur, caption=caption, active=list(active), edges=list(pairs),
                               tokens=toks, step=step))

    # ------------------------------------------------------------------
    def _windows(self):
        t = 0
        out = []
        for st in self.steps:
            out.append((t, t + st["dur"]))
            t += st["dur"]
        return out, t

    def _vis_anim(self, intervals, total, attr="opacity", on="1", off="0"):
        """discrete visibility for a list of (start,end) ms intervals"""
        if not intervals:
            return None
        # merge contiguous
        intervals = sorted(intervals)
        merged = []
        for s, e in intervals:
            if merged and abs(merged[-1][1] - s) < 1e-6:
                merged[-1] = (merged[-1][0], e)
            else:
                merged.append((s, e))
        kt, vals = [0.0], [off]
        for s, e in merged:
            kt += [s / total, e / total]
            vals += [on, off]
        # dedupe identical keytimes at 0
        pairs = []
        for k, v in zip(kt, vals):
            if pairs and abs(pairs[-1][0] - k) < 1e-9:
                pairs[-1] = (k, v)
            else:
                pairs.append((k, v))
        if pairs[-1][0] < 1:
            pairs.append((1.0, off))
        kts = ";".join(("%.4f" % p[0]).rstrip("0").rstrip(".") for p in pairs)
        vs = ";".join(p[1] for p in pairs)
        return f'<animate attributeName="{attr}" calcMode="discrete" dur="{total/1000:.3f}s" repeatCount="indefinite" keyTimes="{kts}" values="{vs}"/>'

    def _cls(self, s0, s1, total):
        key = (round(s0), round(s1))
        if key not in self._kf:
            self._kf[key] = "k%d" % len(self._kf)
        return self._kf[key]

    def _css(self, total):
        out = [f".h{{opacity:0;animation:{total/1000:.2f}s infinite step-end}}"]
        for (s0, s1), name in self._kf.items():
            a, b = s0 / total * 100, s1 / total * 100
            fr = []
            if a > 0.01:
                fr.append(f"0%{{opacity:0}}{a:.2f}%{{opacity:1}}")
            else:
                fr.append("0%{opacity:1}")
            fr.append(f"{b:.2f}%{{opacity:0}}" if b < 99.99 else "100%{opacity:1}")
            out.append(f".{name}{{animation-name:{name}}}@keyframes {name}{{{''.join(fr)}}}")
        return "".join(out)

    def save(self, path, static_caption=None, extra_text=()):
        self._kf = {}
        s = self.s
        W, H = s.w, s.h
        wins, total = self._windows()
        Y = rgb("yellow")
        body = []
        if s.title:
            body.append(f'<text x="24" y="40" class="T">{esc(s.title)}</text>')
        paths = {}
        for i, e in enumerate(s.edges):
            pts = s.path(e, n=30)
            q = s.path(e, n=2)
            p0, p2, mid = pts[0], pts[-1], q[1]
            c = (2 * mid[0] - (p0[0] + p2[0]) / 2, 2 * mid[1] - (p0[1] + p2[1]) / 2)
            d = "M%d %dQ%d %d %d %d" % (p0[0], p0[1], c[0], c[1], p2[0], p2[1])
            pid = f"p{i}"
            paths[(e["a"], e["b"])] = pid
            dash = ' stroke-dasharray="6 6"' if e["style"] == "dash" else ""
            body.append(f'<path id="{pid}" d="{d}" class="E"{dash}/>')
            for w, st in zip(wins, self.steps):
                if (e["a"], e["b"]) in st["edges"]:
                    body.append(f'<path d="{d}" class="EY h {self._cls(*w, total)}"/>')
            if e["label"]:
                mx, my = pts[len(pts) // 2]
                off = -14 if e["side"] != "below" else 18
                body.append(f'<text x="{mx:.0f}" y="{my+off:.0f}" class="L">{esc(e["label"])}</text>')
        for name, b in s.boxes.items():
            x, y, w, h = b["x"], b["y"], b["w"], b["h"]
            if b["shape"] == "frame":
                body.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="none" stroke="{rgb(b["color"])}" stroke-width="2"/>')
                body.append(f'<text x="{x+w/2:.0f}" y="{y+22}" class="B" fill="{rgb(b["color"])}">{esc(b["label"])}</text>')
                continue
            for w_, st in zip(wins, self.steps):
                if name in st["active"]:
                    body.append(f'<rect x="{x-6}" y="{y-6}" width="{w+12}" height="{h+12}" rx="18" class="R h {self._cls(*w_, total)}"/>')
            body.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{rgb(b["color"])}"/>')
            cx, cy = x + w / 2, y + h / 2
            if b["sub"]:
                body.append(f'<text x="{cx:.0f}" y="{cy-3:.0f}" class="B">{esc(b["label"])}</text>')
                body.append(f'<text x="{cx:.0f}" y="{cy+17:.0f}" class="S">{esc(b["sub"])}</text>')
            else:
                body.append(f'<text x="{cx:.0f}" y="{cy+6:.0f}" class="B">{esc(b["label"])}</text>')
        for st, (t0, t1) in zip(self.steps, wins):
            for (a, b, label) in st["tokens"]:
                pid = paths[(a, b)]
                k0, k1 = t0 / total, (t0 + (t1 - t0) * 0.75) / total
                lab = ""
                if label:
                    tw = len(label) * 7.4 + 14
                    lab = f'<rect x="12" y="-24" width="{tw:.0f}" height="22" rx="6" fill="#3c320a"/><text x="19" y="-8" class="K">{esc(label)}</text>'
                body.append(f'<g class="h {self._cls(t0, t0 + (t1 - t0) * 0.85, total)}"><animateMotion dur="{total/1000:.2f}s" repeatCount="indefinite" '
                            f'keyPoints="0;0;1;1" keyTimes="0;{k0:.3f};{k1:.3f};1"><mpath href="#{pid}"/></animateMotion>'
                            f'<circle r="9" fill="{Y}" stroke="{rgb(BG)}" stroke-width="2"/>{lab}</g>')
        body.append(f'<rect x="20" y="{H-62}" width="{W-40}" height="46" rx="10" fill="{rgb(PANEL)}"/>')
        last = static_caption
        groups = []
        for st, w_ in zip(self.steps, wins):
            c = st["caption"] or last
            last = c
            if groups and groups[-1][0] == c:
                groups[-1][2] = w_[1]
            else:
                groups.append([c, w_[0], w_[1]])
        for c, a0, a1 in groups:
            if c:
                cls = "" if len(groups) == 1 else f" h {self._cls(a0, a1, total)}"
                body.append(f'<text x="{W/2:.0f}" y="{H-33}" class="C{cls}">{esc(c)}</text>')
        groups = []
        for st, w_ in zip(self.steps, wins):
            if groups and groups[-1][0] == st["step"]:
                groups[-1][2] = w_[1]
            else:
                groups.append([st["step"], w_[0], w_[1]])
        for c, a0, a1 in groups:
            if c:
                body.append(f'<text x="{W-24}" y="38" class="N h {self._cls(a0, a1, total)}">{esc(c)}</text>')
        for (x, y, tx, size, col, kind) in extra_text:
            body.append(f'<text x="{x}" y="{y+size}" font-size="{size}" font-weight="700" fill="{rgb(col)}">{esc(tx)}</text>')
        css = (f"text{{fill:{rgb(TEXT)}}}.T{{font-size:22px;font-weight:700}}.B{{font-size:16px;font-weight:700;text-anchor:middle}}"
               f".S{{font-size:12px;text-anchor:middle}}.L{{font-size:13px;fill:{rgb(MUTED)};text-anchor:middle;paint-order:stroke;stroke:{rgb(BG)};stroke-width:5px}}"
               f".C{{font-size:17px;text-anchor:middle}}.N{{font-size:15px;fill:{rgb(MUTED)};text-anchor:end}}.K{{font-size:13px;font-weight:700;fill:{Y}}}"
               f".E{{fill:none;stroke:#6e7482;stroke-width:2px;marker-end:url(#a)}}.EY{{fill:none;stroke:{Y};stroke-width:4px;marker-end:url(#b)}}"
               f".R{{fill:none;stroke:{Y};stroke-width:3px}}" + self._css(total))
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{FONT}">'
                f'<style>{css}</style><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto">'
                f'<path d="M0,0L10,5L0,10z" fill="#6e7482"/></marker><marker id="b" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto">'
                f'<path d="M0,0L10,5L0,10z" fill="{Y}"/></marker></defs><rect width="{W}" height="{H}" fill="{rgb(BG)}"/>')
        open(path, "w").write(head + "\n" + "\n".join(body) + "\n</svg>")
