import React, { useContext } from 'react'
import { NavLink, Outlet } from 'react-router-dom'
import { InterviewContext } from './Interviewcontext'
import LoadingSpinner from '../../../src/components/LoadingSpinner'
import EmptyState from '../../../src/components/EmptyState'

const Interview = () => {
  const { report, loading } = useContext(InterviewContext)

  if (loading) {
    return <LoadingSpinner fullPage label="Loading report..." />
  }

  if (!report) {
    return (
      <EmptyState
        title="Report not found"
        description="This interview report could not be loaded or may have been deleted."
        actionLabel="Back to Dashboard"
        actionTo="/dashboard"
      />
    )
  }

  const ScoreCircle = ({ percentage }) => {
    let borderColor = 'border-red-500 text-red-400'
    if (percentage >= 40 && percentage < 75) {
      borderColor = 'border-yellow-400 text-yellow-300'
    } else if (percentage >= 75) {
      borderColor = 'border-green-500 text-green-400'
    }

    return (
      <div
        className={`w-32 h-32 rounded-full border-8 mt-2 ${borderColor} flex items-center justify-center text-3xl font-bold`}
      >
        {percentage}%
      </div>
    )
  }

  const Levelofskill = ({ skilllevel, data }) => {
    const level = (skilllevel || '').trim().toLowerCase()
    let badgeClass = 'bg-green-500/15 border-green-400/30 text-green-200'
    if (level === 'low') {
      badgeClass = 'bg-red-500/15 border-red-400/30 text-red-200'
    } else if (level === 'medium') {
      badgeClass = 'bg-yellow-500/15 border-yellow-400/30 text-yellow-200'
    }

    return (
      <div className={`${badgeClass} border px-3 py-1.5 rounded-lg text-sm w-fit`}>
        {data}
      </div>
    )
  }

  const sideLinkClass = ({ isActive }) =>
    `px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
      isActive
        ? 'bg-orange-500/15 text-orange-400 border border-orange-500/30'
        : 'text-zinc-300 hover:text-white hover:bg-white/5'
    }`

  return (
    <div className="max-w-7xl mx-auto w-full px-4 sm:px-6 lg:px-8 py-6">
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        <aside className="lg:col-span-3 glass rounded-2xl p-4 flex flex-row lg:flex-col flex-wrap gap-2">
          <p className="w-full text-xs uppercase tracking-wider text-zinc-400 px-3 py-1">
            Sections
          </p>
          <NavLink to="overview" className={sideLinkClass}>
            Overview
          </NavLink>
          <NavLink to="technicalQuestions" className={sideLinkClass}>
            Technical Questions
          </NavLink>
          <NavLink to="behavioralQuestions" className={sideLinkClass}>
            Behavioral Questions
          </NavLink>
          <NavLink to="Roadmap" className={sideLinkClass}>
            Roadmap
          </NavLink>
          <NavLink to="suggestions" className={sideLinkClass}>
            Resume Suggestions
          </NavLink>
          <NavLink to="/dashboard" className={sideLinkClass}>
            Dashboard
          </NavLink>
        </aside>

        <section className="lg:col-span-6 min-w-0">
          <Outlet />
        </section>

        <aside className="lg:col-span-3 glass rounded-2xl p-5 text-zinc-100">
          <div className="flex flex-col items-center gap-2">
            <h2 className="self-start text-xs uppercase tracking-wider text-zinc-400 font-semibold">
              Match Score
            </h2>
            <ScoreCircle percentage={report.report.matchScore} />
          </div>
          <div className="mt-6 border-t border-white/10 pt-4">
            <h2 className="text-sm uppercase tracking-wider text-zinc-400 mb-3 font-semibold">
              Skill Gaps
            </h2>
            <div className="flex flex-wrap gap-2">
              {(report.skillgap || []).map((q, index) => (
                <Levelofskill key={index} skilllevel={q.severity} data={q.skill} />
              ))}
            </div>
          </div>
        </aside>
      </div>
    </div>
  )
}

export default Interview
