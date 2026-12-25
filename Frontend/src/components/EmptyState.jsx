import React from 'react'
import { Link } from 'react-router-dom'
import { Inbox } from 'lucide-react'

const EmptyState = ({
  icon: Icon = Inbox,
  title = 'Nothing here yet',
  description = '',
  actionLabel,
  actionTo,
  onAction,
}) => {
  return (
    <div className="glass rounded-2xl p-10 text-center flex flex-col items-center justify-center gap-3 max-w-md mx-auto my-8">
      <div className="w-12 h-12 rounded-full bg-orange-500/15 border border-orange-500/30 flex items-center justify-center text-orange-400">
        <Icon size={22} />
      </div>
      <h3 className="text-lg font-semibold text-zinc-100">{title}</h3>
      {description && <p className="text-sm text-zinc-400">{description}</p>}
      {actionLabel && actionTo && (
        <Link to={actionTo} className="btn-primary mt-2 inline-block">
          {actionLabel}
        </Link>
      )}
      {actionLabel && onAction && !actionTo && (
        <button type="button" onClick={onAction} className="btn-primary mt-2">
          {actionLabel}
        </button>
      )}
    </div>
  )
}

export default EmptyState
