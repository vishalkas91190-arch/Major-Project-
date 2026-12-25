import { useContext } from 'react'
import { Navigate } from 'react-router-dom'
import { AuthContext } from '../../../services/auth.context'
import LoadingSpinner from '../../../src/components/LoadingSpinner'

const ProtectedRoute = ({ children }) => {
  const { user, loading } = useContext(AuthContext)

  if (loading) return <LoadingSpinner fullPage label="Checking session..." />
  if (!user) return <Navigate to="/login" replace />

  return children
}

export default ProtectedRoute
