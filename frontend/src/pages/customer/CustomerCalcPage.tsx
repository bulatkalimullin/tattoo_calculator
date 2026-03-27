import { useQuery } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { QRCodeSVG } from "qrcode.react";
import { useEffect, useMemo, useRef } from "react";
import { useSearchParams } from "react-router-dom";
import { BodyMapMotion, type BodyZone } from "../../components/BodyMap/BodyMapMotion";
import { SkeletonChart } from "../../components/ui/SkeletonChart";
import { postJson } from "../../api";
import { useCalcStore } from "../../store/useCalcStore";

type Catalog = {
  styles: { id: number; name: string; complexity_multiplier: number }[];
  bodyParts: { id: number; zone_name: string }[];
};

const ZONE_LAYOUT: Record<string, { x: number; y: number; label: string }> = {
  forearm: { x: 42, y: 55, label: "Предплечье" },
  elbow: { x: 38, y: 48, label: "Локоть" },
  ribs: { x: 50, y: 38, label: "Рёбра" },
};

function zonesFromParts(parts: Catalog["bodyParts"]): BodyZone[] {
  return parts.map((p) => {
      const lay = ZONE_LAYOUT[p.zone_name] ?? { x: 50, y: 50, label: p.zone_name };
      return { id: p.id, label: lay.label, x: lay.x, y: lay.y };
    });
}

type RangeRes = {
  price_low: number;
  price_high: number;
  area_cm2: number;
  k_style: number;
  k_skin: number;
};

export default function CustomerCalcPage() {
  const [params] = useSearchParams();
  const vibrated = useRef(false);
  const {
    widthCm,
    heightCm,
    bodyPartId,
    styleId,
    priceLow,
    priceHigh,
    setDimensions,
    setBodyPart,
    setStyleId,
    setRange,
  } = useCalcStore();

  const deepLinkKey = params.toString();
  useEffect(() => {
    const sp = new URLSearchParams(deepLinkKey);
    const w = sp.get("w");
    const h = sp.get("h");
    const s = sp.get("s");
    const b = sp.get("b");
    const st = useCalcStore.getState();
    if (w || h) {
      setDimensions(Number(w ?? st.widthCm), Number(h ?? st.heightCm));
    }
    if (s) setStyleId(Number(s));
    if (b) setBodyPart(Number(b));
  }, [deepLinkKey, setBodyPart, setDimensions, setStyleId]);

  const catalog = useQuery({
    queryKey: ["catalog-min"],
    queryFn: async () => {
      const [styles, bodyParts] = await Promise.all([
        fetch("/api/v1/catalog/styles").then((r) => r.json()),
        fetch("/api/v1/catalog/body-parts").then((r) => r.json()),
      ]);
      return { styles, bodyParts } as Catalog;
    },
  });

  useEffect(() => {
    const d = catalog.data;
    if (!d) return;
    if (d.bodyParts[0] && bodyPartId == null) setBodyPart(d.bodyParts[0].id);
    if (d.styles[0] && styleId == null) setStyleId(d.styles[0].id);
  }, [catalog.data, bodyPartId, styleId, setBodyPart, setStyleId]);

  const bodyZones = useMemo(
    () => (catalog.data ? zonesFromParts(catalog.data.bodyParts) : []),
    [catalog.data]
  );

  const rangeQuery = useQuery({
    queryKey: ["public-range", widthCm, heightCm, bodyPartId, styleId],
    queryFn: () =>
      postJson<RangeRes>("/api/v1/public/estimate-range", {
        style_id: styleId!,
        width_cm: widthCm,
        height_cm: heightCm,
        body_part_id: bodyPartId,
      }),
    enabled: Boolean(styleId && bodyPartId && widthCm > 0 && heightCm > 0),
  });

  useEffect(() => {
    if (rangeQuery.data) {
      setRange(rangeQuery.data.price_low, rangeQuery.data.price_high);
      if (!vibrated.current && typeof navigator !== "undefined" && navigator.vibrate) {
        navigator.vibrate(12);
        vibrated.current = true;
      }
    }
  }, [rangeQuery.data, setRange]);

  const qrValue = useMemo(() => {
    const base = typeof window !== "undefined" ? window.location.origin : "";
    const q = new URLSearchParams({
      w: String(widthCm),
      h: String(heightCm),
      s: String(styleId ?? ""),
      b: String(bodyPartId ?? ""),
    });
    return `${base}/calc?${q.toString()}`;
  }, [widthCm, heightCm, styleId, bodyPartId]);

  if (catalog.isLoading) return <div className="page-pad muted">Загрузка…</div>;

  return (
    <div className="page-pad customer-flow">
      <h2>Визуальный путь</h2>
      <p className="muted">Выберите зону на силуэте, размер и стиль.</p>

      <div className="card customer-flow__grid">
        <div>
          <h3>Анатомия</h3>
          <BodyMapMotion
            bodyPartId={bodyPartId}
            onSelect={(id) => setBodyPart(id)}
            zones={bodyZones.length ? bodyZones : undefined}
          />
        </div>
        <div className="customer-flow__controls">
          <label>
            Ширина, см
            <input
              type="range"
              min={3}
              max={40}
              value={widthCm}
              onChange={(e) => setDimensions(Number(e.target.value), heightCm)}
            />
            <span className="slider-val">{widthCm} см</span>
          </label>
          <label>
            Высота, см
            <input
              type="range"
              min={3}
              max={40}
              value={heightCm}
              onChange={(e) => setDimensions(widthCm, Number(e.target.value))}
            />
            <span className="slider-val">{heightCm} см</span>
          </label>
          <div className="size-compare">
            <div className="size-compare__a4" title="Лист A4 ~21×29.7 см">
              <span>A4</span>
            </div>
            <div
              className="size-compare__tattoo"
              style={{
                width: `${Math.min(100, (widthCm / 21) * 100)}%`,
                height: `${Math.min(100, (heightCm / 29.7) * 100)}%`,
              }}
              title="Ваш размер относительно A4"
            />
          </div>
        </div>
      </div>

      <div className="card">
        <h3>Стиль</h3>
        <div className="style-scroller">
          {catalog.data?.styles.map((s) => (
            <motion.button
              key={s.id}
              type="button"
              className={`style-card ${styleId === s.id ? "style-card--on" : ""}`}
              onClick={() => setStyleId(s.id)}
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
            >
              <div className="style-card__tex" />
              <div className="style-card__meta">
                <strong>{s.name}</strong>
                <span className="muted small">K={s.complexity_multiplier}</span>
              </div>
            </motion.button>
          ))}
        </div>
      </div>

      <motion.div
        className="card result-strip glass-panel"
        initial={false}
        animate={{ opacity: rangeQuery.isFetching ? 0.65 : 1 }}
      >
        <h3>Ориентировочно</h3>
        {rangeQuery.isFetching && <SkeletonChart />}
        {priceLow != null && priceHigh != null ? (
          <p className="result-strip__price">
            {Math.round(priceLow).toLocaleString("ru-RU")} –{" "}
            {Math.round(priceHigh).toLocaleString("ru-RU")} ₽
          </p>
        ) : (
          <p className="muted">Подберите параметры выше</p>
        )}
        {rangeQuery.isError && <p className="error-text">Не удалось посчитать вилку</p>}
      </motion.div>

      <div className="card qr-block">
        <h3>Показать мастерам Нижнекамска</h3>
        <p className="muted small">QR с параметрами расчёта</p>
        <div className="qr-wrap">
          <QRCodeSVG value={qrValue} size={160} fgColor="#e2e8f0" bgColor="#121212" />
        </div>
      </div>
    </div>
  );
}
