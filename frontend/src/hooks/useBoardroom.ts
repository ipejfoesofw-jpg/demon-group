'use client'

import { useState, useCallback, useEffect } from 'react'
import { useWebSocket } from './useWebSocket'

export interface BoardroomSession {
  id: string
  topic: string
  status: 'active' | 'ended' | 'pending'
  created_at: string
  participants: BoardroomParticipant[]
  messages: BoardroomMessage[]
}

export interface BoardroomParticipant {
  id: string
  name: string
  role: string
  avatar?: string
  is_agent: boolean
}

export interface BoardroomMessage {
  id: string
  session_id: string
  user_id?: string
  agent_id?: string
  user_name?: string
  agent_name?: string
  agent_emoji?: string
  content: string
  timestamp: string
  is_self: boolean
}

export interface BoardroomAgent {
  id: string
  name: string
  role: string
  department: string
  status: 'idle' | 'working' | 'offline'
  capabilities: string[]
  color: string
  emoji: string
}

export function useBoardroom() {
  const [sessions, setSessions] = useState<BoardroomSession[]>([])
  const [activeSession, setActiveSession] = useState<BoardroomSession | null>(null)
  const [agents, setAgents] = useState<BoardroomAgent[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const { send: wsSend, subscribe, unsubscribe, lastMessage } = useWebSocket()

  useEffect(() => {
    subscribe('boardroom')
    subscribe('agents')
    return () => {
      unsubscribe('boardroom')
      unsubscribe('agents')
    }
  }, [subscribe, unsubscribe])

  useEffect(() => {
    if (!lastMessage) return

    switch (lastMessage.topic) {
      case 'boardroom':
        handleBoardroomMessage(lastMessage.payload)
        break
      case 'agents':
        handleAgentsMessage(lastMessage.payload)
        break
    }
  }, [lastMessage])

  const handleBoardroomMessage = useCallback((payload: any) => {
    switch (payload.type) {
      case 'session_created':
        setSessions(prev => [payload.session, ...prev])
        break
      case 'session_ended':
        setSessions(prev => prev.map(s => s.id === payload.session_id ? { ...s, status: 'ended' } : s))
        if (activeSession?.id === payload.session_id) {
          setActiveSession(null)
        }
        break
      case 'session_updated':
        setSessions(prev => prev.map(s => s.id === payload.session.id ? payload.session : s))
        if (activeSession?.id === payload.session.id) {
          setActiveSession(payload.session)
        }
        break
      case 'message_received':
        if (activeSession) {
          setActiveSession(prev => prev ? {
            ...prev,
            messages: [...(prev.messages || []), payload.message]
          } : null)
        }
        break
      case 'joined_session':
        setActiveSession(payload.session)
        break
      case 'left_session':
        setActiveSession(null)
        break
    }
  }, [activeSession])

  const handleAgentsMessage = useCallback((payload: any) => {
    if (payload.type === 'agents_list') {
      setAgents(payload.agents)
    } else if (payload.type === 'agent_status') {
      setAgents(prev => prev.map(a => a.id === payload.agent_id ? { ...a, status: payload.status } : a))
    }
  }, [])

  const createSession = useCallback(async (topic: string) => {
    setLoading(true)
    setError(null)
    try {
      wsSend({ type: 'create_session', topic: 'boardroom', payload: { topic } })
    } catch (err) {
      setError('Failed to create session')
    } finally {
      setLoading(false)
    }
  }, [wsSend])

  const joinSession = useCallback(async (sessionId: string) => {
    setLoading(true)
    setError(null)
    try {
      wsSend({ type: 'join_session', topic: 'boardroom', payload: { session_id: sessionId } })
    } catch (err) {
      setError('Failed to join session')
    } finally {
      setLoading(false)
    }
  }, [wsSend])

  const leaveSession = useCallback(async () => {
    if (!activeSession) return
    setLoading(true)
    try {
      wsSend({ type: 'leave_session', topic: 'boardroom', payload: { session_id: activeSession.id } })
      setActiveSession(null)
    } catch (err) {
      setError('Failed to leave session')
    } finally {
      setLoading(false)
    }
  }, [activeSession, wsSend])

  const sendMessage = useCallback(async (sessionId: string, content: string) => {
    try {
      wsSend({ type: 'send_message', topic: 'boardroom', payload: { session_id: sessionId, content } })
    } catch (err) {
      setError('Failed to send message')
    }
  }, [wsSend])

  const startDeliberation = useCallback(async (sessionId: string, topic: string) => {
    try {
      wsSend({ type: 'start_deliberation', topic: 'boardroom', payload: { session_id: sessionId, topic } })
    } catch (err) {
      setError('Failed to start deliberation')
    }
  }, [wsSend])

  const endDeliberation = useCallback(async (sessionId: string) => {
    try {
      wsSend({ type: 'end_deliberation', topic: 'boardroom', payload: { session_id: sessionId } })
    } catch (err) {
      setError('Failed to end deliberation')
    }
  }, [wsSend])

  const vote = useCallback(async (sessionId: string, proposalId: string, vote: 'yes' | 'no' | 'abstain') => {
    try {
      wsSend({ type: 'vote', topic: 'boardroom', payload: { session_id: sessionId, proposal_id: proposalId, vote } })
    } catch (err) {
      setError('Failed to vote')
    }
  }, [wsSend])

  const getSession = useCallback(async (sessionId: string) => {
    try {
      wsSend({ type: 'get_session', topic: 'boardroom', payload: { session_id: sessionId } })
    } catch (err) {
      setError('Failed to get session')
    }
  }, [wsSend])

  useEffect(() => {
    wsSend({ type: 'list_sessions', topic: 'boardroom', payload: {} })
    wsSend({ type: 'list_agents', topic: 'agents', payload: {} })
  }, [wsSend])

  return {
    sessions,
    activeSession,
    agents,
    loading,
    error,
    createSession,
    joinSession,
    leaveSession,
    sendMessage,
    startDeliberation,
    endDeliberation,
    vote,
    getSession,
  }
}