import React, { useContext, useState } from 'react'
import { Copy, Check, ArrowRight } from 'lucide-react'
import { InterviewContext } from './Interviewcontext'
import LoadingSpinner from '../../../src/components/LoadingSpinner'
import EmptyState from '../../../src/components/EmptyState'

const ResumeSuggestions = () => {
  const { report, loading } = useContext(InterviewContext)
  const [copiedIdx, setCopiedIdx] = useState(null)

  if (loading) return <LoadingSpinner label="Loading resume suggestions..." />
  if (!report) return <EmptyState title="Report not found" actionLabel="Back to Dashboard" actionTo="/dashboard" />

  const suggestions = report.resumeSuggestions || []

  const copyImproved = (text, idx) => {
    navigator.clipboard.writeText(text)
    setCopiedIdx(idx)
    setTimeout(() => setCopiedIdx(null), 1500)
  }

  return (
    <div className="flex flex-col gap-5">
      <h1 className="text-2xl font-bold border-b border-white/10 pb-3 text-zinc-100">
        Resume Improvement Suggestions
      </h1>

      {suggestions.length === 0 ? (
        <EmptyState
          title="No bullet rewrites available"
          description="Upload a new resume to generate bullet-level improvement suggestions."
        />
      ) : (
        suggestions.map((item, idx) => (
          <div key={idx} className="glass rounded-2xl p-5 space-y-3">
            {item.original && (
              <div>
                <p className="text-xs uppercase tracking-wider text-zinc-400 mb-1">Original</p>
                <p className="text-sm text-zinc-300 bg-white/5 rounded-lg p-3 border border-white/10">
                  {item.original}
                </p>
              </div>
            )}

            <div className="flex items-center gap-2 text-orange-400 text-xs font-semibold uppercase tracking-wider">
              <ArrowRight size={14} /> Suggested Rewrite
            </div>

            <div className="bg-emerald-500/10 border border-emerald-500/25 rounded-lg p-3 flex items-start justify-between gap-3">
              <p className="text-sm text-emerald-100">{item.improved}</p>
              <button
                type="button"
                onClick={() => copyImproved(item.improved, idx)}
                className="text-zinc-300 hover:text-white shrink-0 p-1 rounded"
                title="Copy suggestion"
              >
                {copiedIdx === idx ? <Check size={16} className="text-emerald-400" /> : <Copy size={16} />}
              </button>
            </div>

            {item.reason && (
              <p className="text-xs text-zinc-400">
                <span className="text-zinc-300 font-medium">Why: </span>
                {item.reason}
              </p>
            )}
          </div>
        ))
      )}
    </div>
  )
}

export default ResumeSuggestions
