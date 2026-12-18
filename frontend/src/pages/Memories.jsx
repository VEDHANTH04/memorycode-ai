import { useCallback, useEffect, useState } from 'react'
import { BrainCircuit, Plus, RefreshCw, Search, ServerCrash } from 'lucide-react'
import { api } from '../services/api'
import MemoryCard from '../components/MemoryCard'
import { EmptyState, ErrorBanner, LoadingPanel, MemoryModeBadge } from '../components/UI'

export default function Memories() {
  const [payload, setPayload] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [query, setQuery] = useState('')
  const [language, setLanguage] = useState('')
  const [preference, setPreference] = useState('')
  const [preferenceLanguage, setPreferenceLanguage] = useState('all')
  const [saving, setSaving] = useState(false)
  const [saveMessage, setSaveMessage] = useState(null)

  const loadMemory = useCallback(async (search = '', selectedLanguage = '') => {
    setLoading(true)
    setError(null)
    try {
      const response = await api.memories({ query: search, language: selectedLanguage, limit: 50 })
      setPayload(response)
    } catch (requestError) {
      setError(requestError)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { loadMemory() }, [loadMemory])

  async function retainPreference(event) {
    event.preventDefault()
    if (preference.trim().length < 3) return
    setSaving(true)
    setSaveMessage(null)
    try {
      const response = await api.retainPreference({
        content: preference.trim(),
        language: preferenceLanguage === 'all' ? null : preferenceLanguage,
        category: 'team_standard',
      })
      setSaveMessage({ type: response.retained ? 'success' : 'warning', text: response.message })
      if (response.retained) {
        setPreference('')
        loadMemory()
      }
    } catch (requestError) {
      setSaveMessage({ type: 'error', text: requestError.message })
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="mx-auto max-w-[1450px] px-4 py-6 sm:px-6 lg:px-8 lg:py-8">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
        <div>
          <p className="eyebrow">Persistent memory</p>
          <h1 className="mt-2 text-2xl font-semibold tracking-tight text-white">Memory explorer</h1>
          <p className="mt-2 max-w-2xl text-sm leading-6 text-zinc-500">
            Inspect the standards, preferences, and review feedback stored in the shared Hindsight bank.
          </p>
        </div>
        <div className="flex items-center gap-2">
          {payload && <MemoryModeBadge mode={payload.memory_mode} />}
          <button type="button" onClick={() => loadMemory()} className="btn-secondary !px-3 !py-2 text-xs">
            <RefreshCw size={14} /> Refresh
          </button>
        </div>
      </div>

      {error && <div className="mt-5"><ErrorBanner error={error} onDismiss={() => setError(null)} /></div>}
      {payload?.message && (
        <div className="mt-5 flex items-start gap-3 rounded-md border border-orange-500/25 bg-orange-500/5 p-4 text-sm text-orange-200/80">
          <ServerCrash size={17} className="mt-0.5 shrink-0 text-orange-400" />
          <p>{payload.message}</p>
        </div>
      )}

      <div className="mt-6 grid gap-6 xl:grid-cols-[minmax(0,1fr)_360px]">
        <section className="panel overflow-hidden">
          <div className="panel-header flex-wrap gap-3">
            <div>
              <h2 className="text-sm font-semibold text-zinc-100">Remembered context</h2>
              <p className="mt-1 text-xs text-zinc-600">{payload?.total == null ? 'Live count unavailable' : `${payload.total} stored memories`}</p>
            </div>
            <div className="flex w-full gap-2 sm:w-auto">
              <div className="relative min-w-0 flex-1 sm:w-64">
                <Search size={14} className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-zinc-600" />
                <input
                  value={query}
                  onChange={(event) => setQuery(event.target.value)}
                  onKeyDown={(event) => event.key === 'Enter' && loadMemory(query)}
                  className="field !py-2 pl-9"
                  placeholder="Recall relevant memories…"
                />
              </div>
              <select value={language} onChange={(event) => { setLanguage(event.target.value); loadMemory(query, event.target.value) }} className="field !w-auto !py-2">
                <option value="">All languages</option>
                <option value="python">Python</option>
                <option value="javascript">JavaScript</option>
              </select>
              <button type="button" onClick={() => loadMemory(query)} className="btn-secondary !px-3 !py-2 text-xs">Retrieve</button>
            </div>
          </div>
          {loading ? (
            <LoadingPanel label="Retrieving Hindsight memories" />
          ) : payload?.memories?.length ? (
            <div className="grid gap-3 p-4 lg:grid-cols-2">
              {payload.memories.map((memory, index) => <MemoryCard key={memory.id || index} memory={memory} />)}
            </div>
          ) : (
            <EmptyState
              icon={BrainCircuit}
              title="No memories retrieved"
              description="Retain an explicit team standard or complete a review with feedback to build the shared memory bank."
            />
          )}
        </section>

        <aside className="panel h-fit p-5">
          <div className="flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-md border border-emerald-500/20 bg-emerald-500/10 text-emerald-400">
              <Plus size={16} />
            </div>
            <div>
              <h2 className="text-sm font-semibold text-zinc-100">Teach the team memory</h2>
              <p className="text-xs text-zinc-600">Explicitly retained via Hindsight</p>
            </div>
          </div>
          <form onSubmit={retainPreference} className="mt-5">
            <label className="eyebrow" htmlFor="preference">Coding standard or preference</label>
            <textarea
              id="preference"
              value={preference}
              onChange={(event) => setPreference(event.target.value)}
              className="field mt-2 min-h-32 resize-y"
              placeholder="Our team prefers clear error handling and descriptive function names…"
              maxLength={2000}
            />
            <div className="mt-3">
              <label className="eyebrow" htmlFor="memory-language">Language</label>
              <select id="memory-language" value={preferenceLanguage} onChange={(event) => setPreferenceLanguage(event.target.value)} className="field mt-2 !py-2">
                <option value="all">All languages</option>
                <option value="python">Python</option>
                <option value="javascript">JavaScript</option>
              </select>
            </div>
            <button type="submit" disabled={saving || preference.trim().length < 3} className="btn-primary mt-4 w-full">
              <BrainCircuit size={15} /> {saving ? 'Retaining…' : 'Retain in Hindsight'}
            </button>
          </form>
          {saveMessage && (
            <p className={`mt-3 text-xs leading-5 ${saveMessage.type === 'success' ? 'text-emerald-300' : saveMessage.type === 'warning' ? 'text-orange-300' : 'text-red-300'}`}>
              {saveMessage.text}
            </p>
          )}
          <div className="mt-5 border-t border-ink-700 pt-4 text-[11px] leading-5 text-zinc-600">
            Accepted feedback becomes positive evidence. Rejected suggestions are stored as contextual episodes, not permanent rules.
          </div>
        </aside>
      </div>
    </div>
  )
}
