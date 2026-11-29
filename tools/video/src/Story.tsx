import React from "react";
import { AbsoluteFill, Audio, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import { Icon } from "./icons";

// ---------- locked style system (explainer-video skill: one type scale, one colour grammar, one easing) ----------
export const C = {
  bg: "#0d1017", panel: "#171c26", panel2: "#1f2633", text: "#eef1f6", muted: "#8f97a8", line: "#3a4252",
  blue: "#4c9bff", green: "#3ccf7c", red: "#ff5d5d", orange: "#ff9f1c", purple: "#a77bff", yellow: "#ffd23f",
  teal: "#2ec4c4", pink: "#ff6fb1", gray: "#7c8597",
};
const FONT = "Inter, 'Helvetica Neue', Arial, sans-serif";
const MONO = "'JetBrains Mono', 'DejaVu Sans Mono', Menlo, monospace";
const EASE = Easing.bezier(0.22, 1, 0.36, 1);
const col = (c?: string) => (c && (C as any)[c]) || c || C.blue;
const clamp = { extrapolateLeft: "clamp" as const, extrapolateRight: "clamp" as const };
const CHAPTERS = ["Problem", "Stakes", "Solution", "How", "Payoff"];

type Word = { w: string; s: number; e: number };
type Scene = { type: string; from: number; frames: number; chapter?: string; heading?: string; [k: string]: any };
export type StoryProps = {
  title: string; accent: string; audio: string; durationInFrames: number; scenes: Scene[];
  cues: { start: number; end: number; words: Word[] }[];
};

const useEnter = (at = 0, dur = 14) => {
  const f = useCurrentFrame();
  return interpolate(f, [at, at + dur], [0, 1], { ...clamp, easing: EASE });
};
const Pop: React.FC<{ at?: number; children: React.ReactNode; style?: React.CSSProperties; from?: number }> = ({ at = 0, children, style, from = 0.6 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame: f - at, fps, config: { damping: 13, mass: 0.7 } });
  return <div style={{ ...style, opacity: Math.min(1, sp * 1.4), transform: `${style?.transform || ""} scale(${from + (1 - from) * sp})` }}>{children}</div>;
};

// ---------- background, heading, chapter bar ----------
const Backdrop: React.FC<{ accent: string }> = ({ accent }) => {
  const f = useCurrentFrame();
  const x = 50 + Math.sin(f / 90) * 12, y = 40 + Math.cos(f / 110) * 10;
  return (
    <AbsoluteFill style={{ background: C.bg }}>
      <AbsoluteFill style={{ background: `radial-gradient(circle at ${x}% ${y}%, ${accent}22 0%, transparent 55%)` }} />
      <AbsoluteFill style={{ backgroundImage: `radial-gradient(${C.line}55 1px, transparent 1px)`, backgroundSize: "28px 28px", opacity: 0.5 }} />
    </AbsoluteFill>
  );
};

const ChapterBar: React.FC<{ chapter?: string; accent: string; title: string }> = ({ chapter, accent, title }) => (
  <div style={{ position: "absolute", top: 22, right: 34, display: "flex", gap: 8, alignItems: "center", fontFamily: FONT }}>
    <div style={{ color: C.muted, fontSize: 15, marginRight: 10 }}>{title}</div>
    {CHAPTERS.map((c) => {
      const on = c === chapter;
      return <div key={c} style={{ fontSize: 13, fontWeight: 700, padding: "5px 11px", borderRadius: 20, color: on ? "#0d1017" : C.muted,
        background: on ? accent : "transparent", border: `1.5px solid ${on ? accent : C.line}` }}>{c}</div>;
    })}
  </div>
);

const Heading: React.FC<{ text?: string; accent: string }> = ({ text, accent }) => {
  const k = useEnter(0, 12);
  if (!text) return null;
  return (
    <div style={{ position: "absolute", left: 56, top: 64, right: 56, opacity: k, transform: `translateY(${(1 - k) * 14}px)` }}>
      <div style={{ width: 54 * k, height: 5, background: accent, borderRadius: 3, marginBottom: 10 }} />
      <div style={{ fontFamily: FONT, fontSize: 40, fontWeight: 800, color: C.text, letterSpacing: -0.5 }}>{text}</div>
    </div>
  );
};

