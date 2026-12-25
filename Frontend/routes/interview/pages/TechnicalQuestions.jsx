import React from 'react'
import { useContext } from 'react'
import { InterviewContext } from './Interviewcontext.jsx'

import LoadingSpinner from '../../../src/components/LoadingSpinner'
import EmptyState from '../../../src/components/EmptyState'

const TechnicalQuestions = () => {

  const { report, loading } = useContext(InterviewContext)

  if (loading) {
    return <LoadingSpinner label="Loading technical questions..." />
  }

  if (!report) {
    return <EmptyState title="Report not found" actionLabel="Back to Dashboard" actionTo="/dashboard" />
  }

  return (
    <div className='flex flex-col gap-5'>

      <h1 className='text-2xl font-bold border-b-2 border-amber-50 p-2 mb-6'>
        Technical Questions
      </h1>

      {report.technicalquestions.map((q, index) => (

        <details
          key={index}
          className='glass p-4 rounded-2xl w-full'
        >

          <summary className='cursor-pointer font-semibold text-lg'>
            {q.question}
          </summary>

          <div className='mt-4 flex flex-col gap-3'>

            <div>
              <p className='text-orange-400 font-semibold'>
                Intention
              </p>

              <p className='text-gray-300'>
                {q.intention}
              </p>
            </div>

            <div>
              <p className='text-orange-400 font-semibold'>
                Answer
              </p>

              <p className='text-gray-300'>
                {q.answer}
              </p>
            </div>

          </div>

        </details>

      ))}

    </div>
  )
}

export default TechnicalQuestions