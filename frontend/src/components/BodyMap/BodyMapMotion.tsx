import { motion } from "framer-motion";
import { useState } from "react";

export type BodyZone = { id: number; label: string; x: number; y: number };

const DEFAULT_ZONES: BodyZone[] = [
  { id: 1, label: "Предплечье", x: 42, y: 55 },
  { id: 2, label: "Локоть", x: 38, y: 48 },
  { id: 3, label: "Рёбра", x: 50, y: 38 },
];

type Props = {
  bodyPartId: number | null;
  onSelect: (id: number) => void;
  zones?: BodyZone[];
};

export function BodyMapMotion({ bodyPartId, onSelect, zones = DEFAULT_ZONES }: Props) {
  const [hover, setHover] = useState<number | null>(null);
  const selected = zones.find((z) => z.id === bodyPartId);

  return (
    <motion.div
      className="body-map-wrap"
      animate={{
        scale: selected ? 1.08 : 1,
        x: selected ? -(selected.x - 50) * 0.15 : 0,
        y: selected ? -(selected.y - 45) * 0.12 : 0,
      }}
      transition={{ type: "spring", stiffness: 120, damping: 18 }}
    >
      <svg viewBox="0 0 100 100" className="body-map-svg">
        <defs>
          <linearGradient id="bmG" x1="0" x2="1">
            <stop offset="0%" stopColor="#1e2a3d" />
            <stop offset="100%" stopColor="#0c1018" />
          </linearGradient>
        </defs>
        <ellipse cx="50" cy="45" rx="22" ry="35" fill="url(#bmG)" stroke="var(--ink-border)" />
        <ellipse cx="50" cy="18" rx="12" ry="12" fill="#1a2233" stroke="var(--ink-border)" />
        {zones.map((z) => {
          const active = bodyPartId === z.id || hover === z.id;
          return (
            <motion.circle
              key={z.id}
              cx={z.x}
              cy={z.y}
              r={active ? 5.5 : 4}
              fill={active ? "var(--ink-accent)" : "#3a4a60"}
              stroke="var(--ink-accent-dim)"
              strokeWidth={0.6}
              style={{ cursor: "pointer" }}
              onMouseEnter={() => setHover(z.id)}
              onMouseLeave={() => setHover(null)}
              onClick={() => onSelect(z.id)}
              initial={false}
              animate={{ opacity: 1 }}
              whileTap={{ scale: 0.92 }}
            />
          );
        })}
      </svg>
    </motion.div>
  );
}
