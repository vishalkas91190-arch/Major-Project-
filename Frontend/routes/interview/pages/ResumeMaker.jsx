import React, { useEffect, useState } from 'react'
import axios from 'axios'
import {
  Sparkles,
  Plus,
  Trash2,
  Save,
  Copy,
  Printer,
  Check,
  Wand2,
  FilePlus,
  CopyPlus,
} from 'lucide-react'
import LoadingSpinner from '../../../src/components/LoadingSpinner'

const emptyForm = () => ({
  title: 'My Resume',
  personalInfo: { fullName: '', email: '', phone: '', location: '' },
  links: { github: '', linkedin: '', portfolio: '' },
  summary: '',
  skills: [],
  experience: [{ company: '', role: '', duration: '', bullets: [''] }],
  projects: [{ name: '', technologies: '', bullets: [''] }],
  education: [{ institution: '', degree: '', year: '' }],
  certifications: [],
  suggestedNotes: [],
})

const steps = ['Personal & Links', 'Summary & Skills', 'Experience', 'Projects', 'Education & Certs']

const ResumeMaker = () => {
  const [form, setForm] = useState(emptyForm)
  const [activeStep, setActiveStep] = useState(0)
  const [editingId, setEditingId] = useState(null)
  const [savedList, setSavedList] = useState([])
  const [loadingList, setLoadingList] = useState(true)
  const [generating, setGenerating] = useState(false)
  const [tailoring, setTailoring] = useState(false)
  const [saving, setSaving] = useState(false)
  const [skillInput, setSkillInput] = useState('')
  const [certInput, setCertInput] = useState('')
  const [jobDesc, setJobDesc] = useState('')
  const [tailorKeywords, setTailorKeywords] = useState(null)
  const [copiedText, setCopiedText] = useState(false)
  const [error, setError] = useState('')
  const [statusMsg, setStatusMsg] = useState('')

  const fetchSaved = async () => {
    try {
      setLoadingList(true)
      const res = await axios.get('/api/resume-maker/', { withCredentials: true })
      setSavedList(res.data.resumes || [])
    } catch (err) {
      console.log(err)
    } finally {
      setLoadingList(false)
    }
  }

  useEffect(() => {
    fetchSaved()
  }, [])

  const showStatus = (msg) => {
    setStatusMsg(msg)
    setTimeout(() => setStatusMsg(''), 3000)
  }

  const extractErr = (err, fallback) => {
    const detail = err.response?.data?.detail
    return (typeof detail === 'string' ? detail : detail?.message) || err.message || fallback
  }

  const addSkill = () => {
    const s = skillInput.trim()
    if (!s || form.skills.includes(s)) return
    setForm((p) => ({ ...p, skills: [...p.skills, s] }))
    setSkillInput('')
  }

  const addCert = () => {
    const c = certInput.trim()
    if (!c) return
    setForm((p) => ({ ...p, certifications: [...p.certifications, c] }))
    setCertInput('')
  }

  const updateArrayItem = (field, idx, key, value) => {
    setForm((p) => {
      const next = [...p[field]]
      next[idx] = { ...next[idx], [key]: value }
      return { ...p, [field]: next }
    })
  }

  const handleGenerateAI = async () => {
    try {
      setGenerating(true)
      setError('')
      const res = await axios.post('/api/resume-maker/generate', form, { withCredentials: true })
      setForm((p) => ({
        ...p,
        summary: res.data.summary ?? p.summary,
        experience: res.data.experience?.length ? res.data.experience : p.experience,
        projects: res.data.projects?.length ? res.data.projects : p.projects,
        skills: res.data.skills?.length ? res.data.skills : p.skills,
        suggestedNotes: res.data.suggestedNotes || [],
      }))
      showStatus('AI polished your resume!')
    } catch (err) {
      setError(extractErr(err, 'AI generation failed'))
    } finally {
      setGenerating(false)
    }
  }

  const handleTailor = async () => {
    if (!jobDesc.trim()) {
      setError('Paste a target job description first to tailor your resume.')
      return
    }
    try {
      setTailoring(true)
      setError('')
      const res = await axios.post(
        '/api/resume-maker/tailor',
        { resume: form, jobDescription: jobDesc },
        { withCredentials: true }
      )
      setForm((p) => ({
        ...p,
        summary: res.data.summary ?? p.summary,
        skills: res.data.skills?.length ? res.data.skills : p.skills,
        suggestedNotes: res.data.suggestedNotes || p.suggestedNotes,
      }))
      setTailorKeywords({
        matched: res.data.matchedKeywords || [],
        missing: res.data.missingKeywords || [],
      })
      showStatus('Tailored summary and skills to job!')
    } catch (err) {
      setError(extractErr(err, 'Tailoring failed'))
    } finally {
      setTailoring(false)
    }
  }

  const handleSave = async () => {
    try {
      setSaving(true)
      setError('')
      if (editingId) {
        await axios.put(`/api/resume-maker/${editingId}`, form, { withCredentials: true })
        showStatus('Resume updated!')
      } else {
        const res = await axios.post('/api/resume-maker/', form, { withCredentials: true })
        setEditingId(res.data.id)
        showStatus('Resume saved!')
      }
      fetchSaved()
    } catch (err) {
      setError(extractErr(err, 'Failed to save resume'))
    } finally {
      setSaving(false)
    }
  }

  const handleOpen = (item) => {
    setEditingId(item.id)
    setForm({
      title: item.title || 'Untitled Resume',
      personalInfo: item.personalInfo || { fullName: '', email: '', phone: '', location: '' },
      links: item.links || { github: '', linkedin: '', portfolio: '' },
      summary: item.summary || '',
      skills: item.skills || [],
      experience: item.experience?.length
        ? item.experience
        : [{ company: '', role: '', duration: '', bullets: [''] }],
      projects: item.projects?.length
        ? item.projects
        : [{ name: '', technologies: '', bullets: [''] }],
      education: item.education?.length ? item.education : [{ institution: '', degree: '', year: '' }],
      certifications: item.certifications || [],
      suggestedNotes: item.suggestedNotes || [],
    })
    setTailorKeywords(null)
    showStatus(`Loaded "${item.title}"`)
  }

  const handleDuplicate = async (id) => {
    try {
      await axios.post(`/api/resume-maker/${id}/duplicate`, {}, { withCredentials: true })
      fetchSaved()
      showStatus('Resume duplicated!')
    } catch (err) {
      setError(extractErr(err, 'Duplicate failed'))
    }
  }

  const handleDelete = async (id) => {
    try {
      await axios.delete(`/api/resume-maker/${id}`, { withCredentials: true })
      if (editingId === id) {
        setEditingId(null)
        setForm(emptyForm())
      }
      setSavedList((prev) => prev.filter((r) => r.id !== id))
      showStatus('Resume deleted')
    } catch (err) {
      setError(extractErr(err, 'Delete failed'))
    }
  }

  const copyAsText = () => {
    const p = form.personalInfo
    const links = [form.links.linkedin, form.links.github, form.links.portfolio].filter(Boolean).join(' | ')
    const lines = [
      p.fullName || 'Your Name',
      [p.email, p.phone, p.location].filter(Boolean).join(' | '),
      links,
      '',
      form.summary ? `SUMMARY\n${form.summary}\n` : '',
      form.skills.length ? `SKILLS\n${form.skills.join(', ')}\n` : '',
      form.experience.some((e) => e.company || e.role)
        ? `EXPERIENCE\n${form.experience
            .filter((e) => e.company || e.role)
            .map(
              (e) =>
                `${e.role} — ${e.company} (${e.duration})\n${(e.bullets || [])
                  .filter(Boolean)
                  .map((b) => `• ${b}`)
                  .join('\n')}`
            )
            .join('\n\n')}\n`
        : '',
      form.projects.some((pr) => pr.name)
        ? `PROJECTS\n${form.projects
            .filter((pr) => pr.name)
            .map(
              (pr) =>
                `${pr.name}${pr.technologies ? ` (${pr.technologies})` : ''}\n${(pr.bullets || [])
                  .filter(Boolean)
                  .map((b) => `• ${b}`)
                  .join('\n')}`
            )
            .join('\n\n')}\n`
        : '',
      form.education.some((ed) => ed.institution || ed.degree)
        ? `EDUCATION\n${form.education
            .filter((ed) => ed.institution || ed.degree)
            .map((ed) => `${ed.degree} — ${ed.institution} (${ed.year})`)
            .join('\n')}\n`
        : '',
      form.certifications.length ? `CERTIFICATIONS\n${form.certifications.join(', ')}` : '',
    ]
    navigator.clipboard.writeText(lines.filter((l) => l !== '').join('\n'))
    setCopiedText(true)
    setTimeout(() => setCopiedText(false), 1500)
  }

  return (
    <div className="max-w-7xl mx-auto w-full px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      {/* Header */}
      <div className="no-print flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-white/10 pb-5">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold text-white">AI Resume Maker</h1>
          <p className="text-sm text-zinc-400 mt-1">
            Build an ATS-friendly resume step-by-step, polish with AI, and export to PDF.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <button
            type="button"
            onClick={() => {
              setEditingId(null)
              setForm(emptyForm())
              setTailorKeywords(null)
            }}
            className="btn-secondary flex items-center gap-1.5 text-sm"
          >
            <FilePlus size={16} /> New Draft
          </button>
          <button
            type="button"
            onClick={handleGenerateAI}
            disabled={generating}
            className="btn-primary flex items-center gap-1.5 text-sm disabled:opacity-60"
          >
            <Sparkles size={16} /> {generating ? 'Polishing...' : 'Generate with AI'}
          </button>
          <button
            type="button"
            onClick={handleSave}
            disabled={saving}
            className="btn-secondary flex items-center gap-1.5 text-sm disabled:opacity-60"
          >
            <Save size={16} /> {saving ? 'Saving...' : editingId ? 'Update' : 'Save Draft'}
          </button>
        </div>
      </div>

      {error && (
        <p className="no-print text-red-400 text-sm bg-red-500/10 border border-red-500/20 rounded-xl px-4 py-3">
          {error}
        </p>
      )}
      {statusMsg && (
        <p className="no-print text-emerald-300 text-sm bg-emerald-500/10 border border-emerald-500/20 rounded-xl px-4 py-3">
          {statusMsg}
        </p>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
        {/* Left: Step-by-step Form */}
        <div className="no-print lg:col-span-6 space-y-5">
          <div className="glass rounded-2xl p-5 space-y-4">
            <div className="flex items-center justify-between gap-3">
              <label className="text-xs uppercase tracking-wider text-zinc-400">Resume Title</label>
              <input
                type="text"
                value={form.title}
                onChange={(e) => setForm((p) => ({ ...p, title: e.target.value }))}
                className="glass-input rounded-lg px-3 py-1.5 text-sm flex-1 max-w-xs"
                placeholder="e.g. Frontend Engineer Resume"
              />
            </div>

            {/* Step Pills */}
            <div className="flex flex-wrap gap-2 border-b border-white/10 pb-3">
              {steps.map((label, idx) => (
                <button
                  key={label}
                  type="button"
                  onClick={() => setActiveStep(idx)}
                  className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-colors ${
                    activeStep === idx
                      ? 'bg-orange-500 text-white'
                      : 'bg-white/5 text-zinc-300 hover:bg-white/10'
                  }`}
                >
                  {idx + 1}. {label}
                </button>
              ))}
            </div>

            {/* Step 0: Personal & Links */}
            {activeStep === 0 && (
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <input
                  className="glass-input rounded-lg px-3 py-2 text-sm"
                  placeholder="Full Name"
                  value={form.personalInfo.fullName}
                  onChange={(e) =>
                    setForm((p) => ({
                      ...p,
                      personalInfo: { ...p.personalInfo, fullName: e.target.value },
                    }))
                  }
                />
                <input
                  className="glass-input rounded-lg px-3 py-2 text-sm"
                  placeholder="Email"
                  value={form.personalInfo.email}
                  onChange={(e) =>
                    setForm((p) => ({
                      ...p,
                      personalInfo: { ...p.personalInfo, email: e.target.value },
                    }))
                  }
                />
                <input
                  className="glass-input rounded-lg px-3 py-2 text-sm"
                  placeholder="Phone"
                  value={form.personalInfo.phone}
                  onChange={(e) =>
                    setForm((p) => ({
                      ...p,
                      personalInfo: { ...p.personalInfo, phone: e.target.value },
                    }))
                  }
                />
                <input
                  className="glass-input rounded-lg px-3 py-2 text-sm"
                  placeholder="Location (e.g. Bengaluru, IN)"
                  value={form.personalInfo.location}
                  onChange={(e) =>
                    setForm((p) => ({
                      ...p,
                      personalInfo: { ...p.personalInfo, location: e.target.value },
                    }))
                  }
                />
                <input
                  className="glass-input rounded-lg px-3 py-2 text-sm"
                  placeholder="GitHub URL"
                  value={form.links.github}
                  onChange={(e) =>
                    setForm((p) => ({ ...p, links: { ...p.links, github: e.target.value } }))
                  }
                />
                <input
                  className="glass-input rounded-lg px-3 py-2 text-sm"
                  placeholder="LinkedIn URL"
                  value={form.links.linkedin}
                  onChange={(e) =>
                    setForm((p) => ({ ...p, links: { ...p.links, linkedin: e.target.value } }))
                  }
                />
                <input
                  className="glass-input rounded-lg px-3 py-2 text-sm sm:col-span-2"
                  placeholder="Portfolio URL"
                  value={form.links.portfolio}
                  onChange={(e) =>
                    setForm((p) => ({ ...p, links: { ...p.links, portfolio: e.target.value } }))
                  }
                />
              </div>
            )}

            {/* Step 1: Summary & Skills */}
            {activeStep === 1 && (
              <div className="space-y-4">
                <div>
                  <label className="text-xs uppercase tracking-wider text-zinc-400">
                    Professional Summary / Objective
                  </label>
                  <textarea
                    rows={4}
                    className="glass-input w-full rounded-lg px-3 py-2 text-sm mt-1"
                    placeholder="Brief summary of your background and target role..."
                    value={form.summary}
                    onChange={(e) => setForm((p) => ({ ...p, summary: e.target.value }))}
                  />
                </div>
                <div>
                  <label className="text-xs uppercase tracking-wider text-zinc-400">Skills</label>
                  <div className="flex gap-2 mt-1">
                    <input
                      className="glass-input flex-1 rounded-lg px-3 py-2 text-sm"
                      placeholder="Add a skill (e.g. React, Python)"
                      value={skillInput}
                      onChange={(e) => setSkillInput(e.target.value)}
                      onKeyDown={(e) => {
                        if (e.key === 'Enter') {
                          e.preventDefault()
                          addSkill()
                        }
                      }}
                    />
                    <button type="button" onClick={addSkill} className="btn-secondary text-sm">
                      Add
                    </button>
                  </div>
                  <div className="flex flex-wrap gap-2 mt-3">
                    {form.skills.map((sk) => (
                      <span
                        key={sk}
                        className="px-2.5 py-1 rounded-lg text-xs bg-orange-500/15 border border-orange-500/30 text-orange-200 flex items-center gap-1.5"
                      >
                        {sk}
                        <button
                          type="button"
                          onClick={() =>
                            setForm((p) => ({ ...p, skills: p.skills.filter((s) => s !== sk) }))
                          }
                          className="hover:text-white"
                        >
                          ×
                        </button>
                      </span>
                    ))}
                  </div>
                </div>
              </div>
            )}

            {/* Step 2: Experience */}
            {activeStep === 2 && (
              <div className="space-y-4">
                {form.experience.map((exp, idx) => (
                  <div key={idx} className="border border-white/10 rounded-xl p-3 space-y-2">
                    <div className="flex justify-between items-center">
                      <span className="text-xs font-semibold text-zinc-400">Experience #{idx + 1}</span>
                      {form.experience.length > 1 && (
                        <button
                          type="button"
                          onClick={() =>
                            setForm((p) => ({
                              ...p,
                              experience: p.experience.filter((_, i) => i !== idx),
                            }))
                          }
                          className="text-red-400 text-xs hover:underline"
                        >
                          Remove
                        </button>
                      )}
                    </div>
                    <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
                      <input
                        className="glass-input rounded-lg px-2.5 py-1.5 text-sm"
                        placeholder="Role"
                        value={exp.role}
                        onChange={(e) => updateArrayItem('experience', idx, 'role', e.target.value)}
                      />
                      <input
                        className="glass-input rounded-lg px-2.5 py-1.5 text-sm"
                        placeholder="Company"
                        value={exp.company}
                        onChange={(e) => updateArrayItem('experience', idx, 'company', e.target.value)}
                      />
                      <input
                        className="glass-input rounded-lg px-2.5 py-1.5 text-sm"
                        placeholder="Duration"
                        value={exp.duration}
                        onChange={(e) => updateArrayItem('experience', idx, 'duration', e.target.value)}
                      />
                    </div>
                    <textarea
                      rows={3}
                      className="glass-input w-full rounded-lg px-2.5 py-1.5 text-sm"
                      placeholder="Bullet points (one per line)"
                      value={(exp.bullets || []).join('\n')}
                      onChange={(e) =>
                        updateArrayItem('experience', idx, 'bullets', e.target.value.split('\n'))
                      }
                    />
                  </div>
                ))}
                <button
                  type="button"
                  onClick={() =>
                    setForm((p) => ({
                      ...p,
                      experience: [...p.experience, { company: '', role: '', duration: '', bullets: [''] }],
                    }))
                  }
                  className="btn-secondary flex items-center gap-1.5 text-xs"
                >
                  <Plus size={14} /> Add Experience
                </button>
              </div>
            )}

            {/* Step 3: Projects */}
            {activeStep === 3 && (
              <div className="space-y-4">
                {form.projects.map((proj, idx) => (
                  <div key={idx} className="border border-white/10 rounded-xl p-3 space-y-2">
                    <div className="flex justify-between items-center">
                      <span className="text-xs font-semibold text-zinc-400">Project #{idx + 1}</span>
                      {form.projects.length > 1 && (
                        <button
                          type="button"
                          onClick={() =>
                            setForm((p) => ({
                              ...p,
                              projects: p.projects.filter((_, i) => i !== idx),
                            }))
                          }
                          className="text-red-400 text-xs hover:underline"
                        >
                          Remove
                        </button>
                      )}
                    </div>
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                      <input
                        className="glass-input rounded-lg px-2.5 py-1.5 text-sm"
                        placeholder="Project Name"
                        value={proj.name}
                        onChange={(e) => updateArrayItem('projects', idx, 'name', e.target.value)}
                      />
                      <input
                        className="glass-input rounded-lg px-2.5 py-1.5 text-sm"
                        placeholder="Technologies (e.g. React, FastAPI)"
                        value={proj.technologies}
                        onChange={(e) =>
                          updateArrayItem('projects', idx, 'technologies', e.target.value)
                        }
                      />
                    </div>
                    <textarea
                      rows={3}
                      className="glass-input w-full rounded-lg px-2.5 py-1.5 text-sm"
                      placeholder="Bullet points (one per line)"
                      value={(proj.bullets || []).join('\n')}
                      onChange={(e) =>
                        updateArrayItem('projects', idx, 'bullets', e.target.value.split('\n'))
                      }
                    />
                  </div>
                ))}
                <button
                  type="button"
                  onClick={() =>
                    setForm((p) => ({
                      ...p,
                      projects: [...p.projects, { name: '', technologies: '', bullets: [''] }],
                    }))
                  }
                  className="btn-secondary flex items-center gap-1.5 text-xs"
                >
                  <Plus size={14} /> Add Project
                </button>
              </div>
            )}

            {/* Step 4: Education & Certifications */}
            {activeStep === 4 && (
              <div className="space-y-4">
                {form.education.map((ed, idx) => (
                  <div key={idx} className="grid grid-cols-1 sm:grid-cols-3 gap-2">
                    <input
                      className="glass-input rounded-lg px-2.5 py-1.5 text-sm"
                      placeholder="Institution"
                      value={ed.institution}
                      onChange={(e) => updateArrayItem('education', idx, 'institution', e.target.value)}
                    />
                    <input
                      className="glass-input rounded-lg px-2.5 py-1.5 text-sm"
                      placeholder="Degree"
                      value={ed.degree}
                      onChange={(e) => updateArrayItem('education', idx, 'degree', e.target.value)}
                    />
                    <input
                      className="glass-input rounded-lg px-2.5 py-1.5 text-sm"
                      placeholder="Year"
                      value={ed.year}
                      onChange={(e) => updateArrayItem('education', idx, 'year', e.target.value)}
                    />
                  </div>
                ))}
                <button
                  type="button"
                  onClick={() =>
                    setForm((p) => ({
                      ...p,
                      education: [...p.education, { institution: '', degree: '', year: '' }],
                    }))
                  }
                  className="btn-secondary flex items-center gap-1.5 text-xs"
                >
                  <Plus size={14} /> Add Education
                </button>

                <div className="pt-2 border-t border-white/10">
                  <label className="text-xs uppercase tracking-wider text-zinc-400">
                    Certifications
                  </label>
                  <div className="flex gap-2 mt-1">
                    <input
                      className="glass-input flex-1 rounded-lg px-3 py-2 text-sm"
                      placeholder="Add certification"
                      value={certInput}
                      onChange={(e) => setCertInput(e.target.value)}
                      onKeyDown={(e) => {
                        if (e.key === 'Enter') {
                          e.preventDefault()
                          addCert()
                        }
                      }}
                    />
                    <button type="button" onClick={addCert} className="btn-secondary text-sm">
                      Add
                    </button>
                  </div>
                  <div className="flex flex-wrap gap-2 mt-2">
                    {form.certifications.map((c, idx) => (
                      <span
                        key={idx}
                        className="px-2.5 py-1 rounded-lg text-xs bg-white/10 text-zinc-200 flex items-center gap-1.5"
                      >
                        {c}
                        <button
                          type="button"
                          onClick={() =>
                            setForm((p) => ({
                              ...p,
                              certifications: p.certifications.filter((_, i) => i !== idx),
                            }))
                          }
                        >
                          ×
                        </button>
                      </span>
                    ))}
                  </div>
                </div>
              </div>
            )}
          </div>

          {/* Suggested AI Review Notes */}
          {form.suggestedNotes?.length > 0 && (
            <div className="glass rounded-2xl p-4 border-amber-500/30 space-y-2">
              <p className="text-xs uppercase tracking-wider text-amber-400 font-semibold">
                Suggested Items (Review Before Keeping)
              </p>
              <ul className="list-disc pl-4 space-y-1 text-xs text-zinc-300">
                {form.suggestedNotes.map((note, idx) => (
                  <li key={idx}>{note}</li>
                ))}
              </ul>
            </div>
          )}

          {/* Tailor to Job */}
          <div className="glass rounded-2xl p-5 space-y-3">
            <h2 className="text-sm font-semibold text-zinc-100 flex items-center gap-2">
              <Wand2 size={16} className="text-orange-400" /> Tailor to Job Description (Optional)
            </h2>
            <textarea
              rows={3}
              value={jobDesc}
              onChange={(e) => setJobDesc(e.target.value)}
              placeholder="Paste target job description to tailor summary & skills..."
              className="glass-input w-full rounded-xl px-3 py-2 text-sm"
            />
            <button
              type="button"
              onClick={handleTailor}
              disabled={tailoring}
              className="btn-secondary text-xs disabled:opacity-60"
            >
              {tailoring ? 'Tailoring...' : 'Tailor Summary & Skills'}
            </button>
            {tailorKeywords && (
              <div className="text-xs space-y-1 pt-2 border-t border-white/10">
                <p className="text-emerald-400">
                  Matched: {tailorKeywords.matched.join(', ') || 'None'}
                </p>
                <p className="text-red-400">
                  Missing: {tailorKeywords.missing.join(', ') || 'None'}
                </p>
              </div>
            )}
          </div>
        </div>

        {/* Right: Live Preview + Export */}
        <div className="lg:col-span-6 space-y-4">
          <div className="no-print flex items-center justify-between">
            <h2 className="text-sm font-semibold uppercase tracking-wider text-zinc-400">
              Live Preview
            </h2>
            <div className="flex gap-2">
              <button
                type="button"
                onClick={copyAsText}
                className="btn-secondary flex items-center gap-1.5 !py-1.5 !px-3 text-xs"
              >
                {copiedText ? <Check size={14} className="text-emerald-400" /> : <Copy size={14} />}
                {copiedText ? 'Copied' : 'Copy as Text'}
              </button>
              <button
                type="button"
                onClick={() => window.print()}
                className="btn-primary flex items-center gap-1.5 !py-1.5 !px-3 text-xs"
              >
                <Printer size={14} /> Download PDF
              </button>
            </div>
          </div>

          {/* Printable Resume Sheet */}
          <div className="print-only-area bg-white text-zinc-900 rounded-xl p-8 shadow-xl space-y-5 text-sm leading-relaxed">
            <div className="border-b border-zinc-300 pb-3">
              <h2 className="text-2xl font-bold text-zinc-900">
                {form.personalInfo.fullName || 'Your Name'}
              </h2>
              <p className="text-xs text-zinc-600 mt-1">
                {[form.personalInfo.email, form.personalInfo.phone, form.personalInfo.location]
                  .filter(Boolean)
                  .join(' • ')}
              </p>
              {(form.links.github || form.links.linkedin || form.links.portfolio) && (
                <p className="text-xs text-zinc-600 mt-0.5">
                  {[form.links.linkedin, form.links.github, form.links.portfolio]
                    .filter(Boolean)
                    .join(' • ')}
                </p>
              )}
            </div>

            {form.summary && (
              <div>
                <h3 className="text-xs font-bold uppercase tracking-wider text-zinc-700 border-b border-zinc-200 pb-1 mb-1.5">
                  Summary
                </h3>
                <p className="text-zinc-800">{form.summary}</p>
              </div>
            )}

            {form.skills.length > 0 && (
              <div>
                <h3 className="text-xs font-bold uppercase tracking-wider text-zinc-700 border-b border-zinc-200 pb-1 mb-1.5">
                  Skills
                </h3>
                <p className="text-zinc-800">{form.skills.join(' • ')}</p>
              </div>
            )}

            {form.experience.some((e) => e.company || e.role) && (
              <div>
                <h3 className="text-xs font-bold uppercase tracking-wider text-zinc-700 border-b border-zinc-200 pb-1 mb-2">
                  Experience
                </h3>
                <div className="space-y-3">
                  {form.experience
                    .filter((e) => e.company || e.role)
                    .map((exp, idx) => (
                      <div key={idx}>
                        <div className="flex justify-between font-semibold text-zinc-900">
                          <span>
                            {exp.role} {exp.company ? `— ${exp.company}` : ''}
                          </span>
                          <span className="text-xs font-normal text-zinc-600">{exp.duration}</span>
                        </div>
                        <ul className="list-disc pl-5 mt-1 space-y-0.5 text-zinc-800">
                          {(exp.bullets || []).filter(Boolean).map((b, bi) => (
                            <li key={bi}>{b}</li>
                          ))}
                        </ul>
                      </div>
                    ))}
                </div>
              </div>
            )}

            {form.projects.some((pr) => pr.name) && (
              <div>
                <h3 className="text-xs font-bold uppercase tracking-wider text-zinc-700 border-b border-zinc-200 pb-1 mb-2">
                  Projects
                </h3>
                <div className="space-y-2.5">
                  {form.projects
                    .filter((pr) => pr.name)
                    .map((pr, idx) => (
                      <div key={idx}>
                        <p className="font-semibold text-zinc-900">
                          {pr.name}{' '}
                          {pr.technologies && (
                            <span className="text-xs font-normal text-zinc-600">
                              ({pr.technologies})
                            </span>
                          )}
                        </p>
                        <ul className="list-disc pl-5 mt-1 space-y-0.5 text-zinc-800">
                          {(pr.bullets || []).filter(Boolean).map((b, bi) => (
                            <li key={bi}>{b}</li>
                          ))}
                        </ul>
                      </div>
                    ))}
                </div>
              </div>
            )}

            {form.education.some((ed) => ed.institution || ed.degree) && (
              <div>
                <h3 className="text-xs font-bold uppercase tracking-wider text-zinc-700 border-b border-zinc-200 pb-1 mb-1.5">
                  Education
                </h3>
                {form.education
                  .filter((ed) => ed.institution || ed.degree)
                  .map((ed, idx) => (
                    <div key={idx} className="flex justify-between text-zinc-800">
                      <span>
                        <strong>{ed.degree}</strong>
                        {ed.institution ? ` — ${ed.institution}` : ''}
                      </span>
                      <span className="text-xs text-zinc-600">{ed.year}</span>
                    </div>
                  ))}
              </div>
            )}

            {form.certifications.length > 0 && (
              <div>
                <h3 className="text-xs font-bold uppercase tracking-wider text-zinc-700 border-b border-zinc-200 pb-1 mb-1.5">
                  Certifications
                </h3>
                <p className="text-zinc-800">{form.certifications.join(' • ')}</p>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Saved Resumes */}
      <section className="no-print space-y-4 border-t border-white/10 pt-6">
        <h2 className="text-xl font-bold text-white">Saved Resumes</h2>
        {loadingList ? (
          <LoadingSpinner label="Loading saved resumes..." />
        ) : savedList.length === 0 ? (
          <p className="text-sm text-zinc-400">No saved resumes yet. Click Save Draft above to store one.</p>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {savedList.map((item) => (
              <div key={item.id} className="glass rounded-2xl p-4 flex flex-col justify-between gap-3">
                <div>
                  <h3 className="font-semibold text-zinc-100">{item.title}</h3>
                  <p className="text-xs text-zinc-400 mt-1">
                    {item.personalInfo?.fullName || 'No name'} •{' '}
                    {item.updatedAt ? new Date(item.updatedAt).toLocaleDateString() : ''}
                  </p>
                </div>
                <div className="flex items-center gap-2 pt-2 border-t border-white/10">
                  <button
                    type="button"
                    onClick={() => handleOpen(item)}
                    className="btn-secondary !py-1.5 !px-3 text-xs flex-1"
                  >
                    Open / Edit
                  </button>
                  <button
                    type="button"
                    onClick={() => handleDuplicate(item.id)}
                    className="btn-secondary !p-1.5"
                    title="Duplicate"
                  >
                    <CopyPlus size={15} />
                  </button>
                  <button
                    type="button"
                    onClick={() => handleDelete(item.id)}
                    className="btn-danger !p-1.5"
                    title="Delete"
                  >
                    <Trash2 size={15} />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  )
}

export default ResumeMaker
