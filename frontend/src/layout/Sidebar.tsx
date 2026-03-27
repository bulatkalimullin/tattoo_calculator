import { NavLink } from "react-router-dom";

type Item = { to: string; label: string; icon: string };

export function Sidebar({ items }: { items: Item[] }) {
  return (
    <div className="sidebar">
      <div className="sidebar__brand">InkScale NK</div>
      <nav className="sidebar__nav">
        {items.map((t) => (
          <NavLink
            key={t.to}
            to={t.to}
            className={({ isActive }) => `sidebar__link ${isActive ? "sidebar__link--active" : ""}`}
          >
            <span className="sidebar__icon">{t.icon}</span>
            {t.label}
          </NavLink>
        ))}
      </nav>
    </div>
  );
}
