import React, { createContext, useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import axios from 'axios'
import LoadingSpinner from '../../../src/components/LoadingSpinner'

export const InterviewContext = createContext()

const Interviewcontext = ({ children }) => {
  const [report, setreport] = useState(null)
  const [loading, setloading] = useState(false)
  const { id } = useParams()

  useEffect(() => {
    const fetchReport = async () => {
      try {
        setloading(true)
        const res = await axios.get(`/api/interview/report/${id}`, { withCredentials: true })
        setreport(res.data)
      } catch (err) {
        console.log(err)
        setreport(null)
      } finally {
        setloading(false)
      }
    }
    if (id) {
      fetchReport()
    }
  }, [id])

  return (
    <InterviewContext.Provider value={{ report, setreport, loading, setloading }}>
      {loading ? <LoadingSpinner fullPage label="Loading interview report..." /> : children}
    </InterviewContext.Provider>
  )
}

export default Interviewcontext
