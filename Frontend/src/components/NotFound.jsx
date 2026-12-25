import React from 'react'
import { Link } from 'react-router-dom'
import { FileQuestion } from 'lucide-react'

const NotFound = () => {
  return (
    <div className="flex-1 flex items-center justify-center px-4 py-16">
      <div className="glass rounded-2xl p-10 text-center max-w-md w-full space-y-4">
        <div className="w-14 h-14 mx-auto rounded-full bg-orange-500/15 border border-orange-500/30 flex items-center justify-center text-orange-400">
          <FileQuestion size={28} />
        </div>
        <h1 className="text-4xl font-bold text-white">404</h1>
        <p className="text-zinc-400 text-sm">
          The page you are looking for does not exist or has been moved.
        </p>
        <div className="pt-2 flex justify-center gap-3">
          <Link to="/" className="btn-primary">
            Go Home
          </Link>
          <Link to="/dashboard" className="btn-secondary">
            Dashboard
          </Link>
        </div>
      </div>
    </div>
  )
}

export default NotFound
