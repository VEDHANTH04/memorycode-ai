import { useState } from 'react'
import { ArrowRight, BrainCircuit, FlaskConical, Play, Sparkles } from 'lucide-react'
import { api } from '../services/api'
import ReviewResults from '../components/ReviewResults'
import { ErrorBanner } from '../components/UI'

const genericCode = `def calculate_total(items):
    total = 0
    for item in items:
        total = total + item["price"]
    return total

def save_result(path, data):
    f = open(path, "w")
    f.write(str(data))`

const personalizedCode = `def calculate_total(items):
    total = 0
    for item in items:
        try:
            price = item["price"]
            total = total + price
        except (KeyError, TypeError):
            handle_invalid_item(item)
    return total

def save_result(path, data):
    try:
        with open(path, "w") as output_file:
            output_file.write(str(data))
    except OSError:
        log_save_failure(path)`

export default function Demo() {
  const [genericCodeValue, setGenericCodeValue] = useState(genericCode)
  const [personalizedCodeValue, setPersonalizedCodeValue] = useState(personalizedCode)
  const [preferences, setPreferences] = useState(
    'Our team prefers simple Python functions, meaningful variable names, minimal dependencies and clear error handling.',
  )
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  async function runDemo(event) {
    event.preventDefault()
    setLoading(true)
    setError(null)
    setResult(null)
    try {
      const comparison = await api.demoCompare({
        language: 'python',
        generic_code: genericCodeValue,
        personalized_code: personalizedCodeValue,
        preferences,
      })
      setResult(comparison)
    } catch (requestError) {
      setError(requestError)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="mx-auto max-w-[1500px] px-4 py-6 sm:px-6 lg:px-8 lg:py-8">
      <div>
        <p className="eyebrow">Before and after</p>
        <h1 className="mt-2 text-2xl font-semibold tracking-tight text-white">See persistent memory change the review</h1>
        <p className="mt-2 max-w-3xl text-sm leading-6 text-zinc-500">
          This runs a generic review, retains your explicit preference in Hindsight, then recalls it during a second review.
        </p>
      </div>

      {error && <div className="mt-5"><ErrorBanner error={error} onDismiss={() => setError(null)} /></div>}

      <form onSubmit={runDemo} className="mt-6 panel p-5">
        <div className="grid gap-5 lg:grid-cols-[1fr_1fr_0.8fr]">
          <label>
            <span className="eyebrow">1 · Generic code</span>
            <textarea value={genericCodeValue} onChange={(event) => setGenericCodeValue(event.target.value)} className="field mt-2 min-h-52 resize-y font-mono text-xs leading-5" />
          </label>
          <label>
            <span className="eyebrow">3 · Different code</span>
            <textarea value={personalizedCodeValue} onChange={(event) => setPersonalizedCodeValue(event.target.value)} className="field mt-2 min-h-52 resize-y font-mono text-xs leading-5" />
          </label>
          <label>
            <span className="eyebrow">2 · Team preferences</span>
            <textarea value={preferences} onChange={(event) => setPreferences(event.target.value)} className="field mt-2 min-h-52 resize-y text-sm leading-6" />
          </label>
        </div>
        <div className="mt-5 flex flex-col items-start justify-between gap-4 border-t border-ink-700 pt-4 sm:flex-row sm:items-center">
          <p className="text-xs leading-5 text-zinc-600">Uses live Groq and Hindsight Cloud calls. No simulated memory is shown.</p>
          <button type="submit" disabled={loading} className="btn-primary">
            {loading ? <Sparkles size={15} className="animate-pulse" /> : <Play size={15} />}
            {loading ? 'Running comparison…' : 'Run memory comparison'}
          </button>
        </div>
      </form>

      {loading && (
        <div className="panel mt-6 flex items-center justify-center py-20">
          <div className="text-center">
            <FlaskConical size={24} className="mx-auto animate-pulse text-emerald-400" />
            <p className="mt-3 text-sm text-zinc-400">Reviewing, retaining, and recalling live context…</p>
          </div>
        </div>
      )}

      {result && (
        <div className="mt-8">
          <div className="panel p-5">
            <div className="flex items-start gap-3">
              <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-md border border-emerald-500/20 bg-emerald-500/10 text-emerald-400">
                <BrainCircuit size={18} />
              </div>
              <div>
                <h2 className="text-sm font-semibold text-zinc-100">What changed</h2>
                <p className="mt-2 text-sm leading-6 text-zinc-400">{result.explanation}</p>
              </div>
            </div>
            <div className="mt-5 border-t border-ink-700 pt-4">
              <p className="eyebrow">Memories retrieved for the personalized review</p>
              {result.memories_retrieved?.length ? (
                <div className="mt-3 grid gap-2 lg:grid-cols-2">
                  {result.memories_retrieved.map((memory, index) => (
                    <div key={memory.id || index} className="rounded border border-ink-700 bg-ink-900 p-3">
                      <p className="text-[10px] uppercase tracking-wide text-emerald-400">{memory.type}</p>
                      <p className="mt-1 text-xs leading-5 text-zinc-400">{memory.text}</p>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="mt-2 text-xs text-zinc-500">Hindsight returned no matching memories.</p>
              )}
            </div>
          </div>

          <div className="mt-6 grid gap-6 xl:grid-cols-2">
            <div>
              <div className="mb-3 flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.14em] text-zinc-500">
                <span className="flex h-6 w-6 items-center justify-center rounded bg-ink-800">A</span> Generic review
              </div>
              <ReviewResults result={result.generic_review} compact />
            </div>
            <div>
              <div className="mb-3 flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.14em] text-emerald-400">
                <span className="flex h-6 w-6 items-center justify-center rounded bg-emerald-500/10"><ArrowRight size={13} /></span> Personalized review
              </div>
              <ReviewResults result={result.personalized_review} compact />
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
