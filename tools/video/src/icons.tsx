import React from "react";

// Simple flat line icons in a 100x100 box. Colour = meaning (set by the caller).
type P = { c: string };
const S = (c: string, w = 6) => ({ fill: "none", stroke: c, strokeWidth: w, strokeLinecap: "round" as const, strokeLinejoin: "round" as const });
const F = (c: string, o = 0.25) => ({ fill: c, fillOpacity: o });

const I: Record<string, (p: P) => JSX.Element> = {
  person: ({ c }) => <g><circle cx="50" cy="32" r="16" {...S(c)} {...F(c)} /><path d="M20 86c2-18 14-28 30-28s28 10 30 28" {...S(c)} {...F(c)} /></g>,
  team: ({ c }) => <g><circle cx="34" cy="36" r="12" {...S(c, 5)} /><circle cx="68" cy="36" r="12" {...S(c, 5)} /><path d="M12 80c2-14 11-22 22-22s20 8 22 22M46 80c2-14 11-22 22-22s20 8 22 22" {...S(c, 5)} /></g>,
  robot: ({ c }) => <g><rect x="20" y="30" width="60" height="48" rx="12" {...S(c)} {...F(c)} /><path d="M50 30V16" {...S(c)} /><circle cx="50" cy="13" r="5" fill={c} /><circle cx="38" cy="52" r="6" fill={c} /><circle cx="62" cy="52" r="6" fill={c} /><path d="M38 66h24M12 48v14M88 48v14" {...S(c)} /></g>,
  brain: ({ c }) => <g><path d="M48 18c-10-6-24 0-24 12-10 2-14 16-6 24-6 10 2 24 14 22 4 8 14 8 16 2V18zM52 18c10-6 24 0 24 12 10 2 14 16 6 24 6 10-2 24-14 22-4 8-14 8-16 2V18z" {...S(c, 5)} {...F(c)} /></g>,
  doc: ({ c }) => <g><path d="M26 12h34l16 16v60H26z" {...S(c)} {...F(c, 0.15)} /><path d="M60 12v16h16M36 46h30M36 58h30M36 70h20" {...S(c, 5)} /></g>,
  docs: ({ c }) => <g><path d="M34 8h30l14 14v52H34z" {...S(c, 5)} {...F(c, 0.1)} /><path d="M20 22h30l14 14v56H20z" {...S(c, 5)} {...F(c, 0.2)} /><path d="M30 54h24M30 66h24M30 78h16" {...S(c, 4)} /></g>,
  book: ({ c }) => <g><path d="M50 26c-10-8-26-10-36-8v60c10-2 26 0 36 8 10-8 26-10 36-8V18c-10-2-26 0-36 8z" {...S(c)} {...F(c)} /><path d="M50 26v60" {...S(c)} /></g>,
  search: ({ c }) => <g><circle cx="42" cy="42" r="24" {...S(c, 7)} {...F(c, 0.15)} /><path d="M60 60l24 24" {...S(c, 9)} /></g>,
  db: ({ c }) => <g><ellipse cx="50" cy="22" rx="30" ry="10" {...S(c)} {...F(c)} /><path d="M20 22v56c0 6 14 10 30 10s30-4 30-10V22M20 50c0 6 14 10 30 10s30-4 30-10" {...S(c)} /></g>,
  phone: ({ c }) => <g><rect x="30" y="10" width="40" height="80" rx="9" {...S(c)} {...F(c, 0.15)} /><path d="M44 78h12" {...S(c)} /><path d="M38 30h24M38 42h18" {...S(c, 4)} /></g>,
  gpu: ({ c }) => <g><rect x="12" y="28" width="76" height="44" rx="8" {...S(c)} {...F(c, 0.15)} /><circle cx="38" cy="50" r="12" {...S(c, 5)} /><circle cx="66" cy="50" r="12" {...S(c, 5)} /><path d="M22 72v10M34 72v10M66 72v10M78 72v10" {...S(c, 5)} /></g>,
  cloud: ({ c }) => <path d="M28 76h46c10 0 16-8 16-16 0-10-8-16-16-16-2-14-14-22-26-20-10 2-16 10-18 18-10 0-18 8-18 18 0 9 7 16 16 16z" {...S(c)} {...F(c)} />,
  gear: ({ c }) => <g><circle cx="50" cy="50" r="14" {...S(c)} /><path d="M50 12v12M50 76v12M12 50h12M76 50h12M23 23l9 9M68 68l9 9M23 77l9-9M68 32l9-9" {...S(c, 8)} /><circle cx="50" cy="50" r="27" {...S(c, 6)} {...F(c, 0.15)} /></g>,
  wrench: ({ c }) => <path d="M62 14a20 20 0 0 0-22 26L14 66a9 9 0 0 0 13 13l26-26a20 20 0 0 0 26-22l-12 12-11-3-3-11z" {...S(c)} {...F(c)} />,
  chat: ({ c }) => <g><path d="M14 20h72v46H44L26 82V66H14z" {...S(c)} {...F(c)} /><path d="M28 38h44M28 50h30" {...S(c, 5)} /></g>,
  mail: ({ c }) => <g><rect x="12" y="24" width="76" height="52" rx="8" {...S(c)} {...F(c)} /><path d="M14 28l36 28 36-28" {...S(c)} /></g>,
  tag: ({ c }) => <g><path d="M48 12h36v36L46 86 12 52z" {...S(c)} {...F(c)} /><circle cx="70" cy="28" r="6" fill={c} /></g>,
  dollar: ({ c }) => <g><circle cx="50" cy="50" r="38" {...S(c)} {...F(c, 0.15)} /><path d="M62 36c-2-6-8-8-13-8-7 0-12 4-12 10 0 13 26 8 26 22 0 6-6 10-13 10-6 0-12-3-14-9M50 22v56" {...S(c, 6)} /></g>,
  chart: ({ c }) => <g><path d="M14 86h74M14 14v72" {...S(c)} /><rect x="24" y="54" width="12" height="28" {...F(c, 0.9)} /><rect x="44" y="38" width="12" height="44" {...F(c, 0.9)} /><rect x="64" y="22" width="12" height="60" {...F(c, 0.9)} /></g>,
  target: ({ c }) => <g><circle cx="50" cy="50" r="36" {...S(c)} /><circle cx="50" cy="50" r="22" {...S(c)} /><circle cx="50" cy="50" r="8" fill={c} /></g>,
  lock: ({ c }) => <g><rect x="22" y="44" width="56" height="42" rx="8" {...S(c)} {...F(c)} /><path d="M34 44V32a16 16 0 0 1 32 0v12" {...S(c)} /></g>,
  clock: ({ c }) => <g><circle cx="50" cy="50" r="36" {...S(c)} {...F(c, 0.15)} /><path d="M50 28v24l14 10" {...S(c)} /></g>,
  globe: ({ c }) => <g><circle cx="50" cy="50" r="36" {...S(c)} {...F(c, 0.12)} /><path d="M14 50h72M50 14c-14 18-14 54 0 72M50 14c14 18 14 54 0 72" {...S(c, 5)} /></g>,
  code: ({ c }) => <g><path d="M34 28L12 50l22 22M66 28l22 22-22 22M56 20L44 80" {...S(c, 7)} /></g>,
  check: ({ c }) => <path d="M18 52l20 20 44-46" {...S(c, 10)} />,
  cross: ({ c }) => <path d="M24 24l52 52M76 24L24 76" {...S(c, 10)} />,
  warn: ({ c }) => <g><path d="M50 12l40 72H10z" {...S(c)} {...F(c)} /><path d="M50 40v20" {...S(c, 7)} /><circle cx="50" cy="72" r="4" fill={c} /></g>,
  scissors: ({ c }) => <g><circle cx="26" cy="72" r="12" {...S(c)} /><circle cx="26" cy="28" r="12" {...S(c)} /><path d="M36 64L86 22M36 36l50 42" {...S(c)} /></g>,
  pin: ({ c }) => <g><path d="M50 88S20 58 20 38a30 30 0 0 1 60 0c0 20-30 50-30 50z" {...S(c)} {...F(c)} /><circle cx="50" cy="38" r="10" {...S(c)} /></g>,
  layers: ({ c }) => <g><path d="M50 14l38 18-38 18-38-18z" {...S(c)} {...F(c)} /><path d="M12 50l38 18 38-18M12 68l38 18 38-18" {...S(c)} /></g>,
  bolt: ({ c }) => <path d="M56 8L20 56h26l-4 36 38-50H54z" {...S(c)} {...F(c)} />,
  sparkle: ({ c }) => <g><path d="M50 10c4 22 14 32 36 36-22 4-32 14-36 36-4-22-14-32-36-36 22-4 32-14 36-36z" {...S(c, 5)} {...F(c)} /></g>,
  loop: ({ c }) => <g><path d="M78 40a30 30 0 1 0 4 22" {...S(c, 7)} /><path d="M84 20v22H62" {...S(c, 7)} /></g>,
  folder: ({ c }) => <path d="M12 26h26l8 10h42v46H12z" {...S(c)} {...F(c)} />,
  ruler: ({ c }) => <g><rect x="10" y="34" width="80" height="32" rx="6" {...S(c)} {...F(c)} /><path d="M24 34v12M38 34v18M52 34v12M66 34v18M80 34v12" {...S(c, 4)} /></g>,
  compass: ({ c }) => <g><circle cx="50" cy="50" r="36" {...S(c)} /><path d="M64 36L56 56 36 64l8-20z" {...S(c, 5)} {...F(c, 0.6)} /></g>,
  key: ({ c }) => <g><circle cx="32" cy="50" r="16" {...S(c)} {...F(c)} /><path d="M48 50h40M78 50v14M66 50v10" {...S(c)} /></g>,
  speaker: ({ c }) => <g><path d="M14 40h16l22-18v56L30 60H14z" {...S(c)} {...F(c)} /><path d="M64 36c6 8 6 20 0 28M74 26c12 14 12 34 0 48" {...S(c, 5)} /></g>,
  image: ({ c }) => <g><rect x="12" y="18" width="76" height="64" rx="8" {...S(c)} {...F(c, 0.12)} /><circle cx="34" cy="40" r="8" fill={c} /><path d="M14 76l24-22 16 14 12-10 22 18" {...S(c, 5)} /></g>,
  cpu: ({ c }) => <g><rect x="26" y="26" width="48" height="48" rx="6" {...S(c)} {...F(c)} /><path d="M38 14v12M50 14v12M62 14v12M38 74v12M50 74v12M62 74v12M14 38h12M14 50h12M14 62h12M74 38h12M74 50h12M74 62h12" {...S(c, 4)} /></g>,
  rocket: ({ c }) => <g><path d="M50 10c16 12 22 32 18 52H32c-4-20 2-40 18-52z" {...S(c)} {...F(c)} /><circle cx="50" cy="38" r="7" {...S(c, 4)} /><path d="M32 62l-12 14 18-2M68 62l12 14-18-2M42 74c2 8 4 12 8 16 4-4 6-8 8-16" {...S(c, 5)} /></g>,
  scale: ({ c }) => <g><path d="M50 14v70M28 84h44M18 30h64" {...S(c)} /><path d="M18 30L8 56h20zM82 30L72 56h20z" {...S(c, 5)} {...F(c)} /></g>,
  funnel: ({ c }) => <path d="M12 16h76L58 52v28l-16 8V52z" {...S(c)} {...F(c)} />,
  table: ({ c }) => <g><rect x="12" y="18" width="76" height="64" rx="6" {...S(c)} {...F(c, 0.12)} /><path d="M12 38h76M12 60h76M38 18v64M64 18v64" {...S(c, 4)} /></g>,
  trophy: ({ c }) => <g><path d="M30 14h40v24a20 20 0 0 1-40 0z" {...S(c)} {...F(c)} /><path d="M30 22H16c0 14 6 20 16 20M70 22h14c0 14-6 20-16 20M50 58v14M34 86h32l-4-14H38z" {...S(c, 5)} /></g>,
  dot: ({ c }) => <circle cx="50" cy="50" r="14" fill={c} />,
  arrowr: ({ c }) => <path d="M14 50h66M58 28l22 22-22 22" {...S(c, 8)} />,
  stack: ({ c }) => <g><rect x="18" y="16" width="64" height="18" rx="5" {...S(c, 5)} {...F(c, 0.3)} /><rect x="18" y="41" width="64" height="18" rx="5" {...S(c, 5)} {...F(c, 0.3)} /><rect x="18" y="66" width="64" height="18" rx="5" {...S(c, 5)} {...F(c, 0.3)} /></g>,
  numbers: ({ c }) => <g><rect x="10" y="22" width="80" height="56" rx="8" {...S(c, 5)} {...F(c, 0.12)} /><text x="50" y="58" fontSize="20" fontFamily="monospace" fontWeight="700" fill={c} textAnchor="middle">0.2 -1.4 0.7</text></g>,
  coins: ({ c }) => <g><ellipse cx="50" cy="70" rx="30" ry="10" {...S(c)} {...F(c)} /><path d="M20 70V54c0 6 14 10 30 10s30-4 30-10v16M20 54V38c0 6 14 10 30 10s30-4 30-10v16" {...S(c)} /><ellipse cx="50" cy="38" rx="30" ry="10" {...S(c)} {...F(c)} /></g>,
  hand: ({ c }) => <path d="M34 86c-8-6-20-20-22-30-1-5 5-8 9-4l9 10V22a6 6 0 0 1 12 0v22-30a6 6 0 0 1 12 0v30-24a6 6 0 0 1 12 0v26-18a6 6 0 0 1 12 0v34c0 14-6 24-16 28z" {...S(c, 5)} {...F(c)} />,
  notebook: ({ c }) => <g><rect x="22" y="10" width="58" height="80" rx="6" {...S(c)} {...F(c, 0.15)} /><path d="M14 24h14M14 42h14M14 60h14M14 78h14M38 32h30M38 46h30M38 60h20" {...S(c, 5)} /></g>,
  sticky: ({ c }) => <g><path d="M16 16h68v50L66 84H16z" {...S(c)} {...F(c, 0.3)} /><path d="M66 84V66h18M28 34h40M28 48h30" {...S(c, 5)} /></g>,
  eye: ({ c }) => <g><path d="M8 50c12-20 26-30 42-30s30 10 42 30c-12 20-26 30-42 30S20 70 8 50z" {...S(c)} {...F(c)} /><circle cx="50" cy="50" r="12" fill={c} /></g>,
  shield: ({ c }) => <g><path d="M50 10l34 12v26c0 20-14 34-34 42-20-8-34-22-34-42V22z" {...S(c)} {...F(c)} /><path d="M34 50l12 12 22-22" {...S(c, 6)} /></g>,
  plug: ({ c }) => <g><path d="M36 10v20M64 10v20M26 30h48v14a24 24 0 0 1-48 0zM50 68v22" {...S(c)} {...F(c)} /></g>,
  map: ({ c }) => <g><path d="M12 22l24-10 28 10 24-10v66l-24 10-28-10-24 10z" {...S(c)} {...F(c)} /><path d="M36 12v66M64 22v66" {...S(c, 4)} /></g>,
  crane: ({ c }) => <g><path d="M24 88V14h10v74M14 88h34M34 18h52M34 18l20 18M86 18v26" {...S(c)} /><rect x="78" y="44" width="16" height="14" {...S(c, 4)} {...F(c)} /></g>,
  mic: ({ c }) => <g><rect x="36" y="10" width="28" height="48" rx="14" {...S(c)} {...F(c)} /><path d="M24 46a26 26 0 0 0 52 0M50 72v16M36 88h28" {...S(c)} /></g>,
  rss: ({ c }) => <g><circle cx="24" cy="76" r="8" fill={c} /><path d="M16 46a38 38 0 0 1 38 38M16 18a66 66 0 0 1 66 66" {...S(c, 8)} /></g>,
};

export const Icon: React.FC<{ name: string; size: number; color: string }> = ({ name, size, color }) => {
  const draw = I[name] || I.dot;
  return <svg width={size} height={size} viewBox="0 0 100 100">{draw({ c: color })}</svg>;
};
