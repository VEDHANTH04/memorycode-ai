import { useEffect, useState } from 'react'
import { NavLink, Outlet, useLocation } from 'react-router-dom'
import { BrainCircuit, Code2, Database, FlaskConical, LayoutDashboard, Menu, X } from 'lucide-react'
import { api } from '../services/api'

const navigation = [
  { to: '/', label: 'Dashboard', icon: LayoutDashboard, end: true },
  { to: '/review', label: 'Review workspace', icon: Code2 },
  { to: '/memories', label: 'Memory explorer', icon: Database },
  { to: '/demo', label: 'Memory demo', icon: FlaskConical },
]

function ServiceDot({ active, label }) {
  return (
    <span className="inline-flex items-center gap-1.5 text-[11px] text-zinc-500">
      <span className={`h-1.5 w-1.5 rounded-full ${active ? 'bg-emerald-400' : 'bg-zinc-700'}`} />
      {label}
    </span>
  )
}

export default function Layout() {
  const [mobileOpen, setMobileOpen] = useState(false)
  const [health, setHealth] = useState(null)
  const location = useLocation()

  useEffect(() => {
    let active = true
    api.health()
      .then((payload) => active && setHealth(payload))
      .catch(() => active && setHealth(null))
    return () => { active = false }
  }, [])

  useEffect(() => setMobileOpen(false), [location.pathname])

  return (
    <div className="min-h-screen bg-ink-950 text-zinc-100">
      <header className="fixed inset-x-0 top-0 z-40 border-b border-ink-700 bg-ink-950/95 backdrop-blur-sm lg:hidden">
        <div className="flex h-16 items-center justify-between px-4">
          <Brand />
          <button
            type="button"
            onClick={() => setMobileOpen((value) => !value)}
            className="rounded-md border border-ink-700 p-2 text-zinc-300"
            aria-label="Toggle navigation"
          >
            {mobileOpen ? <X size={20} /> : <Menu size={20} />}
          </button>
        </div>
        {mobileOpen && (
          <nav className="border-t border-ink-700 bg-ink-900 p-3">
            {navigation.map(({ to, label, icon: Icon, end }) => (
              <NavLink
                key={to}
                to={to}
                end={end}
                className={({ isActive }) => `mb-1 flex items-center gap-3 rounded-md px-3 py-2.5 text-sm ${isActive ? 'bg-ink-800 text-white' : 'text-zinc-400'}`}
              >
                <Icon size={17} />
                {label}
              </NavLink>
            ))}
          </nav>
        )}
      </header>

      <aside className="fixed inset-y-0 left-0 z-30 hidden w-64 border-r border-ink-700 bg-ink-900 lg:flex lg:flex-col">
        <div className="border-b border-ink-700 px-5 py-5">
          <Brand />
        </div>
        <nav className="flex-1 space-y-1 p-3">
          {navigation.map(({ to, label, icon: Icon, end }) => (
            <NavLink
              key={to}
              to={to}
              end={end}
              className={({ isActive }) => `group flex items-center gap-3 rounded-md px-3 py-2.5 text-sm transition ${isActive ? 'bg-ink-800 text-white' : 'text-zinc-400 hover:bg-ink-850 hover:text-zinc-200'}`}
            >
              <Icon size={18} className="text-zinc-500 group-hover:text-zinc-300" />
              {label}
            </NavLink>
          ))}
        </nav>
        <div className="border-t border-ink-700 p-4">
          <p className="eyebrow mb-3">Integration status</p>
          <div className="flex flex-col gap-2">
            <ServiceDot active={health?.groq_configured} label="Groq AI" />
            <ServiceDot active={health?.hindsight_configured} label="Hindsight memory" />
          </div>
          <p className="mt-3 text-[11px] leading-5 text-zinc-600">
            Bank: <span className="font-mono text-zinc-500">{health?.hindsight_bank_id || 'unavailable'}</span>
          </p>
        </div>
      </aside>

      <main className="min-h-screen pt-16 lg:ml-64 lg:pt-0">
        <Outlet />
      </main>
    </div>
  )
}

function Brand() {
  return (
    <div className="flex items-center gap-3">
      <div className="flex h-9 w-9 items-center justify-center rounded-md border border-emerald-500/30 bg-emerald-500/10 text-emerald-400">
        <BrainCircuit size={20} />
      </div>
      <div>
        <p className="text-sm font-semibold tracking-tight text-white">MEMORYCODE AI</p>
        <p className="text-[10px] tracking-wide text-zinc-600">Code Review That Remembers</p>
      </div>
    </div>
  )
}
