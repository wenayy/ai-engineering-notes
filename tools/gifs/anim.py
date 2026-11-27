"""Tiny diagram + GIF engine: named boxes, arrows, a moving token, captions."""
from PIL import Image, ImageDraw, ImageFont
import math

S = 2  # supersample
BG = (17, 19, 24)
PANEL = (40, 44, 54)
TEXT = (230, 232, 238)
MUTED = (140, 146, 160)
COLORS = {
    "orange": (255, 122, 0), "blue": (45, 128, 180), "green": (46, 160, 90),
    "purple": (130, 80, 190), "yellow": (236, 173, 10), "red": (210, 70, 70),
    "gray": (70, 76, 90), "teal": (20, 150, 150), "pink": (200, 80, 140),
}
FONT_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FONT_R = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def font(size, kind="b"):
    path = {"b": FONT_B, "r": FONT_R, "m": MONO}[kind]
    return ImageFont.truetype(path, size * S)


class Scene:
    def __init__(self, w=960, h=540, title=None):
        self.w, self.h, self.title = w, h, title
        self.boxes = {}   # name -> dict(x,y,w,h,label,color,sub)
        self.edges = []   # (a,b,label,style)

    def box(self, name, x, y, w, h, label, color="blue", sub=None, shape="round"):
        self.boxes[name] = dict(x=x, y=y, w=w, h=h, label=label, color=color, sub=sub, shape=shape)

    def edge(self, a, b, label=None, style="solid", bend=0, side=None):
        self.edges.append(dict(a=a, b=b, label=label, style=style, bend=bend, side=side))

    # geometry ------------------------------------------------------------
    def _anchor(self, name, toward):
        b = self.boxes[name]
        cx, cy = b["x"] + b["w"] / 2, b["y"] + b["h"] / 2
        tx, ty = toward
        dx, dy = tx - cx, ty - cy
        if dx == 0 and dy == 0:
            return cx, cy
        sx = (b["w"] / 2) / abs(dx) if dx else 1e9
        sy = (b["h"] / 2) / abs(dy) if dy else 1e9
        s = min(sx, sy)
        return cx + dx * s, cy + dy * s

    def _center(self, name):
        b = self.boxes[name]
        return b["x"] + b["w"] / 2, b["y"] + b["h"] / 2

    def path(self, e, n=40):
        ca, cb = self._center(e["a"]), self._center(e["b"])
        mx, my = (ca[0] + cb[0]) / 2, (ca[1] + cb[1]) / 2
        dx, dy = cb[0] - ca[0], cb[1] - ca[1]
        L = math.hypot(dx, dy) or 1
        px, py = -dy / L, dx / L
        ctrl = (mx + px * e["bend"], my + py * e["bend"])
        p0 = self._anchor(e["a"], ctrl)
        p2 = self._anchor(e["b"], ctrl)
        pts = []
        for i in range(n + 1):
            t = i / n
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * ctrl[0] + t * t * p2[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * ctrl[1] + t * t * p2[1]
            pts.append((x, y))
        return pts

    def find_edge(self, a, b):
        for e in self.edges:
            if e["a"] == a and e["b"] == b:
                return e
        raise KeyError((a, b))

    # drawing -------------------------------------------------------------
    def render(self, active=(), active_edges=(), token=None, caption=None, dim=(), extra_text=None, step=None):
        W, H = self.w * S, self.h * S
        img = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(img)
        if self.title:
            d.text((24 * S, 16 * S), self.title, font=font(22), fill=TEXT)
        if step:
            d.text((W - 24 * S, 20 * S), step, font=font(15, "r"), fill=MUTED, anchor="ra")
        for e in self.edges:
            on = (e["a"], e["b"]) in active_edges
            col = COLORS["yellow"] if on else (110, 116, 130)
            width = 4 if on else 2
            pts = [(x * S, y * S) for x, y in self.path(e)]
            if e["style"] == "dash":
                for i in range(0, len(pts) - 1, 2):
                    d.line([pts[i], pts[i + 1]], fill=col, width=width * S // 2 + 1)
            else:
                d.line(pts, fill=col, width=width * S // 2 + 1, joint="curve")
            # arrow head
            (x1, y1), (x2, y2) = pts[-3], pts[-1]
            ang = math.atan2(y2 - y1, x2 - x1)
            hl = 12 * S
            p1 = (x2 - hl * math.cos(ang - 0.45), y2 - hl * math.sin(ang - 0.45))
            p2 = (x2 - hl * math.cos(ang + 0.45), y2 - hl * math.sin(ang + 0.45))
            d.polygon([(x2, y2), p1, p2], fill=col)
            if e["label"]:
                mx, my = pts[len(pts) // 2]
                f = font(13, "r")
                tw = d.textlength(e["label"], font=f)
                off = 14 * S if e["side"] != "below" else -14 * S
                d.rounded_rectangle([mx - tw / 2 - 6 * S, my - off - 10 * S, mx + tw / 2 + 6 * S, my - off + 10 * S],
                                    radius=6 * S, fill=BG)
                d.text((mx, my - off), e["label"], font=f, fill=COLORS["yellow"] if on else MUTED, anchor="mm")
        for name, b in self.boxes.items():
            x, y, w, h = b["x"] * S, b["y"] * S, b["w"] * S, b["h"] * S
            base = COLORS.get(b["color"], b["color"]) if isinstance(b["color"], str) else b["color"]
            is_on = name in active
            is_dim = name in dim
            fill = base if not is_dim else tuple(int(c * 0.35 + 17 * 0.65) for c in base)
            if b["shape"] == "frame":
                d.rounded_rectangle([x, y, x + w, y + h], radius=14 * S, outline=base, width=2 * S)
                d.text((x + w / 2, y + 16 * S), b["label"], font=font(15), fill=base, anchor="mm")
                continue
            if is_on:
                d.rounded_rectangle([x - 6 * S, y - 6 * S, x + w + 6 * S, y + h + 6 * S], radius=18 * S,
                                    outline=COLORS["yellow"], width=3 * S)
            d.rounded_rectangle([x, y, x + w, y + h], radius=12 * S, fill=fill)
            tc = TEXT if not is_dim else (120, 124, 134)
            if b["sub"]:
                d.text((x + w / 2, y + h / 2 - 9 * S), b["label"], font=font(16), fill=tc, anchor="mm")
                d.text((x + w / 2, y + h / 2 + 12 * S), b["sub"], font=font(12, "r"), fill=tc, anchor="mm")
            else:
                d.text((x + w / 2, y + h / 2), b["label"], font=font(16), fill=tc, anchor="mm")
        if token:
            tx, ty, tlabel = token
            r = 9 * S
            d.ellipse([tx * S - r, ty * S - r, tx * S + r, ty * S + r], fill=COLORS["yellow"], outline=BG, width=2 * S)
            if tlabel:
                f = font(13)
                tw = d.textlength(tlabel, font=f)
                d.rounded_rectangle([tx * S + 12 * S, ty * S - 24 * S, tx * S + 24 * S + tw, ty * S - 2 * S],
                                    radius=6 * S, fill=(60, 50, 10))
                d.text((tx * S + 18 * S, ty * S - 13 * S), tlabel, font=f, fill=COLORS["yellow"], anchor="lm")
        if caption:
            f = font(17, "r")
            d.rounded_rectangle([20 * S, H - 62 * S, W - 20 * S, H - 16 * S], radius=10 * S, fill=PANEL)
            d.text((W / 2, H - 39 * S), caption, font=f, fill=TEXT, anchor="mm")
        if extra_text:
            for (x, y, t, size, col, kind) in extra_text:
                d.text((x * S, y * S), t, font=font(size, kind), fill=COLORS.get(col, col) if isinstance(col, str) else col)
        return img.resize((self.w, self.h), Image.LANCZOS)


class Movie:
    """Build a GIF from steps. Each step: dict(caption, active, edges=[(a,b,token_label)], hold)."""

    def __init__(self, scene):
        self.scene = scene
        self.frames, self.durations = [], []

    def hold(self, ms=1200, **kw):
        self.frames.append(self.scene.render(**kw))
        self.durations.append(ms)

    def move(self, a, b, label=None, n=14, ms=55, active=(), **kw):
        e = self.scene.find_edge(a, b)
        pts = e and self.scene.path(e, n=n)
        for p in pts:
            self.frames.append(self.scene.render(active=active, active_edges=[(a, b)],
                                                 token=(p[0], p[1], label), **kw))
            self.durations.append(ms)

    def move_many(self, pairs, label=None, n=14, ms=55, active=(), **kw):
        paths = [self.scene.path(self.scene.find_edge(a, b), n=n) for a, b in pairs]
        for i in range(n + 1):
            frame = None
            # render with first token then overlay others
            scene = self.scene
            img = scene.render(active=active, active_edges=pairs, token=(paths[0][i][0], paths[0][i][1], label), **kw)
            d = ImageDraw.Draw(img)
            for p in paths[1:]:
                x, y = p[i]
                d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=COLORS["yellow"], outline=BG, width=1)
            self.frames.append(img)
            self.durations.append(ms)

    def save(self, path, colors=64):
        pal = [f.convert("P", palette=Image.ADAPTIVE, colors=colors) for f in self.frames]
        pal[0].save(path, save_all=True, append_images=pal[1:], duration=self.durations, loop=0, optimize=True,
                    disposal=2)
