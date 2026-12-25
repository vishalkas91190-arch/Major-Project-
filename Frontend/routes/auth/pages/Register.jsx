import React, { useContext, useState } from 'react'
import { motion } from 'framer-motion'
import { Link, useNavigate } from 'react-router-dom'
import axios from 'axios'
import { AuthContext } from '../../../services/auth.context'

const Register = () => {
  const { setUser } = useContext(AuthContext)
  const navigate = useNavigate()
  const [username, setusername] = useState('')
  const [email, setemail] = useState('')
  const [password, setpassword] = useState('')
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  async function handleSubmit(e) {
    e.preventDefault()
    if (!email.trim() || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.trim())) {
      setError('Please enter a valid email address.')
      return
    }
    if (username.trim().length < 2) {
      setError('Username must be at least 2 characters.')
      return
    }
    if (password.length < 6) {
      setError('Password must be at least 6 characters.')
      return
    }

    try {
      setSubmitting(true)
      setError('')
      await axios.post(
        '/api/auth/register',
        { username: username.trim(), email: email.trim(), password },
        { withCredentials: true }
      )
      const userresponse = await axios.get('/api/auth/getme', {
        withCredentials: true,
      })
      if (userresponse.data?.rows?.[0]) {
        setUser(userresponse.data.rows[0])
      }
      navigate('/dashboard')
    } catch (err) {
      const detail = err.response?.data?.detail
      const msg =
        (typeof detail === 'string' ? detail : detail?.message) ||
        err.response?.data?.message ||
        err.message ||
        'Registration failed'
      setError(msg)
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="flex-1 flex items-center justify-center px-4 py-12">
      <motion.div
        className="auth"
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.35 }}
      >
        <h1 className="mainheading">Register</h1>
        {error && (
          <p className="text-red-400 text-sm text-center bg-red-500/10 border border-red-500/20 rounded-lg px-3 py-2">
            {error}
          </p>
        )}
        <form onSubmit={handleSubmit} className="flex flex-col gap-3" noValidate>
          <div className="inputs">
            <label htmlFor="email">Email</label>
            <input
              id="email"
              type="email"
              name="email"
              value={email}
              onChange={(e) => setemail(e.target.value)}
              placeholder="Enter email"
            />
          </div>
          <div className="inputs">
            <label htmlFor="username">Username</label>
            <input
              id="username"
              type="text"
              name="username"
              value={username}
              onChange={(e) => setusername(e.target.value)}
              placeholder="Enter username"
            />
          </div>
          <div className="inputs">
            <label htmlFor="password">Password</label>
            <input
              id="password"
              type="password"
              name="password"
              value={password}
              onChange={(e) => setpassword(e.target.value)}
              placeholder="At least 6 characters"
            />
          </div>
          <button type="submit" disabled={submitting} className="submitbutton disabled:opacity-60">
            {submitting ? 'Creating account...' : 'Register'}
          </button>
        </form>
        <p className="text-sm text-zinc-400 text-center">
          Already have an account?{' '}
          <Link to="/login" className="text-orange-400 hover:text-orange-300 font-medium">
            Login
          </Link>
        </p>
      </motion.div>
    </div>
  )
}

export default Register
