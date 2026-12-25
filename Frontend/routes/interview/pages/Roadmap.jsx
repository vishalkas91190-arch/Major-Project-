import React, { useContext } from 'react'
import { InterviewContext } from './Interviewcontext'
import LoadingSpinner from '../../../src/components/LoadingSpinner'
import EmptyState from '../../../src/components/EmptyState'

const Roadmap = () => {
  const { report, loading } = useContext(InterviewContext)
  if (loading) return <LoadingSpinner label="Loading roadmap..." />
  if (!report) return <EmptyState title="Report not found" actionLabel="Back to Dashboard" actionTo="/dashboard" />
  if (!report.preparationplan || report.preparationplan.length === 0) {
    return <EmptyState title="No roadmap available" />
  }

  return (
    <div className="space-y-5">
      <h1 className="text-2xl font-bold border-b border-white/10 pb-3 text-zinc-100">
        Preparation Roadmap
      </h1>

      {report.preparationplan.map((q, index) => (
        <div key={index} className="glass p-5 rounded-2xl space-y-3">
          <p className="font-semibold text-orange-400">
            Day {q.day}: <span className="text-zinc-100">{q.focus}</span>
          </p>

          <ul className="list-disc pl-5 space-y-1 text-sm text-zinc-300">
            {(q.tasks || []).map((task, tindex) => (
              <li key={tindex}>{task.task}</li>
            ))}
          </ul>

          {Array.isArray(q.resources) && q.resources.length > 0 && (
            <div className="pt-2 border-t border-white/10">
              <p className="text-xs uppercase tracking-wider text-zinc-400 mb-1">Resources</p>
              <ul className="list-disc pl-5 space-y-1 text-xs text-zinc-400">
                {q.resources.map((res, rIdx) => (
                  <li key={rIdx}>{res}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      ))}
    </div>
  )
}

export default Roadmap
