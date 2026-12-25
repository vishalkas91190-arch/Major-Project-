import React, { useContext } from 'react'
import { motion } from 'framer-motion'
import { Link } from 'react-router-dom'
import {
  FileSearch,
  Target,
  MessageSquare,
  CalendarDays,
  Sparkles,
  Upload,
  Cpu,
  CheckCircle2,
} from 'lucide-react'
import { AuthContext } from '../../../services/auth.context'

const features = [
  {
    icon: FileSearch,
    title: 'Resume Analysis',
    desc: 'Section-by-section strengths, weaknesses, and ATS-friendliness scoring.',
  },
  {
    icon: Target,
    title: 'Skill Gap & Keywords',
    desc: 'Pinpoint matched and missing keywords directly from the job description.',
  },
  {
    icon: MessageSquare,
    title: 'Interview Questions',
    desc: 'Targeted technical and behavioral questions with model answer outlines.',
  },
  {
    icon: CalendarDays,
    title: 'Day-Wise Plan',
    desc: 'Structured preparation roadmap with daily focus areas and resources.',
  },
  {
    icon: Sparkles,
    title: 'AI Resume Maker',
    desc: 'Build a polished, ATS-ready resume from scratch and export to PDF.',
  },
]

const faqs = [
  {
    q: 'What file formats are supported for resume analysis?',
    a: 'You can upload any text-based PDF resume along with your target job description.',
  },
  {
    q: 'Does the AI Resume Maker invent experience?',
    a: 'No. It polishes and structures only the facts you provide, and clearly marks optional suggestions for review.',
  },
  {
    q: 'Can I revisit my previous reports?',
    a: 'Yes. All analyses are saved to your Dashboard where you can search, sort, review, or delete them anytime.',
  },
]

const Homepage = () => {
  const { user } = useContext(AuthContext)

  return (
    <div className="flex flex-col">
      {/* Hero */}
      <motion.section
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4 }}
        className="max-w-5xl mx-auto px-4 sm:px-6 py-20 text-center flex flex-col items-center gap-4"
      >
        <p className="text-orange-500 font-semibold tracking-widest text-sm uppercase">
          ANALYZE. PREPARE. GET HIRED.
        </p>
        <h1 className="text-4xl sm:text-6xl font-bold text-white leading-tight">
          Ace Your Next Interview <br className="hidden sm:block" />
          With AI-Powered Insights!
        </h1>
        <p className="mt-2 text-base sm:text-lg text-zinc-300 max-w-2xl">
          Upload your resume, get personalized interview questions, skill gap analysis, and a
          day-wise preparation plan.
        </p>

        <div className="mt-6 flex flex-wrap items-center justify-center gap-4">
          <Link to={user ? '/resumeupload' : '/register'} className="btn-primary !px-6 !py-3 text-base">
            Analyze My Resume →
          </Link>
          {user ? (
            <Link to="/dashboard" className="btn-secondary !px-6 !py-3 text-base">
              Go to Dashboard
            </Link>
          ) : (
            <Link to="/login" className="btn-secondary !px-6 !py-3 text-base">
              Login
            </Link>
          )}
        </div>
      </motion.section>

      {/* Stats Strip */}
      <section className="border-y border-white/10 bg-white/[0.02]">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 py-8 grid grid-cols-1 sm:grid-cols-3 gap-6 text-center">
          <div>
            <p className="text-3xl font-bold text-orange-400">10,000+</p>
            <p className="text-sm text-zinc-400 mt-1">Resumes Analyzed</p>
          </div>
          <div>
            <p className="text-3xl font-bold text-orange-400">92%</p>
            <p className="text-sm text-zinc-400 mt-1">Candidates Feel Better Prepared</p>
          </div>
          <div>
            <p className="text-3xl font-bold text-orange-400">7-Day</p>
            <p className="text-sm text-zinc-400 mt-1">Actionable Prep Roadmaps</p>
          </div>
        </div>
      </section>

      {/* How it works */}
      <section className="max-w-6xl mx-auto w-full px-4 sm:px-6 py-16">
        <h2 className="text-2xl sm:text-3xl font-bold text-center text-white mb-10">
          How It Works
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="glass rounded-2xl p-6 space-y-3">
            <div className="w-10 h-10 rounded-xl bg-orange-500/15 border border-orange-500/30 flex items-center justify-center text-orange-400">
              <Upload size={20} />
            </div>
            <h3 className="text-lg font-semibold text-white">1. Upload Resume &amp; JD</h3>
            <p className="text-sm text-zinc-400">
              Upload your PDF resume, paste the target job description, and add a brief intro.
            </p>
          </div>
          <div className="glass rounded-2xl p-6 space-y-3">
            <div className="w-10 h-10 rounded-xl bg-orange-500/15 border border-orange-500/30 flex items-center justify-center text-orange-400">
              <Cpu size={20} />
            </div>
            <h3 className="text-lg font-semibold text-white">2. AI Deep Analysis</h3>
            <p className="text-sm text-zinc-400">
              Get match &amp; ATS scores, missing keywords, bullet rewrites, and tailored questions.
            </p>
          </div>
          <div className="glass rounded-2xl p-6 space-y-3">
            <div className="w-10 h-10 rounded-xl bg-orange-500/15 border border-orange-500/30 flex items-center justify-center text-orange-400">
              <CheckCircle2 size={20} />
            </div>
            <h3 className="text-lg font-semibold text-white">3. Practice &amp; Polish</h3>
            <p className="text-sm text-zinc-400">
              Follow your day-by-day roadmap or build an ATS-ready resume in the AI Resume Maker.
            </p>
          </div>
        </div>
      </section>

      {/* Features Grid */}
      <section className="max-w-6xl mx-auto w-full px-4 sm:px-6 py-12">
        <h2 className="text-2xl sm:text-3xl font-bold text-center text-white mb-10">
          Everything You Need to Prepare
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {features.map((f) => {
            const Icon = f.icon
            return (
              <div key={f.title} className="glass rounded-2xl p-6 space-y-2.5">
                <Icon size={22} className="text-orange-400" />
                <h3 className="text-lg font-semibold text-white">{f.title}</h3>
                <p className="text-sm text-zinc-400">{f.desc}</p>
              </div>
            )
          })}
        </div>
      </section>

      {/* FAQ */}
      <section className="max-w-3xl mx-auto w-full px-4 sm:px-6 py-14">
        <h2 className="text-2xl sm:text-3xl font-bold text-center text-white mb-8">
          Frequently Asked Questions
        </h2>
        <div className="space-y-3">
          {faqs.map((item) => (
            <details key={item.q} className="glass rounded-2xl p-5">
              <summary className="cursor-pointer font-semibold text-zinc-100">{item.q}</summary>
              <p className="text-sm text-zinc-400 mt-3">{item.a}</p>
            </details>
          ))}
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-white/10 mt-auto">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 py-8 flex flex-col sm:flex-row items-center justify-between gap-4 text-sm text-zinc-400">
          <span className="font-semibold text-zinc-200">ResumeIQ</span>
          <div className="flex flex-wrap items-center gap-5">
            <Link to="/" className="hover:text-white">
              Home
            </Link>
            <Link to="/dashboard" className="hover:text-white">
              Dashboard
            </Link>
            <Link to="/resumeupload" className="hover:text-white">
              Analyse Resume
            </Link>
            <Link to="/resume-maker" className="hover:text-white">
              AI Resume Maker
            </Link>
          </div>
        </div>
      </footer>
    </div>
  )
}

export default Homepage
