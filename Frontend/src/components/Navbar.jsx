import React, { useContext, useState } from 'react'
import { Link, NavLink, useNavigate } from 'react-router-dom'
import axios from 'axios'
import { Menu, X, Sparkles, LogOut, User } from 'lucide-react'
import { AuthContext } from '../../services/auth.context'

const Navbar = () => {
  const { user, setUser } = useContext(AuthContext)
  const [menuOpen, setMenuOpen] = useState(false)
  const navigate = useNavigate()

  const handleLogout = async () => {
    try {
      await axios.get('/api/auth/logout', { withCredentials: true })
    } catch {
      // ignore logout network errors and clear local state
    }
    setUser(null)
    setMenuOpen(false)
    navigate('/login')
  }

  const navLinkClass = ({ isActive }) =>
    `px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
      isActive
        ? 'bg-orange-500/15 text-orange-400 border border-orange-500/30'
        : 'text-zinc-300 hover:text-white hover:bg-white/5'
    }`

  return (
    <header className="no-print sticky top-0 z-50 border-b border-white/10 bg-zinc-950/80 backdrop-blur-md">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        <Link
          to="/"
          onClick={() => setMenuOpen(false)}
          className="flex items-center gap-2 text-lg font-bold text-white tracking-tight"
        >
          <span className="w-8 h-8 rounded-lg bg-orange-500 flex items-center justify-center text-white">
            <Sparkles size={18} />
          </span>
          <span>ResumeIQ</span>
        </Link>

        <nav className="hidden md:flex items-center gap-2">
          <NavLink to="/" end className={navLinkClass}>
            Home
          </NavLink>
          {user && (
            <>
              <NavLink to="/dashboard" className={navLinkClass}>
                Dashboard
              </NavLink>
              <NavLink to="/resumeupload" className={navLinkClass}>
                Analyse Resume
              </NavLink>
              <NavLink to="/resume-maker" className={navLinkClass}>
                AI Resume Maker
              </NavLink>
            </>
          )}
        </nav>

        <div className="hidden md:flex items-center gap-3">
          {user ? (
            <>
              <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-white/5 border border-white/10 text-sm text-zinc-200">
                <User size={15} className="text-orange-400" />
                <span>{user.username || user.email}</span>
              </div>
              <button
                type="button"
                onClick={handleLogout}
                className="btn-secondary flex items-center gap-1.5 !py-1.5 !px-3 text-sm"
              >
                <LogOut size={15} />
                Logout
              </button>
            </>
          ) : (
            <>
              <NavLink to="/login" className={navLinkClass}>
                Login
              </NavLink>
              <Link to="/register" className="btn-primary !py-2 !px-4 text-sm">
                Register
              </Link>
            </>
          )}
        </div>

        <button
          type="button"
          onClick={() => setMenuOpen((prev) => !prev)}
          className="md:hidden p-2 rounded-lg text-zinc-300 hover:text-white hover:bg-white/10"
          aria-label="Toggle menu"
        >
          {menuOpen ? <X size={22} /> : <Menu size={22} />}
        </button>
      </div>

      {menuOpen && (
        <div className="md:hidden border-t border-white/10 bg-zinc-950/95 px-4 py-4 flex flex-col gap-2">
          <NavLink to="/" end className={navLinkClass} onClick={() => setMenuOpen(false)}>
            Home
          </NavLink>
          {user ? (
            <>
              <NavLink to="/dashboard" className={navLinkClass} onClick={() => setMenuOpen(false)}>
                Dashboard
              </NavLink>
              <NavLink to="/resumeupload" className={navLinkClass} onClick={() => setMenuOpen(false)}>
                Analyse Resume
              </NavLink>
              <NavLink to="/resume-maker" className={navLinkClass} onClick={() => setMenuOpen(false)}>
                AI Resume Maker
              </NavLink>
              <div className="border-t border-white/10 pt-3 mt-2 flex items-center justify-between">
                <span className="text-sm text-zinc-300 flex items-center gap-2">
                  <User size={15} className="text-orange-400" />
                  {user.username || user.email}
                </span>
                <button
                  type="button"
                  onClick={handleLogout}
                  className="btn-danger flex items-center gap-1.5 !py-1.5 !px-3"
                >
                  <LogOut size={14} />
                  Logout
                </button>
              </div>
            </>
          ) : (
            <>
              <NavLink to="/login" className={navLinkClass} onClick={() => setMenuOpen(false)}>
                Login
              </NavLink>
              <NavLink to="/register" className={navLinkClass} onClick={() => setMenuOpen(false)}>
                Register
              </NavLink>
            </>
          )}
        </div>
      )}
    </header>
  )
}

export default Navbar
