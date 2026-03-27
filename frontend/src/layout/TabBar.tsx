import { NavLink } from "react-router-dom";

type Item = { to: string; label: string; icon: string };

export function TabBar({ items }: { items: Item[] }) {
  return (
    <div className="tab-bar">
      {items.map((t) => (
        <NavLink
          key={t.to}
          to={t.to}
          className={({ isActive }) => `tab-bar__link ${isActive ? "tab-bar__link--active" : ""}`}
        >
          <span className="tab-bar__icon">{t.icon}</span>
          <span className="tab-bar__label">{t.label}</span>
        </NavLink>
      ))}
    </div>
  );
}
