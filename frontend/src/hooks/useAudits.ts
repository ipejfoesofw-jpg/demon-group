import { useState, useEffect, useCallback } from 'react'
import { api } from '@/lib/api'
import { useAuditStore } from '@/store'
import type { Audit, AuditFilters } from '@/types'

export function useAudits(filters?: AuditFilters) {
  const { audits, setAudits, addAudit, updateAudit, removeAudit, setLoading, setError } = useAuditStore()
  const [localLoading, setLocalLoading] = useState(false)

  const fetchAudits = useCallback(async () => {
    setLocalLoading(true)
    setLoading(true)
    setError(null)
    try {
      const response = await api.getAudits(filters)
      setAudits(response.data)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch audits')
    } finally {
      setLocalLoading(false)
      setLoading(false)
    }
  }, [filters, setAudits, setLoading, setError])

  const createAudit = useCallback(async (data: Partial<Audit>) => {
    setLoading(true)
    setError(null)
    try {
      const audit = await api.createAudit(data)
      addAudit(audit)
      return audit
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to create audit')
      throw err
    } finally {
      setLoading(false)
    }
  }, [addAudit, setLoading, setError])

  const startAudit = useCallback(async (id: string) => {
    setLoading(true)
    setError(null)
    try {
      const audit = await api.startAudit(id)
      updateAudit(audit)
      return audit
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to start audit')
      throw err
    } finally {
      setLoading(false)
    }
  }, [updateAudit, setLoading, setError])

  const cancelAudit = useCallback(async (id: string) => {
    setLoading(true)
    setError(null)
    try {
      await api.cancelAudit(id)
      removeAudit(id)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to cancel audit')
      throw err
    } finally {
      setLoading(false)
    }
  }, [removeAudit, setLoading, setError])

  useEffect(() => {
    fetchAudits()
  }, [fetchAudits])

  return {
    audits,
    loading: localLoading,
    error: useAuditStore.getState().error,
    fetchAudits,
    createAudit,
    startAudit,
    cancelAudit,
  }
}

export function useAudit(id: string | null) {
  const { currentAudit, setCurrentAudit, setLoading, setError } = useAuditStore()
  const [localLoading, setLocalLoading] = useState(false)

  const fetchAudit = useCallback(async () => {
    if (!id) return
    setLocalLoading(true)
    setLoading(true)
    setError(null)
    try {
      const audit = await api.getAudit(id)
      setCurrentAudit(audit)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch audit')
    } finally {
      setLocalLoading(false)
      setLoading(false)
    }
  }, [id, setCurrentAudit, setLoading, setError])

  useEffect(() => {
    fetchAudit()
  }, [fetchAudit])

  return {
    audit: currentAudit,
    loading: localLoading,
    error: useAuditStore.getState().error,
    refetch: fetchAudit,
  }
}