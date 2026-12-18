import { Brain, CheckCircle2, ShieldAlert } from 'lucide-react'
import FindingCard from './FindingCard'
import { EmptyState, MemoryModeBadge } from './UI'

const sections = [
  { key: 'bugs', title: 'Confirmed bugs', description: 'Defects directly established by the supplied code.' },
  { key: 'security_issues', title: 'Potential security issues', description: 'Risk signals that require validation; not claims of exploitability.' },
  { key: 'readability_improvements', title: 'Readability', description: 'Changes that improve clarity and maintainability.' },
  { key: 'performance_improvements', title: 'Performance', description: 'Measured or plausible optimization opportunities.' },
  { key: 'personalized_recommendations', title: 'Personalized recommendations', description: 'Recommendations grounded in remembered team preferences.' },
]

export default function ReviewResults({ result, compact = false }) {
  if (!result) return null
  const total = sections.reduce((count, section) => count + (result[section.key]?.length || 0), 0)

  return (
    <div className="space-y-5">
      <div className="panel p-5">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <CheckCircle2 size={18} className="text-emerald-400" />
            <h3 className="text-sm font-semibold text-zinc-100">Review complete</h3>
          </div>
          <MemoryModeBadge mode={result.memory_mode} />
        </div>
        <p className="mt-4 text-sm leading-7 text-zinc-300">{result.overall_assessment}</p>
        {result.memory_error && (
          <div className="mt-4 rounded border border-orange-500/20 bg-orange-500/5 px-3 py-2 text-xs leading-5 text-orange-200/80">
            {result.memory_error}
          </div>
        )}
        <div className="mt-4 flex flex-wrap gap-x-5 gap-y-1 text-[11px] text-zinc-600">
          <span>{total} findings</span>
          <span>{result.memories_used?.length || 0} memories used</span>
          <span>{result.model}</span>
          <span>{result.review_duration_ms} ms</span>
        </div>
      </div>

      {!compact && (
        <div className="panel overflow-hidden">
          <div className="panel-header">
            <div className="flex items-center gap-2">
              <Brain size={17} className="text-emerald-400" />
              <h3 className="text-sm font-semibold text-zinc-100">Memories used</h3>
            </div>
            <span className="text-xs text-zinc-600">Live Hindsight recall</span>
          </div>
          <div className="p-4">
            {result.memories_used?.length ? (
              <div className="space-y-2">
                {result.memories_used.map((memory, index) => (
                  <div key={memory.id || index} className="rounded border border-ink-700 bg-ink-900 p-3">
                    <div className="mb-1.5 flex flex-wrap items-center gap-2 text-[10px] uppercase tracking-wide text-zinc-600">
                      <span>{memory.type}</span>
                      {memory.language && <span>· {memory.language}</span>}
                    </div>
                    <p className="text-xs leading-5 text-zinc-400">{memory.text}</p>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-sm text-zinc-500">No relevant team memories were recalled for this review.</p>
            )}
          </div>
        </div>
      )}

      {sections.map((section) => {
        const findings = result[section.key] || []
        if (!findings.length) return null
        return (
          <section key={section.key} className="panel overflow-hidden">
            <div className="panel-header">
              <div>
                <h3 className="text-sm font-semibold text-zinc-100">{section.title}</h3>
                <p className="mt-1 text-xs text-zinc-600">{section.description}</p>
              </div>
              <span className="rounded bg-ink-800 px-2 py-1 text-xs text-zinc-500">{findings.length}</span>
            </div>
            <div className="space-y-3 p-4">
              {findings.map((finding) => (
                <FindingCard key={finding.id} finding={finding} reviewId={result.review_id} compact={compact} />
              ))}
            </div>
          </section>
        )
      })}

      {total === 0 && (
        <div className="panel">
          <EmptyState
            icon={ShieldAlert}
            title="No actionable findings"
            description="The reviewer did not identify a meaningful issue. This is not a guarantee that the code is correct or secure."
          />
        </div>
      )}
    </div>
  )
}
