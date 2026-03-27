import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useEffect, useMemo, useState } from "react";
import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import {
  deleteAuth,
  fetchAuth,
  fetchJson,
  postAuth,
  postJson,
} from "../../api";
import { SkeletonChart } from "../../components/ui/SkeletonChart";

type Me = { id: number; name: string; base_rate: number };
type FavRow = { material_id: number; name: string; median_now: number; median_prev_week: number | null; price_up: boolean };
type Fav = { id: number; material_id: number; name: string };
type CatalogMat = { id: number; name: string; normalized_key: string; brand_id: number };

export default function MasterHubPage() {
  const qc = useQueryClient();
  const [email, setEmail] = useState("master@inkscale.local");
  const [password, setPassword] = useState("password123");
  const [logged, setLogged] = useState(!!localStorage.getItem("inkscale_token"));
  const [addMid, setAddMid] = useState("1");
  const [chartMid, setChartMid] = useState(1);
  const [fullscreen, setFullscreen] = useState(false);
  const [sessionRent, setSessionRent] = useState(500);
  const [hours, setHours] = useState(3);
  const [mat1Id, setMat1Id] = useState(0);
  const [mat2Id, setMat2Id] = useState(0);
  const [qty1, setQty1] = useState(1);
  const [qty2, setQty2] = useState(0.5);
  const [styleId, setStyleId] = useState(3);
  const [bodyPartId, setBodyPartId] = useState<number | null>(1);
  const [estResult, setEstResult] = useState<string | null>(null);

  const me = useQuery({
    queryKey: ["master-me"],
    queryFn: () => fetchAuth<Me>("/api/v1/master/me"),
    enabled: logged,
  });

  const favorites = useQuery({
    queryKey: ["favorites"],
    queryFn: () => fetchAuth<Fav[]>("/api/v1/master/favorites"),
    enabled: logged && me.isSuccess,
  });

  const prices = useQuery({
    queryKey: ["fav-prices"],
    queryFn: () => fetchAuth<FavRow[]>("/api/v1/master/favorites/prices"),
    enabled: logged && me.isSuccess,
  });

  const catalogMaterials = useQuery({
    queryKey: ["catalog-materials"],
    queryFn: () => fetchJson<CatalogMat[]>("/api/v1/catalog/materials"),
    enabled: logged && me.isSuccess,
  });

  useEffect(() => {
    const list = catalogMaterials.data;
    if (!list?.length) return;
    const sorted = [...list].sort((a, b) => a.id - b.id);
    setMat1Id((m1) => m1 || sorted[0].id);
    setMat2Id((m2) => m2 || sorted[1]?.id || sorted[0].id);
  }, [catalogMaterials.data]);

  const analytics = useQuery({
    queryKey: ["analytics", chartMid],
    queryFn: () =>
      fetchJson<{ points: { t: string; price: number }[] }>(`/api/v1/analytics/${chartMid}`),
    enabled: chartMid > 0,
  });

  const chartData = useMemo(
    () => analytics.data?.points.map((p) => ({ name: p.t, price: p.price })) ?? [],
    [analytics.data]
  );

  async function login() {
    const r = await postJson<{ access_token: string }>("/api/v1/auth/login", {
      email,
      password,
    });
    localStorage.setItem("inkscale_token", r.access_token);
    setLogged(true);
    qc.invalidateQueries();
  }

  function logout() {
    localStorage.removeItem("inkscale_token");
    setLogged(false);
  }

  async function addFavorite() {
    await postAuth("/api/v1/master/favorites", { material_id: Number(addMid) });
    qc.invalidateQueries({ queryKey: ["favorites"] });
    qc.invalidateQueries({ queryKey: ["fav-prices"] });
  }

  async function removeFav(mid: number) {
    await deleteAuth(`/api/v1/master/favorites/${mid}`);
    qc.invalidateQueries({ queryKey: ["favorites"] });
    qc.invalidateQueries({ queryKey: ["fav-prices"] });
  }

  async function runEstimate() {
    if (!me.data) return;
    try {
      if (!mat1Id || !mat2Id) return;
      const body = {
        master_id: me.data.id,
        style_id: styleId,
        body_part_id: bodyPartId,
        t_est_hours: hours,
        session_rent: sessionRent,
        materials: [
          { material_id: mat1Id, quantity: qty1 },
          { material_id: mat2Id, quantity: qty2 },
        ],
      };
      const r = await postJson<{ total_price: number; breakdown: Record<string, unknown> }>(
        "/api/v1/estimate",
        body
      );
      const snap = r.breakdown as { breakdown?: Record<string, number> };
      const b = snap.breakdown ?? {};
      setEstResult(
        `Клиенту: ${r.total_price.toFixed(0)} ₽ · Себестоимость расходников: ${(b.consumables_cost ?? 0).toFixed(0)} ₽ · Чистая прибыль: ${(b.net_profit ?? 0).toFixed(0)} ₽`
      );
    } catch (e) {
      setEstResult(String(e));
    }
  }

  if (!logged) {
    return (
      <div className="page-pad">
        <h2>Мастер · вход</h2>
        <div className="card glass-panel" style={{ maxWidth: 360 }}>
          <label>Email</label>
          <input value={email} onChange={(e) => setEmail(e.target.value)} />
          <label>Пароль</label>
          <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} />
          <button type="button" className="btn btn--primary" style={{ marginTop: 12 }} onClick={login}>
            Войти
          </button>
          <p className="muted small">Telegram Login — позже; сейчас JWT.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="page-pad master-hub">
      <div className="row-between">
        <h2>Command Center</h2>
        <button type="button" className="btn btn--ghost" onClick={logout}>
          Выйти
        </button>
      </div>
      <p className="muted">
        {me.data?.name} · ставка {me.data?.base_rate} ₽/ч
      </p>

      <div className="card">
        <h3>Избранные материалы</h3>
        <div className="row gap">
          <input value={addMid} onChange={(e) => setAddMid(e.target.value)} style={{ width: 80 }} />
          <button type="button" className="btn btn--primary" onClick={addFavorite}>
            Добавить по id
          </button>
        </div>
        <ul className="fav-list">
          {favorites.data?.map((f) => (
            <li key={f.id} className="fav-list__item">
              <span>{f.name}</span>
              <button type="button" className="btn btn--ghost" onClick={() => removeFav(f.material_id)}>
                ×
              </button>
            </li>
          ))}
        </ul>
        <h4>Маркет (тренд)</h4>
        <table className="data-table">
          <thead>
            <tr>
              <th>Материал</th>
              <th>Сейчас</th>
              <th>Неделя−2</th>
              <th />
            </tr>
          </thead>
          <tbody>
            {prices.data?.map((r) => (
              <tr key={r.material_id}>
                <td>{r.name}</td>
                <td>{r.median_now.toFixed(0)}</td>
                <td>{r.median_prev_week != null ? r.median_prev_week.toFixed(0) : "—"}</td>
                <td>{r.price_up ? <span className="badge badge--up">▲ цена</span> : null}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="card">
        <h3>Конструктор сеанса</h3>
        <div className="grid2">
          <label>
            Часы
            <input type="number" min={0} step={0.5} value={hours} onChange={(e) => setHours(Number(e.target.value))} />
          </label>
          <label>
            Аренда места (сеанс), ₽
            <input type="number" min={0} value={sessionRent} onChange={(e) => setSessionRent(Number(e.target.value))} />
          </label>
          <label>
            style_id
            <input type="number" value={styleId} onChange={(e) => setStyleId(Number(e.target.value))} />
          </label>
          <label>
            body_part_id
            <input type="number" value={bodyPartId ?? ""} onChange={(e) => setBodyPartId(Number(e.target.value) || null)} />
          </label>
          <label>
            Материал 1
            <select
              value={mat1Id || ""}
              onChange={(e) => setMat1Id(Number(e.target.value))}
              disabled={!catalogMaterials.data?.length}
            >
              {catalogMaterials.data?.map((m) => (
                <option key={m.id} value={m.id}>
                  {m.name}
                </option>
              ))}
            </select>
          </label>
          <label>
            Кол-во (мат. 1)
            <input type="number" min={0} step={0.1} value={qty1} onChange={(e) => setQty1(Number(e.target.value))} />
          </label>
          <label>
            Материал 2
            <select
              value={mat2Id || ""}
              onChange={(e) => setMat2Id(Number(e.target.value))}
              disabled={!catalogMaterials.data?.length}
            >
              {catalogMaterials.data?.map((m) => (
                <option key={m.id} value={m.id}>
                  {m.name}
                </option>
              ))}
            </select>
          </label>
          <label>
            Кол-во (мат. 2)
            <input type="number" min={0} step={0.1} value={qty2} onChange={(e) => setQty2(Number(e.target.value))} />
          </label>
        </div>
        <button type="button" className="btn btn--primary" onClick={runEstimate}>
          Рассчитать прибыль
        </button>
        {estResult && <p className="result-text">{estResult}</p>}
      </div>

      <div className={`card chart-card ${fullscreen ? "chart-card--fs" : ""}`}>
        <div className="row-between">
          <h3>График</h3>
          <div className="row gap">
            <input type="number" min={1} value={chartMid} onChange={(e) => setChartMid(Number(e.target.value))} />
            <button type="button" className="btn btn--ghost" onClick={() => setFullscreen((v) => !v)}>
              {fullscreen ? "Окно" : "На весь экран"}
            </button>
          </div>
        </div>
        <div className={fullscreen ? "chart-fs-inner" : ""} style={{ height: fullscreen ? "70vh" : 280 }}>
          {analytics.isLoading ? (
            <SkeletonChart className="skeleton-chart--tall" />
          ) : (
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={chartData}>
                <CartesianGrid stroke="var(--ink-border)" />
                <XAxis dataKey="name" stroke="var(--ink-text-muted)" />
                <YAxis stroke="var(--ink-text-muted)" />
                <Tooltip />
                <Line type="monotone" dataKey="price" stroke="var(--ink-accent)" dot={false} />
              </LineChart>
            </ResponsiveContainer>
          )}
        </div>
      </div>
    </div>
  );
}
