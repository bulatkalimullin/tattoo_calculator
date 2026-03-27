import { Outlet } from "react-router-dom";
import { TabBar } from "./TabBar";
import { Sidebar } from "./Sidebar";

export const hubNavItems = [
  { to: "/calc", label: "Клиент", icon: "◇" },
  { to: "/master", label: "Мастер", icon: "◈" },
  { to: "/admin", label: "Админ", icon: "◎" },
];

export function AppShell() {
  return (
    <div className="app-shell">
      <aside className="app-sidebar-desktop">
        <Sidebar items={hubNavItems} />
      </aside>
      <main className="app-main">
        <Outlet />
      </main>
      <nav className="app-tabbar-mobile" aria-label="Основная навигация">
        <TabBar items={hubNavItems} />
      </nav>
    </div>
  );
}
