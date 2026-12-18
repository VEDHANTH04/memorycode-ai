import { AlertTriangle, CheckCircle2, Database, Inbox, LoaderCircle, XCircle } from 'lucide-react'

export function ErrorBanner({ error, onDismiss }) {
  if (!error) return null
  const message = typeof error === 'string' ? error : error.message || 'Something went wrong.'
  return (
    <div className="flex items-start gap-3 rounded-md border border-red-500/30 bg-red-500/5 p-4 text-sm text-red-200">
      <XCircle size={18} className="mt-0.5 shrink-0 text-red-400" />
      <div className="min-w-0 flex-1">
        <p className="font-medium">Request failed</p>
        <p className="mt-1 break-words text-red-200/70">{message}</p>
      </div>
      {onDismiss && (
        <button type="button" onClick={onDismiss} className="text-red-300/60 hover:text-red-200" aria-label="Dismiss error">
          ×
        </button>
      )}
    </div>
  )
}

export function LoadingPanel({ label = 'Loading' }) {
  return (
    <div className="flex items-center justify-center gap-2 py-16 text-sm text-zinc-500">
      <LoaderCircle size={17} className="animate-spin" />
      {label}
    </div>
  )
}

export function EmptyState({ title, description, icon: Icon = Inbox }) {
  return (
    <div className="flex flex-col items-center justify-center px-6 py-14 text-center">
      <div className="mb-4 flex h-11 w-11 items-center justify-center rounded-md border border-ink-700 bg-ink-800 text-zinc-500">
        <Icon size={20} />
      </div>
      <h3 className="text-sm font-medium text-zinc-200">{title}</h3>
      <p className="mt-1 max-w-md text-sm leading-6 text-zinc-500">{description}</p>
    </div>
  )
}

export function MemoryModeBadge({ mode }) {
  const config = {
    live: { label: 'Hindsight live', className: 'border-emerald-500/30 bg-emerald-500/10 text-emerald-300', icon: CheckCircle2 },
    disabled: { label: 'Memory disabled', className: 'border-zinc-700 bg-zinc-800 text-zinc-400', icon: Database },
    unavailable: { label: 'Memory unavailable', className: 'border-orange-500/30 bg-orange-500/10 text-orange-300', icon: AlertTriangle },
    bypassed: { label: 'Memory bypassed', className: 'border-blue-500/30 bg-blue-500/10 text-blue-300', icon: Database },
  }
  const item = config[mode] || config.disabled
  const Icon = item.icon
  return (
    <span className={`inline-flex items-center gap-1.5 rounded border px-2 py-1 text-[11px] font-medium ${item.className}`}>
      <Icon size={12} />
      {item.label}
    </span>
  )
}

export function MetricCard({ label, value, detail, icon: Icon, accent = 'text-zinc-400' }) {
  return (
    <div className="panel p-4">
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="eyebrow">{label}</p>
          <p className="mt-3 text-2xl font-semibold tracking-tight text-zinc-100">{value}</p>
          <p className="mt-1 text-xs text-zinc-600">{detail}</p>
        </div>
        {Icon && <Icon size={19} className={accent} />}
      </div>
    </div>
  )
}
