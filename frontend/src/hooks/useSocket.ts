import { useEffect, useRef, useCallback, useState } from 'react'
import { io, Socket } from 'socket.io-client'
import { useAuditStore } from '@/store'
import type { Audit, Vulnerability } from '@/types'

const WS_URL = process.env.NEXT_PUBLIC_WS_URL || 'ws://localhost:8000'

interface SocketEvents {
  'audit:update': (audit: Audit) => void
  'audit:progress': (data: { auditId: string; progress: number; status: Audit['status'] }) => void
  'vulnerability:found': (vuln: Vulnerability) => void
  'vulnerability:update': (vuln: Vulnerability) => void
  'audit:completed': (audit: Audit) => void
  'audit:failed': (data: { auditId: string; error: string }) => void
}

export function useSocket() {
  const socketRef = useRef<Socket | null>(null)
  const [connected, setConnected] = useState(false)
  const { updateAudit, addVulnerability, updateVulnerability } = useAuditStore()

  useEffect(() => {
    socketRef.current = io(WS_URL, {
      transports: ['websocket', 'polling'],
      autoConnect: true,
      reconnection: true,
      reconnectionAttempts: 5,
      reconnectionDelay: 1000,
    })

    const socket = socketRef.current

    socket.on('connect', () => {
      setConnected(true)
      console.log('Socket connected:', socket.id)
    })

    socket.on('disconnect', (reason) => {
      setConnected(false)
      console.log('Socket disconnected:', reason)
    })

    socket.on('connect_error', (error) => {
      console.error('Socket connection error:', error)
    })

    // Audit events
    socket.on('audit:update', (audit: Audit) => {
      updateAudit(audit)
    })

    socket.on('audit:progress', (data: { auditId: string; progress: number; status: Audit['status'] }) => {
      // This will be handled by the audit:update event
    })

    socket.on('audit:completed', (audit: Audit) => {
      updateAudit(audit)
    })

    socket.on('audit:failed', (data: { auditId: string; error: string }) => {
      console.error('Audit failed:', data)
    })

    // Vulnerability events
    socket.on('vulnerability:found', (vuln: Vulnerability) => {
      addVulnerability(vuln)
    })

    socket.on('vulnerability:update', (vuln: Vulnerability) => {
      updateVulnerability(vuln)
    })

    return () => {
      socket.disconnect()
      socketRef.current = null
    }
  }, [updateAudit, addVulnerability, updateVulnerability])

  const emit = useCallback((event: string, data: unknown) => {
    socketRef.current?.emit(event, data)
  }, [])

  const joinAudit = useCallback((auditId: string) => {
    socketRef.current?.emit('audit:join', auditId)
  }, [])

  const leaveAudit = useCallback((auditId: string) => {
    socketRef.current?.emit('audit:leave', auditId)
  }, [])

  return {
    connected,
    emit,
    joinAudit,
    leaveAudit,
    socket: socketRef.current,
  }
}