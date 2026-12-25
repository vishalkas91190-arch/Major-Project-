import React, { useContext, useState } from 'react'
import { motion } from 'framer-motion'
import { Link, useNavigate } from 'react-router-dom'
import axios from 'axios'
import { AuthContext } from '../../../services/auth.context'

const Login = () => {
  const { setUser, loading, setloading } = useContext(AuthContext)
  const navigate = useNavigate()
  const [identifier, setidentifier] = useState('')
  const [password, setpassword] = useState('')
  const [error, setError] = useState('')

  async function handleSubmit(e) {
    e.preventDefault()
    if (!identifier.trim()) {
      setError('Please enter your email or username.')
      return
    }
    if (!password) {
      setError('Please enter your password.')
      return
    }

    setloading(true)
    setError('')
    try {
      const response = await axios.post(
        '/api/auth/login',
        { identifier: identifier.trim(), password },
        { withCredentials: true }
      )

      if (response.data?.message && response.data.message !== 'login successful') {
        setError(response.data.message)
        return
      }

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
        'Cannot connect to server.'
      setError(msg)
    } finally {
      setloading(false)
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
        <h1 className="mainheading">Login</h1>
        {error && (
          <p className="text-red-400 text-sm text-center bg-red-500/10 border border-red-500/20 rounded-lg px-3 py-2">
            {error}
          </p>
        )}
        <form onSubmit={handleSubmit} className="flex flex-col gap-3" noValidate>
          <div className="inputs">
            <label htmlFor="identifier">Email or Username</label>
            <input
              id="identifier"
              type="text"
              name="identifier"
              value={identifier}
              onChange={(e) => setidentifier(e.target.value)}
              placeholder="Enter email or username"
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
              placeholder="Enter password"
            />
          </div>
          <button type="submit" disabled={loading} className="submitbutton disabled:opacity-60">
            {loading ? 'Signing in...' : 'Login'}
          </button>
        </form>
        <p className="text-sm text-zinc-400 text-center">
          Don&apos;t have an account?{' '}
          <Link to="/register" className="text-orange-400 hover:text-orange-300 font-medium">
            Register
          </Link>
        </p>
      </motion.div>
    </div>
  )
}

export default Login
