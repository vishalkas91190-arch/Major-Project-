import React from 'react'
import { LineSpinner } from 'ldrs/react'
import 'ldrs/react/LineSpinner.css'

const LoadingSpinner = ({ label = 'Loading...', fullPage = false }) => {
  return (
    <div
      className={`flex flex-col items-center justify-center gap-3 text-zinc-300 ${
        fullPage ? 'min-h-[60vh] w-full' : 'py-12 w-full'
      }`}
    >
      <LineSpinner size="36" stroke="3" speed="1" color="#f97316" />
      {label && <p className="text-sm text-zinc-400">{label}</p>}
    </div>
  )
}

export default LoadingSpinner
