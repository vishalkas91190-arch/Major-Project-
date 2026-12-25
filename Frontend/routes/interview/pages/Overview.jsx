import React, { useContext } from 'react'
import { CheckCircle2, AlertCircle, ShieldCheck, ThumbsUp, AlertTriangle } from 'lucide-react'
import { InterviewContext } from './Interviewcontext'
import LoadingSpinner from '../../../src/components/LoadingSpinner'
import EmptyState from '../../../src/components/EmptyState'

const Overview = () => {
  const { report, loading } = useContext(InterviewContext)

  if (loading) return <LoadingSpinner label="Loading overview..." />
  if (!report) return <EmptyState title="Report not found" actionLabel="Back to Dashboard" actionTo="/dashboard" />

  const matchScore = report.report?.matchScore ?? 0
  const atsScore = report.atsScore ?? report.report?.atsScore ?? 0
  const matched = report.keywordMatch?.matched || []
  const missing = report.keywordMatch?.missing || []
  const sections = report.sectionBreakdown || []

  return (
    <div className="flex flex-col gap-6">
      <h1 className="text-2xl font-bold border-b border-white/10 pb-3 text-zinc-100">
        Analysis Overview
      </h1>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div className="glass rounded-2xl p-5 flex items-center justify-between">
          <div>
            <p className="text-xs uppercase tracking-wider text-zinc-400">Job Match Score</p>
            <p className="text-3xl font-bold text-white mt-1">{matchScore}%</p>
          </div>
          <div className="w-11 h-11 rounded-xl bg-orange-500/15 border border-orange-500/30 flex items-center justify-center text-orange-400">
            <CheckCircle2 size={22} />
          </div>
        </div>

        <div className="glass rounded-2xl p-5 flex items-center justify-between">
          <div>
            <p className="text-xs uppercase tracking-wider text-zinc-400">ATS Friendliness</p>
            <p className="text-3xl font-bold text-white mt-1">{atsScore}%</p>
          </div>
          <div className="w-11 h-11 rounded-xl bg-emerald-500/15 border border-emerald-500/30 flex items-center justify-center text-emerald-400">
            <ShieldCheck size={22} />
          </div>
        </div>
      </div>

      <div className="glass rounded-2xl p-5 space-y-4">
        <h2 className="text-lg font-semibold text-zinc-100">Keyword Match</h2>
        {matched.length === 0 && missing.length === 0 ? (
          <p className="text-sm text-zinc-400">No keyword breakdown available for this report.</p>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <p className="text-xs uppercase tracking-wider text-emerald-400 font-semibold mb-2 flex items-center gap-1.5">
                <CheckCircle2 size={14} /> Matched Keywords ({matched.length})
              </p>
              <div className="flex flex-wrap gap-2">
                {matched.length > 0 ? (
                  matched.map((kw, i) => (
                    <span
                      key={i}
                      className="px-2.5 py-1 rounded-lg text-xs bg-emerald-500/15 border border-emerald-500/30 text-emerald-200"
                    >
                      {kw}
                    </span>
                  ))
                ) : (
                  <span className="text-xs text-zinc-500">None detected</span>
                )}
              </div>
            </div>

            <div>
              <p className="text-xs uppercase tracking-wider text-red-400 font-semibold mb-2 flex items-center gap-1.5">
                <AlertCircle size={14} /> Missing Keywords ({missing.length})
              </p>
              <div className="flex flex-wrap gap-2">
                {missing.length > 0 ? (
                  missing.map((kw, i) => (
                    <span
                      key={i}
                      className="px-2.5 py-1 rounded-lg text-xs bg-red-500/15 border border-red-500/30 text-red-200"
                    >
                      {kw}
                    </span>
                  ))
                ) : (
                  <span className="text-xs text-zinc-500">No missing keywords</span>
                )}
              </div>
            </div>
          </div>
        )}
      </div>

      <div className="space-y-3">
        <h2 className="text-lg font-semibold text-zinc-100">Section Breakdown</h2>
        {sections.length === 0 ? (
          <div className="glass rounded-2xl p-5 text-sm text-zinc-400">
            Section-by-section breakdown is not available for this report.
          </div>
        ) : (
          sections.map((sec, idx) => (
            <div key={idx} className="glass rounded-2xl p-5 space-y-3">
              <h3 className="font-semibold text-orange-400">{sec.section}</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                <div>
                  <p className="text-xs uppercase tracking-wider text-emerald-400 font-semibold mb-1.5 flex items-center gap-1">
                    <ThumbsUp size={13} /> Strengths
                  </p>
                  <ul className="list-disc pl-4 space-y-1 text-zinc-300">
                    {(sec.strengths || []).length > 0 ? (
                      sec.strengths.map((s, i) => <li key={i}>{s}</li>)
                    ) : (
                      <li className="text-zinc-500 list-none">None noted</li>
                    )}
                  </ul>
                </div>
                <div>
                  <p className="text-xs uppercase tracking-wider text-amber-400 font-semibold mb-1.5 flex items-center gap-1">
                    <AlertTriangle size={13} /> Weaknesses
                  </p>
                  <ul className="list-disc pl-4 space-y-1 text-zinc-300">
                    {(sec.weaknesses || []).length > 0 ? (
                      sec.weaknesses.map((w, i) => <li key={i}>{w}</li>)
                    ) : (
                      <li className="text-zinc-500 list-none">None noted</li>
                    )}
                  </ul>
                </div>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  )
}

export default Overview
