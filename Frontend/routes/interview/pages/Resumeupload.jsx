import React from 'react'
import { SquareMousePointer, User } from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import axios from 'axios'
import { motion } from 'framer-motion'
import { useState } from 'react'
import { LineSpinner } from 'ldrs/react'
import 'ldrs/react/LineSpinner.css'

const Resumeupload = () => {
  const navigate = useNavigate()
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState("")

  async function handleSubmit(e) {
    e.preventDefault()
    try {
      setLoading(true)
      setError("")
      const formData = new FormData(e.target)
      const response = await axios.post("/api/interview/", formData, {
        withCredentials: true
      })
      console.log(response.data)
      navigate(`/interview/${response.data.reportId}/overview`)
    } catch (err) {
      const detail = err.response?.data?.detail
      const msg = (typeof detail === "string" ? detail : detail?.message) || err.response?.data?.message || err.message || "Failed to analyse resume"
      console.log(msg)
      setError(msg)
    } finally {
      setLoading(false)
    }
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className='flex-1 flex justify-center items-center flex-col max-w-6xl mx-auto w-full px-4 sm:px-6 py-8'
    >
      <h1 className='text-3xl sm:text-4xl mb-3 text-zinc-100 font-bold text-center'>
        Create Your Custom <span className='text-orange-500'>Interview Plan</span>
      </h1>
      <p className='text-zinc-400 text-center text-sm sm:text-base'>
        Let our AI analyse the job requirements and your unique profile to build a winning strategy.
      </p>
      {error && <p className='text-red-400 text-sm my-3 text-center max-w-xl bg-red-500/10 border border-red-500/20 rounded-lg px-3 py-2'>{error}</p>}

      <form onSubmit={handleSubmit} className='text-white glass p-6 sm:p-8 gap-6 w-full rounded-2xl flex flex-col mt-6'>

        <div className='flex flex-col lg:flex-row gap-6 flex-1'>
          <div className='w-full lg:w-1/2 gap-3 flex flex-col'>
            <div className='flex gap-2 items-center'>
              <SquareMousePointer size={18} className='text-orange-400' />
              <p className='font-semibold'>Target Job Description</p>
            </div>
            <textarea
              className='glass-input rounded-xl resize-none placeholder-zinc-400 outline-0 flex-1 min-h-[220px] px-3 py-3'
              name="jobdescription" required
              placeholder="e.g. Full Stack Developer at a startup..."
            />
          </div>

          <div className='flex flex-col w-full lg:w-1/2 gap-4'>
            <div className='flex gap-2 items-center'>
              <User size={18} className='text-orange-400' />
              <p className='font-semibold'>Your Profile</p>
            </div>
            <div>
              <label className='text-sm text-zinc-300' htmlFor='resume'>Upload Resume (PDF)</label>
              <input
                className='glass-input w-full rounded-xl outline-0 px-3 py-2 mt-1'
                type='file' required
                name="resume"
                accept=".pdf"
              />
            </div>
            <div className='flex flex-col flex-1 gap-1'>
              <label className='text-sm text-zinc-300' htmlFor='selfdescription'>Quick Self Description</label>
              <textarea
                className='glass-input rounded-xl flex-1 min-h-[140px] px-3 py-2 resize-none outline-0'
                name="selfdescription" required
                placeholder="e.g. I am a 2nd year CS student with React experience..."
              />
            </div>
          </div>
        </div>

        <motion.button
          whileHover={!loading ? {
            boxShadow: "0 0 0 2px rgba(255, 255, 255, 0.4), 0 0 12px rgba(255, 255, 255, 0.15)",
            scale: 1.01,
          } : {}}
          disabled={loading}
          type="submit"
          className='submitbutton mt-4 flex items-center justify-center gap-3 disabled:opacity-70 disabled:cursor-not-allowed'
        >
          {loading ? (
            <>
              <LineSpinner size="20" stroke="2" speed="1" color="white" />
              Generating your plan...
            </>
          ) : (
            'Generate My Interview Strategy'
          )}
        </motion.button>

      </form>
    </motion.div>
  )
}

export default Resumeupload