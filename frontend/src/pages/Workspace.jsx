import { useState } from 'react'
import Editor from '@monaco-editor/react'
import { Braces, Code2, Play, RotateCcw, Sparkles } from 'lucide-react'
import '../monaco'
import { api } from '../services/api'
import ReviewResults from '../components/ReviewResults'
import { ErrorBanner } from '../components/UI'

const samples = {
  python: `def get_user_score(user_id, db):
    user = db.query("SELECT score FROM users WHERE id = " + user_id).fetchone()
    return user["score"] * 1.2

def process_items(items):
    result = []
    for item in items:
        if item["value"] > 0:
            result.append(item["value"] * 2)
    return result`,
  javascript: `async function getUserScore(userId, db) {
  const user = await db.query("SELECT score FROM users WHERE id = " + userId);
  return user.score * 1.2;
}

function processItems(items) {
  return items.filter(item => item.value > 0).map(item => item.value * 2);
}`,
}

export default function Workspace() {
  const [language, setLanguage] = useState('python')
  const [code, setCode] = useState(samples.python)
  const [projectName, setProjectName] = useState('MemoryCode Workspace')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  function selectLanguage(nextLanguage) {
    setLanguage(nextLanguage)
    setCode(samples[nextLanguage])
    setResult(null)
    setError(null)
  }

  async function submitReview(event) {
    event.preventDefault()
    if (!code.trim()) {
      setError(new Error('Paste or write some code before starting a review.'))
      return
    }
    setLoading(true)
    setError(null)
    try {
      const payload = await api.review({
        language,
        code,
        project_name: projectName.trim() || 'MemoryCode Workspace',
      })
      setResult(payload)
    } catch (requestError) {
      setError(requestError)
      setResult(null)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="mx-auto max-w-[1700px] px-4 py-6 sm:px-6 lg:px-8 lg:py-8">
      <div className="flex flex-col justify-between gap-4 lg:flex-row lg:items-end">
        <div>
          <p className="eyebrow">Review workspace</p>
          <h1 className="mt-2 text-2xl font-semibold tracking-tight text-white">Review code in context</h1>
          <p className="mt-2 text-sm text-zinc-500">Hindsight recalls your standards before Groq analyzes the submission.</p>
        </div>
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => setCode(samples[language])}
            className="btn-secondary !px-3 !py-2 text-xs"
          >
            <RotateCcw size={14} /> Reset sample
          </button>
          <button
            type="button"
            onClick={submitReview}
            disabled={loading}
            className="btn-primary !px-4 !py-2 text-xs"
          >
            {loading ? <Sparkles size={14} className="animate-pulse" /> : <Play size={14} />}
            {loading ? 'Reviewing…' : 'Run review'}
          </button>
        </div>
      </div>

      {error && <div className="mt-5"><ErrorBanner error={error} onDismiss={() => setError(null)} /></div>}

      <form onSubmit={submitReview} className="mt-6 grid gap-5 xl:grid-cols-[minmax(480px,1.05fr)_minmax(420px,0.95fr)]">
        <section className="panel min-w-0 overflow-hidden">
          <div className="panel-header flex-wrap gap-3">
            <div className="flex items-center gap-2">
              <Braces size={17} className="text-blue-400" />
              <h2 className="text-sm font-semibold text-zinc-100">Source code</h2>
            </div>
            <div className="flex rounded-md border border-ink-700 bg-ink-900 p-0.5">
              {['python', 'javascript'].map((item) => (
                <button
                  key={item}
                  type="button"
                  onClick={() => selectLanguage(item)}
                  className={`rounded px-3 py-1.5 text-xs font-medium transition ${language === item ? 'bg-ink-700 text-white' : 'text-zinc-500 hover:text-zinc-300'}`}
                >
                  {item === 'python' ? 'Python' : 'JavaScript'}
                </button>
              ))}
            </div>
          </div>
          <div className="border-b border-ink-700 bg-ink-900 p-3">
            <label className="eyebrow" htmlFor="project-name">Project</label>
            <input
              id="project-name"
              value={projectName}
              onChange={(event) => setProjectName(event.target.value)}
              className="field mt-1.5 !py-2"
              maxLength={120}
            />
          </div>
          <div className="overflow-hidden bg-ink-950">
            <Editor
              height="520px"
              language={language}
              value={code}
              onChange={(value) => setCode(value || '')}
              beforeMount={defineMonacoTheme}
              loading={<div className="flex h-full items-center justify-center text-sm text-zinc-600">Loading editor…</div>}
              options={{
                minimap: { enabled: false },
                fontSize: 13,
                lineHeight: 21,
                fontFamily: 'Consolas, SFMono-Regular, monospace',
                scrollBeyondLastLine: false,
                padding: { top: 16, bottom: 16 },
                automaticLayout: true,
                renderLineHighlight: 'line',
                overviewRulerBorder: false,
                hideCursorInOverviewRuler: true,
                wordWrap: 'on',
              }}
            />
          </div>
          <div className="flex items-center justify-between border-t border-ink-700 px-4 py-3 text-[11px] text-zinc-600">
            <span>{code.length.toLocaleString()} characters</span>
            <span>Code is never executed by the server</span>
          </div>
        </section>

        <section className="min-w-0">
          {loading ? (
            <div className="panel flex min-h-[500px] items-center justify-center">
              <div className="text-center">
                <Sparkles size={22} className="mx-auto animate-pulse text-emerald-400" />
                <p className="mt-3 text-sm text-zinc-400">Recalling context and reviewing…</p>
                <p className="mt-1 text-xs text-zinc-600">This may take a few seconds</p>
              </div>
            </div>
          ) : result ? (
            <ReviewResults result={result} />
          ) : (
            <div className="panel subtle-grid flex min-h-[500px] items-center justify-center p-8 text-center">
              <div>
                <Code2 size={28} className="mx-auto text-zinc-700" />
                <h2 className="mt-4 text-sm font-semibold text-zinc-300">Review results appear here</h2>
                <p className="mx-auto mt-2 max-w-sm text-xs leading-5 text-zinc-600">
                  Submit code to receive confirmed bugs, potential security risks, improvements, and personalized guidance.
                </p>
              </div>
            </div>
          )}
        </section>
      </form>
    </div>
  )
}

function defineMonacoTheme(monaco) {
  monaco.editor.defineTheme('memorycode-dark', {
    base: 'vs-dark',
    inherit: true,
    rules: [
      { token: 'comment', foreground: '766B8A', fontStyle: 'italic' },
      { token: 'keyword', foreground: 'C084FC' },
      { token: 'string', foreground: 'D8B4FE' },
      { token: 'number', foreground: 'F0ABFC' },
      { token: 'type', foreground: 'A78BFA' },
    ],
    colors: {
      'editor.background': '#08060F',
      'editor.foreground': '#E8E3F2',
      'editorLineNumber.foreground': '#4B405F',
      'editorLineNumber.activeForeground': '#A78BFA',
      'editor.selectionBackground': '#4C1D95',
      'editor.lineHighlightBackground': '#140D24',
      'editorCursor.foreground': '#C084FC',
      'editorIndentGuide.background1': '#2A1B42',
    },
  })
}
