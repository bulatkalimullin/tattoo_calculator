import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { fetchAdmin, patchAdmin } from "../../api";
import { SkeletonChart } from "../../components/ui/SkeletonChart";

type ParseRun = {
  id: number;
  started_at: string;
  finished_at: string | null;
  status: string;
  error_message: string | null;
  rows_inserted: number;
};

export default function AdminHubPage() {
  const qc = useQueryClient();
  const [token, setToken] = useState(localStorage.getItem("inkscale_admin") || "dev-parse-token");
  const [mid, setMid] = useState("1");
  const [price, setPrice] = useState("500");
  const [reason, setReason] = useState("manual fix");

  const runs = useQuery({
    queryKey: ["parse-runs", token],
    queryFn: () => fetchAdmin<ParseRun[]>("/api/v1/admin/parse-runs?limit=30", token),
    enabled: Boolean(token),
  });

  async function saveToken() {
    localStorage.setItem("inkscale_admin", token);
    qc.invalidateQueries({ queryKey: ["parse-runs"] });
  }

  async function applyOverride() {
    await patchAdmin(`/api/v1/admin/materials/${mid}/price`, { price: Number(price), reason }, token);
    alert("Цена обновлена");
  }

  return (
    <div className="page-pad admin-hub">
      <h2>Data Health Monitor</h2>
      <div className="card glass-panel">
        <label>X-Admin-Token</label>
        <input value={token} onChange={(e) => setToken(e.target.value)} />
        <button type="button" className="btn btn--primary" onClick={saveToken}>
          Сохранить токен
        </button>
      </div>

      <div className="card">
        <h3>Лог парсинга</h3>
        <table className="data-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>Старт</th>
              <th>Статус</th>
              <th>Строк</th>
              <th>Ошибка</th>
            </tr>
          </thead>
          <tbody>
            {runs.isLoading && (
              <tr>
                <td colSpan={5} className="table-skel">
                  <SkeletonChart />
                </td>
              </tr>
            )}
            {runs.data?.map((r) => (
              <tr key={r.id}>
                <td>{r.id}</td>
                <td className="small">{r.started_at}</td>
                <td>
                  <span className={r.status === "success" ? "badge badge--ok" : "badge badge--err"}>
                    {r.status}
                  </span>
                </td>
                <td>{r.rows_inserted}</td>
                <td className="small error-text">{r.error_message ?? "—"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="card">
        <h3>Manual Override</h3>
        <div className="grid2">
          <label>
            material_id
            <input value={mid} onChange={(e) => setMid(e.target.value)} />
          </label>
          <label>
            Новая медиана, ₽
            <input value={price} onChange={(e) => setPrice(e.target.value)} />
          </label>
        </div>
        <label>Причина</label>
        <input value={reason} onChange={(e) => setReason(e.target.value)} />
        <button type="button" className="btn btn--primary" style={{ marginTop: 8 }} onClick={applyOverride}>
          Применить
        </button>
      </div>
    </div>
  );
}
