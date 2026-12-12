import { useState, useEffect, useCallback } from 'react'
import { api } from '@/lib/api'
import { useWebSocket } from './useWebSocket'
import type { PipelineStats, Job, WebSocketMessage } from '@/types'

export function usePipeline() {
  const [stats, setStats] = useState<PipelineStats | null>(null)
  const [jobs, setJobs] = useState<Map<string, Job>>(new Map())
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const { subscribe, unsubscribe, lastMessage } = useWebSocket()

  const fetchStats = useCallback(async () => {
    try {
      const data = await api.getPipelineStats()
      setStats(data)
      setError(null)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch pipeline stats')
    }
  }, [])

  const fetchJob = useCallback(async (jobId: string) => {
    try {
      const data = await api.getJobStatus(jobId)
      setJobs((prev) => {
        const newMap = new Map(prev)
        newMap.set(jobId, data)
        return newMap
      })
      return data
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch job')
      return null
    }
  }, [])

  const submitJob = useCallback(async (mediaId: string, mediaType: string, priority = 0) => {
    try {
      const { job_id } = await api.submitJob(mediaId, mediaType, priority)
      return job_id
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to submit job')
      return null
    }
  }, [])

  const cancelJob = useCallback(async (jobId: string) => {
    try {
      await api.cancelJob(jobId)
      await fetchJob(jobId)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to cancel job')
    }
  }, [fetchJob])

  const retryJob = useCallback(async (jobId: string) => {
    try {
      const job = await api.retryJob(jobId)
      setJobs((prev) => {
        const newMap = new Map(prev)
        newMap.set(jobId, job)
        return newMap
      })
      return job
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to retry job')
      return null
    }
  }, [])

  useEffect(() => {
    fetchStats()
    const interval = setInterval(fetchStats, 5000)
    return () => clearInterval(interval)
  }, [fetchStats])

  useEffect(() => {
    subscribe('pipeline')
    subscribe('jobs')
    return () => {
      unsubscribe('pipeline')
      unsubscribe('jobs')
    }
  }, [subscribe, unsubscribe])

  useEffect(() => {
    if (!lastMessage) return

    if (lastMessage.type === 'metric_update' && lastMessage.payload?.event) {
      const event = lastMessage.payload.event
      if (event === 'job_created' || event === 'job_completed' || event === 'job_failed') {
        fetchStats()
      }
    }

    if (lastMessage.type === 'task_start' || lastMessage.type === 'task_complete' || lastMessage.type === 'task_failed') {
      const jobId = lastMessage.payload?.job_id
      if (jobId) {
        fetchJob(jobId)
      }
    }

    if (lastMessage.type === 'job_update' && lastMessage.payload?.job) {
      const job = lastMessage.payload.job as Job
      setJobs((prev) => {
        const newMap = new Map(prev)
        newMap.set(job.id, job)
        return newMap
      })
    }
  }, [lastMessage, fetchStats, fetchJob])

  const getJob = useCallback((jobId: string): Job | undefined => {
    return jobs.get(jobId)
  }, [jobs])

  const getAllJobs = useCallback((): Job[] => {
    return Array.from(jobs.values()).sort((a, b) => new Date(b.created_at || 0).getTime() - new Date(a.created_at || 0).getTime())
  }, [jobs])

  const getActiveJobs = useCallback((): Job[] => {
    return getAllJobs().filter((j) => j.status === 'active')
  }, [jobs])

  const getQueuedJobs = useCallback((): Job[] => {
    return getAllJobs().filter((j) => j.status === 'queued')
  }, [jobs])

  const getCompletedJobs = useCallback((): Job[] => {
    return getAllJobs().filter((j) => j.status === 'completed')
  }, [jobs])

  const getFailedJobs = useCallback((): Job[] => {
    return getAllJobs().filter((j) => j.status === 'failed')
  }, [jobs])

  const allJobs = getAllJobs()

  const refresh = useCallback(() => {
    fetchStats()
    allJobs.forEach(job => fetchJob(job.job_id || job.id))
  }, [fetchStats, fetchJob, allJobs])

  const pausePipeline = useCallback(async () => {
    // TODO: Implement pause pipeline API
    console.log('Pause pipeline not implemented')
  }, [])

  const resumePipeline = useCallback(async () => {
    // TODO: Implement resume pipeline API
    console.log('Resume pipeline not implemented')
  }, [])

  const pipelineStatus = stats ? (stats.active_jobs > 0 ? 'running' : 'idle') : 'unknown'

  return {
    stats,
    jobs: allJobs,
    allJobs,
    activeJobs: getActiveJobs(),
    queuedJobs: getQueuedJobs(),
    completedJobs: getCompletedJobs(),
    failedJobs: getFailedJobs(),
    loading,
    error,
    getJob,
    submitJob,
    fetchJob,
    cancelJob,
    retryJob,
    refreshStats: fetchStats,
    refresh,
    pausePipeline,
    resumePipeline,
    pipelineStatus,
  }
}