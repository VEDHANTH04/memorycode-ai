import { BrainCircuit, Code2 } from 'lucide-react'

export default function MemoryCard({ memory }) {
  const language = memory.language || memory.metadata?.language || 'General'
  const memoryType = memory.type || memory.metadata?.memory_type || 'memory'
  return (
    <article className="rounded-md border border-ink-700 bg-ink-900 p-4 transition hover:border-ink-600">
      <div className="flex items-start justify-between gap-3">
        <div className="flex items-center gap-2 text-xs text-zinc-500">
          <BrainCircuit size={15} className="text-emerald-400" />
          <span className="capitalize">{String(memoryType).replace(/_/g, ' ')}</span>
        </div>
        <span className="inline-flex items-center gap-1 rounded border border-ink-700 bg-ink-800 px-2 py-1 text-[10px] uppercase tracking-wide text-zinc-500">
          <Code2 size={11} /> {language}
        </span>
      </div>
      <p className="mt-3 text-sm leading-6 text-zinc-300">{memory.text}</p>
      {memory.id && (
        <p className="mt-3 truncate font-mono text-[10px] text-zinc-700">ID {memory.id}</p>
      )}
    </article>
  )
}
