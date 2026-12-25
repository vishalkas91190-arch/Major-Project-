import React from 'react'
import { Route, Routes } from 'react-router-dom'
import Navbar from './components/Navbar'
import Login from '../routes/auth/pages/Login'
import Register from '../routes/auth/pages/Register'
import Homepage from '../routes/auth/pages/Homepage'
import ProtectedRoute from '../routes/auth/components/Protected'
import Resumeupload from '../routes/interview/pages/Resumeupload'
import Interview from '../routes/interview/pages/Interview'
import TechnicalQuestions from '../routes/interview/pages/TechnicalQuestions.jsx'
import Behavioralquestions from '../routes/interview/pages/Behavioralquestions.jsx'
import Roadmap from '../routes/interview/pages/Roadmap.jsx'
import Overview from '../routes/interview/pages/Overview.jsx'
import ResumeSuggestions from '../routes/interview/pages/ResumeSuggestions.jsx'
import Interviewcontext from '../routes/interview/pages/Interviewcontext.jsx'
import Dashboard from '../routes/interview/pages/Dashboard.jsx'
import ResumeMaker from '../routes/interview/pages/ResumeMaker.jsx'
import NotFound from './components/NotFound.jsx'

const App = () => {
  return (
    <div className="min-h-screen flex flex-col">
      <Navbar />
      <main className="flex-1 flex flex-col">
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/" element={<Homepage />} />
          <Route
            path="/resumeupload"
            element={
              <ProtectedRoute>
                <Resumeupload />
              </ProtectedRoute>
            }
          />
          <Route
            path="/dashboard"
            element={
              <ProtectedRoute>
                <Dashboard />
              </ProtectedRoute>
            }
          />
          <Route
            path="/resume-maker"
            element={
              <ProtectedRoute>
                <ResumeMaker />
              </ProtectedRoute>
            }
          />
          <Route
            path="/interview/:id"
            element={
              <ProtectedRoute>
                <Interviewcontext>
                  <Interview />
                </Interviewcontext>
              </ProtectedRoute>
            }
          >
            <Route index element={<Overview />} />
            <Route path="overview" element={<Overview />} />
            <Route path="technicalQuestions" element={<TechnicalQuestions />} />
            <Route path="behavioralQuestions" element={<Behavioralquestions />} />
            <Route path="Roadmap" element={<Roadmap />} />
            <Route path="suggestions" element={<ResumeSuggestions />} />
          </Route>
          <Route path="*" element={<NotFound />} />
        </Routes>
      </main>
    </div>
  )
}

export default App
