import { NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'
import { MessageSquare, FileText, LogOut, LayoutDashboard, Settings, Shield } from 'lucide-react'
import type { ReactNode } from 'react'

const navItems = [
  { to: '/', icon: LayoutDashboard, label: 'Dashboard' },
  { to: '/chat', icon: MessageSquare, label: 'Chat' },
  { to: '/documents', icon: FileText, label: 'Docs' },
  { to: '/settings', icon: Settings, label: 'Settings' },
]

export function Layout({ children }: { children: ReactNode }) {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  return (
    <div className="flex h-screen w-full overflow-hidden bg-base">
      {/* ── Left Rail ── */}
      <aside className="flex w-16 flex-col items-center border-r border-border bg-surface py-6">
        {/* Logo */}
        <NavLink to="/" className="mb-10 flex h-10 w-10 items-center justify-center rounded-lg bg-accent-glow ring-1 ring-accent/30 transition-all hover:scale-105">
          <Shield size={20} className="text-accent" />
        </NavLink>

        {/* Nav */}
        <nav className="flex flex-1 flex-col gap-2">
          {navItems.map(({ to, icon: Icon, label }) => (
            <NavLink
              key={to}
              to={to}
              className={({ isActive }) =>
                `group relative flex h-10 w-10 items-center justify-center rounded-lg transition-colors ${
                  isActive
                    ? 'bg-accent-glow text-accent'
                    : 'text-text-muted hover:bg-surface-raised hover:text-text-secondary'
                }`
              }
            >
              <Icon size={20} />
              <span className="absolute left-14 z-50 rounded bg-surface-raised px-2 py-1 font-mono text-xs text-text-primary opacity-0 transition-opacity group-hover:opacity-100 pointer-events-none whitespace-nowrap">
                {label}
              </span>
            </NavLink>
          ))}
        </nav>

        {/* Logout */}
        <button
          onClick={handleLogout}
          className="flex h-10 w-10 items-center justify-center rounded-lg text-text-muted transition-colors hover:bg-danger-glow hover:text-danger"
          title="Logout"
        >
          <LogOut size={18} />
        </button>
      </aside>

      {/* ── Main Content ── */}
      <main className="flex flex-1 flex-col overflow-hidden">
        {/* Top bar */}
        <header className="flex h-14 items-center justify-between border-b border-border px-6">
          <div className="flex items-center gap-3">
            <span className="font-display text-sm font-semibold tracking-wider text-text-primary uppercase">
              企业级 RAG 智能问答平台
            </span>
            <span className="font-mono text-[10px] text-text-muted uppercase tracking-widest">
              Knowledge Agent
            </span>
          </div>
          <div className="flex items-center gap-4">
            <div className="text-right">
              <p className="font-display text-xs font-medium text-text-primary">
                {user?.display_name}
              </p>
              <p className="font-mono text-[10px] text-text-muted uppercase">
                {user?.role}
              </p>
            </div>
            <div className="flex h-8 w-8 items-center justify-center rounded-full bg-accent-glow ring-1 ring-accent/30">
              <span className="font-mono text-xs font-bold text-accent">
                {user?.display_name?.charAt(0)?.toUpperCase()}
              </span>
            </div>
          </div>
        </header>

        {/* Page content */}
        <div className="flex-1 overflow-hidden">{children}</div>
      </main>
    </div>
  )
}
