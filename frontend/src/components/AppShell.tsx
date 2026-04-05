import { NavLink, Outlet } from "react-router-dom";
import { useCurrentUser } from "../auth/CurrentUserContext";

function AppShell() {
  const { user, loading, error } = useCurrentUser();

  return (
    <div className="app-shell">
      <aside className="app-sidebar">
        <div className="brand-block">
          <span className="brand-kicker">Internal Security</span>
          <h1>DLP Monitoring Hub</h1>
          <p>Centralized alert triage for Strac, Purview, and Trustifi.</p>
        </div>

        <section className="user-panel" aria-label="Current user">
          <strong>Current user</strong>
          {loading ? <p>Loading access profile...</p> : null}
          {!loading && error ? <p>{error}</p> : null}
          {!loading && user ? (
            <>
              <p>{user.name}</p>
              <p>{user.email}</p>
              <span className="user-role">{user.role.replaceAll("_", " ")}</span>
              {!user.permissions.can_write ? <p className="user-note">Readonly audit mode: write actions are disabled.</p> : null}
            </>
          ) : null}
        </section>

        <nav className="nav-list" aria-label="Primary navigation">
          <NavLink to="/" end className={({ isActive }) => (isActive ? "nav-item active" : "nav-item")}>
            Dashboard
          </NavLink>
          <NavLink to="/alerts" className={({ isActive }) => (isActive ? "nav-item active" : "nav-item")}>
            Alerts
          </NavLink>
          <NavLink to="/cases" className={({ isActive }) => (isActive ? "nav-item active" : "nav-item")}>
            Cases
          </NavLink>
        </nav>
      </aside>

      <div className="app-content">
        <Outlet />
      </div>
    </div>
  );
}

export default AppShell;
