import { useState } from 'react'
import { Check, ThumbsDown, ThumbsUp } from 'lucide-react'
import { api } from '../services/api'

const severityStyles = {
  critical: 'border-red-500/30 bg-red-500/10 text-red-300',
  high: 'border-orange-500/30 bg-orange-500/10 text-orange-300',
  medium: 'border-blue-500/30 bg-blue-500/10 text-blue-300',
  low: 'border-zinc-700 bg-zinc-800 text-zinc-400',
}

export default function FindingCard({ finding, reviewId, compact = false }) {
  const [decision, setDecision] = useState(null)
  const [feedback, setFeedback] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [message, setMessage] = useState(null)
  const [completed, setCompleted] = useState(false)

  async function submitFeedback() {
    if (!decision || feedback.trim().length < 3) return
    setSubmitting(true)
    setMessage(null)
    try {
      const result = await api.feedback({
        review_id: reviewId,
        suggestion_id: finding.id,
        decision,
        feedback: feedback.trim(),
      })
      setCompleted(true)
      setMessage({ type: result.retained ? 'success' : 'warning', text: result.message })
    } catch (error) {
      setMessage({ type: 'error', text: error.message })
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <article className="rounded-md border border-ink-700 bg-ink-900 p-4">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <span className={`rounded border px-1.5 py-0.5 text-[10px] font-semibold uppercase ${severityStyles[finding.severity] || severityStyles.low}`}>
              {finding.severity}
            </span>
            <span className="text-[11px] text-zinc-600">
              {finding.confirmed ? 'Confirmed bug' : 'Potential issue'}
            </span>
            {finding.line && <span className="font-mono text-[11px] text-zinc-600">Line {finding.line}</span>}
          </div>
          <h4 className="mt-2 text-sm font-semibold text-zinc-100">{finding.title}</h4>
        </div>
        {!compact && !completed && (
          <div className="flex gap-1.5">
            <button
              type="button"
              onClick={() => setDecision('accepted')}
              className={`inline-flex items-center gap-1 rounded border px-2 py-1 text-[11px] transition ${decision === 'accepted' ? 'border-emerald-500/40 bg-emerald-500/10 text-emerald-300' : 'border-ink-600 text-zinc-500 hover:text-zinc-200'}`}
            >
              <ThumbsUp size={12} /> Accept
            </button>
            <button
              type="button"
              onClick={() => setDecision('rejected')}
              className={`inline-flex items-center gap-1 rounded border px-2 py-1 text-[11px] transition ${decision === 'rejected' ? 'border-orange-500/40 bg-orange-500/10 text-orange-300' : 'border-ink-600 text-zinc-500 hover:text-zinc-200'}`}
            >
              <ThumbsDown size={12} /> Reject
            </button>
          </div>
        )}
      </div>
      <p className="mt-2 text-sm leading-6 text-zinc-400">{finding.description}</p>
      {finding.suggestion && (
        <div className="mt-3 border-l-2 border-emerald-500/50 bg-emerald-500/5 px-3 py-2.5 text-sm leading-6 text-zinc-300">
          <span className="mr-1 text-[10px] font-semibold uppercase tracking-wide text-emerald-400">Suggestion</span>
          {finding.suggestion}
        </div>
      )}
      {!compact && decision && !completed && (
        <div className="mt-4 border-t border-ink-700 pt-4">
          <label className="eyebrow" htmlFor={`feedback-${finding.id}`}>
            Why is this {decision === 'accepted' ? 'useful' : 'not useful'}?
          </label>
          <textarea
            id={`feedback-${finding.id}`}
            value={feedback}
            onChange={(event) => setFeedback(event.target.value)}
            className="field mt-2 min-h-20 resize-y"
            placeholder={decision === 'accepted' ? 'Explain the preference this confirms…' : 'Explain the context so it is not treated as a universal rule…'}
          />
          <div className="mt-2 flex items-center justify-between gap-3">
            <p className="text-[11px] text-zinc-600">Rejected suggestions are retained as context, not automatic rules.</p>
            <button
              type="button"
              onClick={submitFeedback}
              disabled={submitting || feedback.trim().length < 3}
              className="btn-primary !px-3 !py-2 text-xs"
            >
              {submitting ? 'Saving…' : 'Save feedback'}
            </button>
          </div>
        </div>
      )}
      {completed && (
        <div className="mt-3 inline-flex items-center gap-1.5 text-xs text-emerald-400">
          <Check size={13} /> Feedback recorded
        </div>
      )}
      {message && (
        <p className={`mt-3 text-xs ${message.type === 'error' ? 'text-red-300' : message.type === 'warning' ? 'text-orange-300' : 'text-emerald-300'}`}>
          {message.text}
        </p>
      )}
    </article>
  )
}