// ---------- actors / links / flows ----------
type Actor = { id: string; icon: string; label?: string; sub?: string; x: number; y: number; size?: number; color?: string; atF?: number; outF?: number; focusF?: number };
const ActorView: React.FC<{ a: Actor }> = ({ a }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = a.size || 138, c = col(a.color);
  const bob = Math.sin((f + a.x) / 22) * 3;
  const sp = spring({ frame: f - (a.atF || 0), fps, config: { damping: 12, mass: 0.8 } });
  const out = a.outF != null ? interpolate(f, [a.outF, a.outF + 10], [1, 0.22], clamp) : 1;
  const foc = a.focusF != null && f >= a.focusF ? 0.5 + 0.5 * Math.sin((f - a.focusF) / 5) : 0;
  return (
    <div style={{ position: "absolute", left: a.x - s / 2, top: a.y - s / 2, width: s, opacity: Math.min(1, sp * 1.5) * out,
      transform: `translateY(${bob}px) scale(${0.5 + 0.5 * sp})`, display: "flex", flexDirection: "column", alignItems: "center" }}>
      <div style={{ width: s, height: s, borderRadius: s * 0.28, background: `${c}1f`, border: `3px solid ${c}`,
        boxShadow: foc ? `0 0 ${18 + 22 * foc}px ${c}` : `0 8px 24px #0006`, display: "flex", alignItems: "center", justifyContent: "center" }}>
        <Icon name={a.icon} size={s * 0.62} color={c} />
      </div>
      {a.label && <div style={{ marginTop: 12, fontFamily: FONT, fontSize: 24, fontWeight: 800, color: C.text, whiteSpace: "nowrap", textAlign: "center" }}>{a.label}</div>}
      {a.sub && <div style={{ fontFamily: FONT, fontSize: 18, color: C.muted, whiteSpace: "nowrap", textAlign: "center", marginTop: 3 }}>{a.sub}</div>}
    </div>
  );
};

const geom = (A: Actor, B: Actor, bend = 0) => {
  const ra = (A.size || 138) / 2 + 10, rb = (B.size || 138) / 2 + 14;
  const dx = B.x - A.x, dy = B.y - A.y, L = Math.hypot(dx, dy) || 1, ux = dx / L, uy = dy / L;
  const p0 = { x: A.x + ux * ra, y: A.y + uy * ra }, p1 = { x: B.x - ux * rb, y: B.y - uy * rb };
  const c = { x: (p0.x + p1.x) / 2 - uy * bend, y: (p0.y + p1.y) / 2 + ux * bend };
  const at = (t: number) => ({ x: (1 - t) ** 2 * p0.x + 2 * (1 - t) * t * c.x + t * t * p1.x, y: (1 - t) ** 2 * p0.y + 2 * (1 - t) * t * c.y + t * t * p1.y });
  return { d: `M${p0.x},${p0.y} Q${c.x},${c.y} ${p1.x},${p1.y}`, at };
};

