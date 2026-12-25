import React, { useEffect, useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import axios from 'axios'
import { Search, Trash2, FileText, TrendingUp, Award, Calendar } from 'lucide-react'
import LoadingSpinner from '../../../src/components/LoadingSpinner'
import EmptyState from '../../../src/components/EmptyState'

const Dashboard = () => {
  const [reports, setReports] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [search, setSearch] = useState('')
  const [sortBy, setSortBy] = useState('date_desc')
  const [confirmDeleteId, setConfirmDeleteId] = useState(null)
  const [deletingId, setDeletingId] = useState(null)
  const navigate = useNavigate()

  useEffect(() => {
    const fetchReports = async () => {
      try {
        setLoading(true)
        const res = await axios.get('/api/interview/reports', { withCredentials: true })
        setReports(res.data.report || [])
      } catch (err) {
        setError('Failed to fetch reports')
        console.log(err)
      } finally {
        setLoading(false)
      }
    }
    fetchReports()
  }, [])

  const handleDelete = async (id) => {
    try {
      setDeletingId(id)
      await axios.delete(`/api/interview/report/${id}`, { withCredentials: true })
      setReports((prev) => prev.filter((r) => r.sno !== id))
      setConfirmDeleteId(null)
    } catch (err) {
      console.log(err)
      setError('Failed to delete report')
    } finally {
      setDeletingId(null)
    }
  }

  const stats = useMemo(() => {
    const total = reports.length
    if (total === 0) {
      return { total: 0, avg: 0, best: 0, latest: '—' }
    }
    const scores = reports.map((r) => Number(r.matchScore || 0))
    const avg = Math.round(scores.reduce((a, b) => a + b, 0) / total)
    const best = Math.max(...scores)
    const dated = reports
      .map((r) => (r.createdAt ? new Date(r.createdAt) : null))
      .filter((d) => d && !Number.isNaN(d.getTime()))
      .sort((a, b) => b - a)
    const latest = dated.length > 0 ? dated[0].toLocaleDateString() : '—'
    return { total, avg, best, latest }
  }, [reports])

  const filteredReports = useMemo(() => {
    const q = search.trim().toLowerCase()
    const list = reports.filter((r) => {
      if (!q) return true
      return (
        (r.jobDesciption || '').toLowerCase().includes(q) ||
        (r.selfDescription || '').toLowerCase().includes(q)
      )
    })

    return [...list].sort((a, b) => {
      if (sortBy === 'score_desc') return (b.matchScore || 0) - (a.matchScore || 0)
      if (sortBy === 'score_asc') return (a.matchScore || 0) - (b.matchScore || 0)
      const da = a.createdAt ? new Date(a.createdAt).getTime() : 0
      const db = b.createdAt ? new Date(b.createdAt).getTime() : 0
      if (sortBy === 'date_asc') return da - db
      return db - da
    })
  }, [reports, search, sortBy])

  const scoreColor = (score) => {
    if (score >= 75) return 'text-emerald-400'
    if (score >= 40) return 'text-amber-400'
    return 'text-red-400'
  }

  const barColor = (score) => {
    if (score >= 75) return 'bg-emerald-500'
    if (score >= 40) return 'bg-amber-500'
    return 'bg-red-500'
  }

  if (loading) return <LoadingSpinner fullPage label="Loading your reports..." />
  if (error) {
    return (
      <div className="max-w-7xl mx-auto w-full px-4 py-12">
        <p className="text-red-400 text-center text-lg">{error}</p>
      </div>
    )
  }

  return (
    <div className="max-w-7xl mx-auto w-full px-4 sm:px-6 lg:px-8 py-8 flex flex-col gap-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-white/10 pb-5">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold text-zinc-100">My Interview Reports</h1>
          <p className="text-sm text-zinc-400 mt-1">Track your resume match scores and interview prep plans.</p>
        </div>
        <button
          type="button"
          onClick={() => navigate('/resumeupload')}
          className="btn-primary self-start sm:self-auto"
        >
          Analyse New Resume →
        </button>
      </div>

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="glass rounded-2xl p-4 flex items-center justify-between">
          <div>
            <p className="text-xs uppercase tracking-wider text-zinc-400">Total Reports</p>
            <p className="text-2xl font-bold text-white mt-1">{stats.total}</p>
          </div>
          <FileText size={20} className="text-orange-400" />
        </div>
        <div className="glass rounded-2xl p-4 flex items-center justify-between">
          <div>
            <p className="text-xs uppercase tracking-wider text-zinc-400">Average Score</p>
            <p className="text-2xl font-bold text-white mt-1">{stats.avg}%</p>
          </div>
          <TrendingUp size={20} className="text-orange-400" />
        </div>
        <div className="glass rounded-2xl p-4 flex items-center justify-between">
          <div>
            <p className="text-xs uppercase tracking-wider text-zinc-400">Best Score</p>
            <p className="text-2xl font-bold text-white mt-1">{stats.best}%</p>
          </div>
          <Award size={20} className="text-emerald-400" />
        </div>
        <div className="glass rounded-2xl p-4 flex items-center justify-between">
          <div>
            <p className="text-xs uppercase tracking-wider text-zinc-400">Latest Analysis</p>
            <p className="text-lg font-semibold text-white mt-1">{stats.latest}</p>
          </div>
          <Calendar size={20} className="text-zinc-400" />
        </div>
      </div>

      {reports.length > 0 && (
        <div className="flex flex-col sm:flex-row gap-3">
          <div className="relative flex-1">
            <Search size={16} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-zinc-400" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search by job description or profile..."
              className="glass-input w-full rounded-xl pl-10 pr-4 py-2.5 text-sm"
            />
          </div>
          <select
            value={sortBy}
            onChange={(e) => setSortBy(e.target.value)}
            className="glass-input rounded-xl px-4 py-2.5 text-sm bg-zinc-900"
          >
            <option value="date_desc">Newest First</option>
            <option value="date_asc">Oldest First</option>
            <option value="score_desc">Highest Score</option>
            <option value="score_asc">Lowest Score</option>
          </select>
        </div>
      )}

      {reports.length === 0 ? (
        <EmptyState
          title="No reports yet"
          description="Upload your resume and target job description to generate your first interview plan."
          actionLabel="Analyse New Resume"
          actionTo="/resumeupload"
        />
      ) : filteredReports.length === 0 ? (
        <EmptyState
          title="No matching reports"
          description="Try clearing your search filter."
          actionLabel="Clear Search"
          onAction={() => setSearch('')}
        />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {filteredReports.map((r) => (
            <div
              key={r.sno}
              onClick={() => navigate(`/interview/${r.sno}/overview`)}
              className="glass p-5 rounded-2xl cursor-pointer hover:border-white/25 transition-all flex flex-col justify-between gap-4"
            >
              <div>
                <div className="flex items-start justify-between gap-2">
                  <p className="text-base font-semibold text-zinc-100 line-clamp-2">
                    {r.jobDesciption}
                  </p>
                  <button
                    type="button"
                    onClick={(e) => {
                      e.stopPropagation()
                      setConfirmDeleteId(r.sno)
                    }}
                    className="p-1.5 rounded-lg text-zinc-400 hover:text-red-400 hover:bg-red-500/10 shrink-0"
                    title="Delete report"
                  >
                    <Trash2 size={16} />
                  </button>
                </div>
                <p className="text-sm text-zinc-400 mt-2 line-clamp-2">{r.selfDescription}</p>
              </div>

              {confirmDeleteId === r.sno ? (
                <div
                  onClick={(e) => e.stopPropagation()}
                  className="bg-red-500/10 border border-red-500/25 rounded-xl p-3 flex items-center justify-between gap-2"
                >
                  <span className="text-xs text-red-200">Delete this report?</span>
                  <div className="flex gap-2">
                    <button
                      type="button"
                      disabled={deletingId === r.sno}
                      onClick={() => handleDelete(r.sno)}
                      className="btn-danger !py-1 !px-2.5 text-xs"
                    >
                      {deletingId === r.sno ? 'Deleting...' : 'Confirm'}
                    </button>
                    <button
                      type="button"
                      onClick={() => setConfirmDeleteId(null)}
                      className="btn-secondary !py-1 !px-2.5 text-xs"
                    >
                      Cancel
                    </button>
                  </div>
                </div>
              ) : (
                <div className="border-t border-white/10 pt-3 space-y-2">
                  <div className="flex justify-between items-center">
                    <span className="text-xs uppercase tracking-wider text-zinc-400">
                      Match Score
                    </span>
                    <span className={`text-lg font-bold ${scoreColor(r.matchScore)}`}>
                      {r.matchScore}%
                    </span>
                  </div>
                  <div className="w-full h-1.5 bg-white/10 rounded-full overflow-hidden">
                    <div
                      className={`h-full ${barColor(r.matchScore)} rounded-full transition-all`}
                      style={{ width: `${Math.min(100, Math.max(0, r.matchScore || 0))}%` }}
                    />
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

export default Dashboard
