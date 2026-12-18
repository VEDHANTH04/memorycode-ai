import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { ArrowRight, BrainCircuit, CheckCircle2, Code2, Database, History, ThumbsDown, ThumbsUp } from 'lucide-react'
import { api } from '../services/api'
import { EmptyState, ErrorBanner, LoadingPanel, MemoryModeBadge, MetricCard } from '../components/UI'

export default function Dashboard() {
  const [stats, setStats] = useState(null)
  const [reviews, setReviews] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  async function load() {
    setLoading(true)
    setError(null)
    try {
      const [statsPayload, reviewsPayload] = await Promise.all([api.stats(), api.reviews({ limit: 8 })])
      setStats(statsPayload)
      setReviews(reviewsPayload.reviews || [])
    } catch (requestError) {
      setError(requestError)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  if (loading && !stats) return <LoadingPanel label="Loading workspace metrics" />

  return (
    <div className="mx-auto max-w-[1500px] px-4 py-6 sm:px-6 lg:px-8 lg:py-8">
      <div className="flex flex-col justify-between gap-5 sm:flex-row sm:items-end">
        <div>
          <p className="eyebrow">MemoryCode AI / Overview</p>
          <h1 className="mt-2 text-2xl font-semibold tracking-tight text-white">Team review intelligence</h1>
          <p className="mt-2 max-w-2xl text-sm leading-6 text-zinc-500">
            Live review activity and persistent Hindsight memory for your engineering standards.
          </p>
        </div>
        <Link to="/review" className="btn-primary">
          <Code2 size={16} /> Start a review
        </Link>
      </div>

      {error && <div className="mt-6"><ErrorBanner error={error} onDismiss={() => setError(null)} /></div>}

      {stats && (
        <div className="mt-7 grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
          <MetricCard label="Total reviews" value={stats.total_reviews} detail="Stored in this workspace" icon={History} accent="text-blue-400" />
          <MetricCard
            label="Stored memories"
            value={stats.stored_memories ?? '—'}
            detail={stats.stored_memories == null ? 'Live count unavailable' : 'In the shared Hindsight bank'}
            icon={BrainCircuit}
            accent="text-emerald-400"
          />
          <MetricCard label="Accepted" value={stats.accepted_suggestions} detail="Feedback decisions" icon={ThumbsUp} accent="text-emerald-400" />
          <MetricCard label="Rejected" value={stats.rejected_suggestions} detail="Feedback decisions" icon={ThumbsDown} accent="text-orange-400" />
        </div>
      )}

      <div className="mt-6 grid gap-6 xl:grid-cols-[minmax(0,1fr)_340px]">
        <section className="panel overflow-hidden">
          <div className="panel-header">
            <div>
              <h2 className="text-sm font-semibold text-zinc-100">Recent review history</h2>
              <p className="mt-1 text-xs text-zinc-600">Actual reviews completed by this workspace</p>
            </div>
            <button type="button" onClick={load} className="text-xs text-zinc-500 transition hover:text-zinc-200">Refresh</button>
          </div>
          {reviews.length ? (
            <div className="divide-y divide-ink-700">
              {reviews.map((review) => (
                <div key={review.review_id} className="flex flex-col gap-3 px-5 py-4 sm:flex-row sm:items-center sm:justify-between">
                  <div className="min-w-0">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="rounded bg-ink-800 px-2 py-0.5 font-mono text-[10px] uppercase text-zinc-400">{review.language}</span>
                      <p className="truncate text-sm font-medium text-zinc-200">{review.project_name}</p>
                    </div>
                    <p className="mt-2 line-clamp-2 max-w-2xl text-xs leading-5 text-zinc-600">{review.overall_assessment}</p>
                  </div>
                  <div className="flex shrink-0 items-center gap-4 text-xs text-zinc-600">
                    <span>{review.finding_count} findings</span>
                    <span>{review.memories_used_count} memories</span>
                    <span>{formatDate(review.created_at)}</span>
                    <MemoryModeBadge mode={review.memory_mode} />
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <EmptyState
              icon={History}
              title="No reviews yet"
              description="Complete the first code review to populate this history with real application data."
            />
          )}
        </section>

        <aside className="space-y-4">
          <section className="panel p-5">
            <div className="flex h-9 w-9 items-center justify-center rounded-md border border-emerald-500/20 bg-emerald-500/10 text-emerald-400">
              <Database size={18} />
            </div>
            <h2 className="mt-4 text-sm font-semibold text-zinc-100">Persistent memory status</h2>
            <div className="mt-4 flex items-center justify-between">
              <span className="text-xs text-zinc-500">Hindsight mode</span>
              <MemoryModeBadge mode={stats?.memory_mode || 'disabled'} />
            </div>
            {stats?.memory_error && (
              <p className="mt-3 text-xs leading-5 text-orange-200/70">{stats.memory_error}</p>
            )}
            <Link to="/memories" className="mt-5 inline-flex items-center gap-1.5 text-xs font-medium text-emerald-400 hover:text-emerald-300">
              Explore what the AI remembers <ArrowRight size={13} />
            </Link>
          </section>
          <section className="panel p-5">
            <div className="flex items-center gap-2 text-sm font-semibold text-zinc-100">
              <CheckCircle2 size={16} className="text-blue-400" />
              Learning loop
            </div>
            <ol className="mt-4 space-y-3 text-xs leading-5 text-zinc-500">
              <li><span className="mr-2 font-mono text-zinc-700">01</span>Recall standards before every review</li>
              <li><span className="mr-2 font-mono text-zinc-700">02</span>Capture accepted and rejected feedback</li>
              <li><span className="mr-2 font-mono text-zinc-700">03</span>Reflect on accumulated team context</li>
            </ol>
          </section>
        </aside>
      </div>
    </div>
  )
}

function formatDate(value) {
  if (!value) return '—'
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? '—' : date.toLocaleDateString(undefined, { month: 'short', day: 'numeric' })
}