const Links: React.FC<{ actors: Actor[]; links: any[]; flows: any[]; accent: string }> = ({ actors, links, flows, accent }) => {
  const f = useCurrentFrame();
  const byId: Record<string, Actor> = Object.fromEntries(actors.map((a) => [a.id, a]));
  return (
    <>
      <svg width={1280} height={720} style={{ position: "absolute", left: 0, top: 0 }}>
        <defs>
          <marker id="arr" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
            <path d="M0,0 L10,5 L0,10 z" fill={C.muted} />
          </marker>
        </defs>
        {links.map((l, i) => {
          const A = byId[l.a], B = byId[l.b];
          if (!A || !B) return null;
          const g = geom(A, B, l.bend || 0);
          const k = interpolate(f, [l.atF || 0, (l.atF || 0) + 16], [0, 1], { ...clamp, easing: EASE });
          const mid = g.at(0.5);
          return (
            <g key={i} opacity={k > 0 ? 1 : 0}>
              <path d={g.d} fill="none" stroke={l.color ? col(l.color) : C.muted} strokeWidth={3} pathLength={1}
                strokeDasharray={l.dashed ? "0.02 0.015" : "1"} strokeDashoffset={l.dashed ? 0 : 1 - k} opacity={l.dashed ? k : 1}
                markerEnd={k > 0.95 ? "url(#arr)" : undefined} />
              {l.label && <text x={mid.x} y={mid.y - 10} fill={C.muted} fontFamily={FONT} fontSize={16} fontWeight={700} textAnchor="middle" opacity={k}>{l.label}</text>}
            </g>
          );
        })}
      </svg>
      {flows.map((fl, i) => {
        const A = byId[fl.a], B = byId[fl.b];
        if (!A || !B) return null;
        const dur = fl.durF || 26;
        const t = interpolate(f, [fl.atF, fl.atF + dur], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
        const vis = f >= fl.atF && f <= fl.atF + dur + 8 ? interpolate(f, [fl.atF + dur, fl.atF + dur + 8], [1, 0], clamp) : 0;
        const p = geom(A, B, fl.bend || 0).at(t);
        const c = fl.color ? col(fl.color) : accent;
        return (
          <div key={`f${i}`} style={{ position: "absolute", left: p.x, top: p.y, transform: "translate(-50%,-50%)", opacity: vis,
            background: c, color: "#0d1017", fontFamily: FONT, fontWeight: 800, fontSize: 17, padding: "6px 12px", borderRadius: 10,
            boxShadow: `0 0 22px ${c}`, whiteSpace: "nowrap" }}>{fl.token}</div>
        );
      })}
    </>
  );
};

const Pops: React.FC<{ pops: any[]; accent: string }> = ({ pops, accent }) => (
  <>
    {pops.map((p, i) => (
      <Pop key={i} at={p.atF} style={{ position: "absolute", left: p.x, top: p.y, transform: "translate(-50%,-50%)" }}>
        <div style={{ fontFamily: p.mono ? MONO : FONT, fontSize: p.size || 24, fontWeight: 800, color: p.dark ? "#0d1017" : col(p.color) || accent,
          background: p.dark ? col(p.color) : `${C.panel}ee`, border: `2px solid ${col(p.color) || accent}`, padding: "8px 16px", borderRadius: 12,
          whiteSpace: "pre", textAlign: "center" }}>{p.text}</div>
      </Pop>
    ))}
  </>
);

// ---------- scene types ----------
const StageScene: React.FC<{ s: Scene; accent: string }> = ({ s, accent }) => (
  <AbsoluteFill>
    <Heading text={s.heading} accent={accent} />
    <Links actors={s.actors || []} links={s.links || []} flows={s.flows || []} accent={accent} />
    {(s.actors || []).map((a: Actor) => <ActorView key={a.id} a={a} />)}
    <Pops pops={s.pops || []} accent={accent} />
  </AbsoluteFill>
);

const HookScene: React.FC<{ s: Scene; accent: string }> = ({ s, accent }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const emph = new Set((s.emph || []).map((w: string) => w.toLowerCase()));
  return (
    <AbsoluteFill style={{ justifyContent: "center", padding: s.icon ? "0 470px 0 90px" : "0 110px" }}>
      {s.kicker && <div style={{ fontFamily: FONT, fontSize: 22, fontWeight: 800, letterSpacing: 3, color: accent, marginBottom: 18, opacity: useEnter(0) }}>{s.kicker}</div>}
      <div style={{ fontFamily: FONT, fontSize: s.fontSize || 64, fontWeight: 800, color: C.text, lineHeight: 1.12, letterSpacing: -1 }}>
        {(s.bigWords as { w: string; atF: number }[]).map((w, i) => {
          const sp = spring({ frame: f - w.atF, fps, config: { damping: 14 } });
          const key = w.w.toLowerCase().replace(/[^a-z0-9$]/g, "");
          return <span key={i} style={{ display: "inline-block", marginRight: 16, opacity: Math.min(1, sp * 1.5), transform: `translateY(${(1 - sp) * 26}px)`,
            color: emph.has(key) ? accent : C.text }}>{w.w}</span>;
        })}
      </div>
      {s.sub && <div style={{ fontFamily: FONT, fontSize: 28, color: C.muted, marginTop: 22, opacity: useEnter(s.subF || 20) }}>{s.sub}</div>}
      {s.icon && (
        <Pop at={4} style={{ position: "absolute", right: 120, top: 190 }}>
          <div style={{ width: 300, height: 300, borderRadius: 80, background: `${accent}1c`, border: `4px solid ${accent}`, display: "flex", alignItems: "center", justifyContent: "center",
            transform: `rotate(${Math.sin(f / 25) * 3}deg)` }}><Icon name={s.icon} size={190} color={accent} /></div>
        </Pop>
      )}
    </AbsoluteFill>
  );
};

const StepsScene: React.FC<{ s: Scene; accent: string }> = ({ s, accent }) => {
  const f = useCurrentFrame();
  const items = s.items as any[];
  const n = items.length, gap = n >= 4 ? 20 : 36;
  const W = n === 1 ? 640 : n === 2 ? 500 : n === 3 ? 360 : Math.floor((1200 - (n - 1) * gap) / n);
  const x0 = (1280 - (n * W + (n - 1) * gap)) / 2, small = n >= 4;
  return (
    <AbsoluteFill>
      <Heading text={s.heading} accent={accent} />
      {items.map((it, i) => {
        const nextAt = i + 1 < n ? items[i + 1].atF : 1e9;
        const dim = f > nextAt ? 0.55 : 1;
        const c = col(it.color) || accent;
        return (
          <Pop key={i} at={it.atF} from={0.85} style={{ position: "absolute", left: x0 + i * (W + gap), top: 178, width: W }}>
            <div style={{ opacity: dim, background: C.panel, border: `2px solid ${f >= it.atF && f < nextAt ? c : C.line}`, borderRadius: 22, padding: small ? "20px 18px 18px" : "26px 26px 24px", minHeight: 330 }}>
              <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
                <div style={{ width: 54, height: 54, borderRadius: 16, background: c, color: "#0d1017", fontFamily: FONT, fontWeight: 900, fontSize: 30, display: "flex", alignItems: "center", justifyContent: "center" }}>{i + 1}</div>
                <Icon name={it.icon} size={58} color={c} />
              </div>
              <div style={{ fontFamily: FONT, fontSize: small ? 25 : 30, fontWeight: 800, color: C.text, marginTop: 20 }}>{it.title}</div>
              <div style={{ fontFamily: FONT, fontSize: small ? 18 : 21, color: C.muted, marginTop: 10, lineHeight: 1.35 }}>{it.text}</div>
              {it.code && <div style={{ fontFamily: MONO, fontSize: small ? 13 : 17, color: c, background: "#0d1017", borderRadius: 10, padding: "10px 12px", marginTop: 16, whiteSpace: "pre-wrap", overflowWrap: "anywhere" }}>{it.code}</div>}
            </div>
          </Pop>
        );
      })}
    </AbsoluteFill>
  );
};

const CompareScene: React.FC<{ s: Scene; accent: string }> = ({ s, accent }) => {
  const f = useCurrentFrame();
  const side = (d: any, x: number, at: number) => {
    const c = col(d.color);
    return (
      <Pop at={at} from={0.9} style={{ position: "absolute", left: x, top: 170, width: 548 }}>
        <div style={{ background: C.panel, border: `2px solid ${c}`, borderRadius: 24, padding: 28, minHeight: 360 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
            <Icon name={d.icon} size={60} color={c} />
            <div style={{ fontFamily: FONT, fontSize: 32, fontWeight: 800, color: c }}>{d.title}</div>
          </div>
          {(d.items || []).map((it: any, i: number) => {
            const k = interpolate(f, [it.atF, it.atF + 10], [0, 1], clamp);
            return <div key={i} style={{ display: "flex", gap: 12, alignItems: "flex-start", marginTop: 20, opacity: k, transform: `translateX(${(1 - k) * 20}px)` }}>
              <Icon name={d.mark || "dot"} size={28} color={c} />
              <div style={{ fontFamily: FONT, fontSize: 24, color: C.text, lineHeight: 1.3 }}>{it.text}</div>
            </div>;
          })}
        </div>
      </Pop>
    );
  };
  return (
    <AbsoluteFill>
      <Heading text={s.heading} accent={accent} />
      {side(s.left, 64, s.left.atF || 0)}
      {side(s.right, 668, s.right.atF)}
    </AbsoluteFill>
  );
};

const BarsScene: React.FC<{ s: Scene; accent: string }> = ({ s, accent }) => {
  const f = useCurrentFrame();
  const items = s.items as any[];
  const max = Math.max(...items.map((i) => i.value));
  const rowH = Math.min(50, 400 / items.length);
  return (
    <AbsoluteFill>
      <Heading text={s.heading} accent={accent} />
      {items.map((it, i) => {
        const k = interpolate(f, [it.atF, it.atF + 18], [0, 1], { ...clamp, easing: EASE });
        const c = col(it.color);
        const hi = it.highlight && f >= it.atF + 18;
        return (
          <div key={i} style={{ position: "absolute", left: 60, top: 168 + i * rowH, height: rowH - 8, width: 1160, display: "flex", alignItems: "center", opacity: Math.min(1, k * 3) }}>
            <div style={{ width: 300, textAlign: "right", paddingRight: 16, fontFamily: FONT, fontSize: Math.min(22, rowH * 0.5), fontWeight: hi ? 900 : 600, color: hi ? C.yellow : C.text }}>{it.label}</div>
            <div style={{ height: rowH - 14, width: (it.value / max) * 720 * k, background: c, borderRadius: 8, boxShadow: hi ? `0 0 24px ${C.yellow}` : "none", border: hi ? `2px solid ${C.yellow}` : "none" }} />
            <div style={{ marginLeft: 12, fontFamily: FONT, fontSize: Math.min(22, rowH * 0.5), fontWeight: 800, color: hi ? C.yellow : C.muted }}>{s.unit || ""}{(it.value * k).toFixed(s.decimals ?? 2)}{s.suffix || ""}</div>
          </div>
        );
      })}
      {s.note && <div style={{ position: "absolute", left: 360, top: 150 + items.length * rowH + 6, fontFamily: FONT, fontSize: 19, color: C.muted, opacity: useEnter(s.noteF || 0) }}>{s.note}</div>}
    </AbsoluteFill>
  );
};

const CodeScene: React.FC<{ s: Scene; accent: string }> = ({ s, accent }) => {
  const f = useCurrentFrame();
  const lines = s.lines as string[];
  const marks = (s.marks || []) as { from: number; to: number; atF: number; note?: string }[];
  let active = -1;
  marks.forEach((m, i) => { if (f >= m.atF) active = i; });
  return (
    <AbsoluteFill>
      <Heading text={s.heading} accent={accent} />
      <Pop at={2} from={0.95} style={{ position: "absolute", left: 90, top: 170, width: 1100 }}>
        <div style={{ background: "#0a0d13", border: `2px solid ${C.line}`, borderRadius: 20, padding: "24px 0", boxShadow: "0 20px 50px #0008" }}>
          {lines.map((ln, i) => {
            const on = active >= 0 && i >= marks[active].from && i <= marks[active].to;
            return <div key={i} style={{ fontFamily: MONO, fontSize: s.fontSize || 25, lineHeight: 1.55, color: on ? C.text : active >= 0 ? "#6b7385" : C.text, whiteSpace: "pre",
              padding: "0 30px", background: on ? `${accent}22` : "transparent", borderLeft: `5px solid ${on ? accent : "transparent"}` }}>{ln || " "}</div>;
          })}
        </div>
      </Pop>
      {active >= 0 && marks[active].note && (
        <Pop key={active} at={marks[active].atF} style={{ position: "absolute", right: 70, top: 120 }}>
          <div style={{ fontFamily: FONT, fontSize: 22, fontWeight: 800, color: "#0d1017", background: accent, padding: "8px 16px", borderRadius: 12 }}>{marks[active].note}</div>
        </Pop>
      )}
    </AbsoluteFill>
  );
};

const EndScene: React.FC<{ s: Scene; accent: string }> = ({ s, accent }) => (
  <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", textAlign: "center", padding: "0 120px" }}>
    <Pop at={0}><div style={{ fontFamily: FONT, fontSize: 24, fontWeight: 800, letterSpacing: 3, color: accent }}>REMEMBER</div></Pop>
    <Pop at={6}><div style={{ fontFamily: FONT, fontSize: 56, fontWeight: 900, color: C.text, marginTop: 14, lineHeight: 1.15, letterSpacing: -1, whiteSpace: "pre-line" }}>{s.remember}</div></Pop>
    {s.sub && <Pop at={s.subF || 20}><div style={{ fontFamily: FONT, fontSize: 28, color: C.muted, marginTop: 22 }}>{s.sub}</div></Pop>}
    {s.cta && <Pop at={s.ctaF || 40}><div style={{ marginTop: 40, fontFamily: FONT, fontSize: 26, fontWeight: 800, color: "#0d1017", background: accent, padding: "14px 28px", borderRadius: 16 }}>{s.cta}</div></Pop>}
  </AbsoluteFill>
);

// ---------- captions (word-level, same timing array as the scenes) ----------
const Captions: React.FC<{ cues: StoryProps["cues"]; accent: string }> = ({ cues, accent }) => {
  const f = useCurrentFrame();
  const cue = cues.find((c) => f >= c.start && f <= c.end);
  if (!cue) return null;
  const k = interpolate(f, [cue.start, cue.start + 5], [0, 1], clamp);
  return (
    <div style={{ position: "absolute", bottom: 30, left: 0, right: 0, display: "flex", justifyContent: "center", opacity: k }}>
      <div style={{ maxWidth: 980, background: "#000000c4", borderRadius: 14, padding: "10px 22px", fontFamily: FONT, fontSize: 30, fontWeight: 700, lineHeight: 1.3, textAlign: "center", color: "#fff" }}>
        {cue.words.map((w, i) => <span key={i} style={{ color: f >= w.s ? (f <= w.e + 2 ? C.yellow : "#fff") : "#ffffff88" }}>{w.w}{" "}</span>)}
      </div>
    </div>
  );
};

const SCENES: Record<string, React.FC<{ s: Scene; accent: string }>> = {
  stage: StageScene, hook: HookScene, steps: StepsScene, compare: CompareScene, bars: BarsScene, code: CodeScene, end: EndScene,
};

const SceneWrap: React.FC<{ s: Scene; accent: string }> = ({ s, accent }) => {
  const f = useCurrentFrame();
  const out = interpolate(f, [s.frames - 8, s.frames], [1, 0], clamp);
  const inn = interpolate(f, [0, 8], [0, 1], clamp);
  const Comp = SCENES[s.type] || StageScene;
  return <AbsoluteFill style={{ opacity: Math.min(out, inn), transform: `scale(${0.985 + 0.015 * inn})` }}><Comp s={s} accent={accent} /></AbsoluteFill>;
};

export const Story: React.FC<StoryProps> = ({ title, accent, audio, scenes, cues }) => {
  const f = useCurrentFrame();
  const cur = scenes.find((s) => f >= s.from && f < s.from + s.frames) || scenes[0];
  const total = scenes[scenes.length - 1].from + scenes[scenes.length - 1].frames;
  return (
    <AbsoluteFill style={{ fontFamily: FONT }}>
      <Backdrop accent={accent} />
      {scenes.map((s, i) => (
        <Sequence key={i} from={s.from} durationInFrames={s.frames}><SceneWrap s={s} accent={accent} /></Sequence>
      ))}
      <ChapterBar chapter={cur.chapter} accent={accent} title={title} />
      <div style={{ position: "absolute", left: 0, bottom: 0, height: 5, width: `${(f / total) * 100}%`, background: accent }} />
      <Captions cues={cues} accent={accent} />
      <Audio src={staticFile(audio)} />
    </AbsoluteFill>
  );
};
