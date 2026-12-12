import { act, renderHook, waitFor } from '@testing-library/react'
import { useBoardroom } from '@/hooks/useBoardroom'
import { wsClient } from '@/lib/websocket'
import type { BoardroomSession, BoardroomAgent, BoardroomMessage } from '@/hooks/useBoardroom'
import type { WebSocketMessage } from '@/types'

// Mock WebSocket client
jest.mock('@/lib/websocket', () => ({
  wsClient: {
    setToken: jest.fn(),
    connect: jest.fn().mockResolvedValue(undefined),
    disconnect: jest.fn(),
    send: jest.fn(),
    subscribe: jest.fn(),
    unsubscribe: jest.fn(),
    subscribeAgent: jest.fn(),
    unsubscribeAgent: jest.fn(),
    requestHistory: jest.fn(),
    sendAgentCommand: jest.fn(),
    onConnectionChange: jest.fn((handler) => {
      handler(true)
      return jest.fn()
    }),
    onMessage: jest.fn((handler) => {
      return jest.fn()
    }),
    onError: jest.fn((handler) => {
      return jest.fn()
    }),
  },
}))

describe('useBoardroom', () => {
  const mockToken = 'test-token'
  let messageHandler: (message: WebSocketMessage) => void

  const mockSession: BoardroomSession = {
    id: 'session-1',
    topic: 'Strategic Planning',
    status: 'active',
    created_at: new Date().toISOString(),
    participants: [
      { id: 'user-1', name: 'John Doe', role: 'CEO', is_agent: false },
      { id: 'agent-1', name: 'Strategist', role: 'Strategy', is_agent: true, emoji: '🎯' },
    ],
    messages: [
      { id: 'msg-1', session_id: 'session-1', user_id: 'user-1', user_name: 'John', content: 'Hello', timestamp: new Date().toISOString(), is_self: false },
    ],
  }

  const mockAgents: BoardroomAgent[] = [
    { id: 'agent-1', name: 'Strategist', role: 'Strategy Lead', department: 'Strategy', status: 'idle', capabilities: ['planning', 'analysis'], color: 'bg-blue-500', emoji: '🎯' },
    { id: 'agent-2', name: 'Analyst', role: 'Data Analyst', department: 'Analytics', status: 'working', capabilities: ['data', 'visualization'], color: 'bg-green-500', emoji: '📊' },
  ]

  beforeEach(() => {
    jest.clearAllMocks()
    localStorage.clear()

    // Setup message handler capture
    wsClient.onMessage.mockImplementation((handler) => {
      messageHandler = handler
      return jest.fn()
    })
  })

  describe('Initial state', () => {
    it('returns initial empty state', () => {
      const { result } = renderHook(() => useBoardroom())
      expect(result.current.sessions).toEqual([])
      expect(result.current.activeSession).toBeNull()
      expect(result.current.agents).toEqual([])
      expect(result.current.loading).toBe(false)
      expect(result.current.error).toBeNull()
    })

    it('subscribes to boardroom and agents topics on mount', () => {
      renderHook(() => useBoardroom())
      expect(wsClient.subscribe).toHaveBeenCalledWith('boardroom')
      expect(wsClient.subscribe).toHaveBeenCalledWith('agents')
    })

    it('requests initial sessions and agents list', () => {
      renderHook(() => useBoardroom())
      expect(wsClient.send).toHaveBeenCalledWith({ type: 'list_sessions', topic: 'boardroom', payload: {} })
      expect(wsClient.send).toHaveBeenCalledWith({ type: 'list_agents', topic: 'agents', payload: {} })
    })
  })

  describe('Session handling', () => {
    const handleBoardroomMessage = (payload: any) => {
      messageHandler!({
        type: 'boardroom',
        topic: 'boardroom',
        payload,
        timestamp: new Date().toISOString(),
      })
    }

    it('handles session_created message', async () => {
      const { result } = renderHook(() => useBoardroom())

      await act(async () => {
        handleBoardroomMessage({ type: 'session_created', session: mockSession })
      })

      expect(result.current.sessions).toContainEqual(mockSession)
    })

    it('handles session_ended message', async () => {
      const { result } = renderHook(() => useBoardroom())

      // First add a session
      await act(async () => {
        handleBoardroomMessage({ type: 'session_created', session: mockSession })
      })

      // Then end it
      await act(async () => {
        handleBoardroomMessage({ type: 'session_ended', session_id: 'session-1' })
      })

      expect(result.current.sessions[0].status).toBe('ended')
    })

    it('clears activeSession when active session ends', async () => {
      const { result } = renderHook(() => useBoardroom())

      await act(async () => {
        handleBoardroomMessage({ type: 'session_created', session: mockSession })
        handleBoardroomMessage({ type: 'joined_session', session: mockSession })
      })

      expect(result.current.activeSession).toEqual(mockSession)

      await act(async () => {
        handleBoardroomMessage({ type: 'session_ended', session_id: 'session-1' })
      })

      expect(result.current.activeSession).toBeNull()
    })

    it('handles session_updated message', async () => {
      const { result } = renderHook(() => useBoardroom())

      await act(async () => {
        handleBoardroomMessage({ type: 'session_created', session: mockSession })
      })

      const updatedSession = { ...mockSession, topic: 'Updated Topic' }
      await act(async () => {
        handleBoardroomMessage({ type: 'session_updated', session: updatedSession })
      })

      expect(result.current.sessions[0].topic).toBe('Updated Topic')
    })

    it('updates activeSession when it receives update', async () => {
      const { result } = renderHook(() => useBoardroom())

      await act(async () => {
        handleBoardroomMessage({ type: 'session_created', session: mockSession })
        handleBoardroomMessage({ type: 'joined_session', session: mockSession })
      })

      const updatedSession = { ...mockSession, topic: 'Updated Topic' }
      await act(async () => {
        handleBoardroomMessage({ type: 'session_updated', session: updatedSession })
      })

      expect(result.current.activeSession?.topic).toBe('Updated Topic')
    })

    it('handles message_received when in active session', async () => {
      const { result } = renderHook(() => useBoardroom())

      await act(async () => {
        handleBoardroomMessage({ type: 'session_created', session: mockSession })
        handleBoardroomMessage({ type: 'joined_session', session: mockSession })
      })

      const newMessage: BoardroomMessage = {
        id: 'msg-2',
        session_id: 'session-1',
        agent_id: 'agent-1',
        agent_name: 'Strategist',
        agent_emoji: '🎯',
        content: 'New message',
        timestamp: new Date().toISOString(),
        is_self: false,
      }

      await act(async () => {
        handleBoardroomMessage({ type: 'message_received', message: newMessage })
      })

      expect(result.current.activeSession?.messages).toContainEqual(newMessage)
    })

    it('handles joined_session message', async () => {
      const { result } = renderHook(() => useBoardroom())

      await act(async () => {
        handleBoardroomMessage({ type: 'joined_session', session: mockSession })
      })

      expect(result.current.activeSession).toEqual(mockSession)
    })

    it('handles left_session message', async () => {
      const { result } = renderHook(() => useBoardroom())

      await act(async () => {
        handleBoardroomMessage({ type: 'joined_session', session: mockSession })
      })

      expect(result.current.activeSession).toEqual(mockSession)

      await act(async () => {
        handleBoardroomMessage({ type: 'left_session' })
      })

      expect(result.current.activeSession).toBeNull()
    })
  })

  describe('Agent handling', () => {
    const handleAgentsMessage = (payload: any) => {
      messageHandler!({
        type: 'agents',
        topic: 'agents',
        payload,
        timestamp: new Date().toISOString(),
      })
    }

    it('handles agents_list message', async () => {
      const { result } = renderHook(() => useBoardroom())

      await act(async () => {
        handleAgentsMessage({ type: 'agents_list', agents: mockAgents })
      })

      expect(result.current.agents).toEqual(mockAgents)
    })

    it('handles agent_status message', async () => {
      const { result } = renderHook(() => useBoardroom())

      await act(async () => {
        handleAgentsMessage({ type: 'agents_list', agents: mockAgents })
      })

      await act(async () => {
        handleAgentsMessage({ type: 'agent_status', agent_id: 'agent-1', status: 'working' })
      })

      expect(result.current.agents[0].status).toBe('working')
    })
  })

  describe('Actions', () => {
    it('createSession sends create_session message', async () => {
      const { result } = renderHook(() => useBoardroom())

      await act(async () => {
        await result.current.createSession('New Topic')
      })

      expect(wsClient.send).toHaveBeenCalledWith({
        type: 'create_session',
        topic: 'boardroom',
        payload: { topic: 'New Topic' },
      })
      expect(result.current.loading).toBe(false)
    })

    it('createSession sets loading and error on failure', async () => {
      wsClient.send.mockRejectedValueOnce(new Error('Failed'))
      const { result } = renderHook(() => useBoardroom())

      await act(async () => {
        await result.current.createSession('New Topic')
      })

      expect(result.current.error).toBe('Failed to create session')
      expect(result.current.loading).toBe(false)
    })

    it('joinSession sends join_session message', async () => {
      const { result } = renderHook(() => useBoardroom())

      await act(async () => {
        await result.current.joinSession('session-1')
      })

      expect(wsClient.send).toHaveBeenCalledWith({
        type: 'join_session',
        topic: 'boardroom',
        payload: { session_id: 'session-1' },
      })
    })

    it('leaveSession sends leave_session and clears activeSession', async () => {
      const { result } = renderHook(() => useBoardroom())

      // First set active session via message
      await act(async () => {
        messageHandler!({
          type: 'boardroom',
          topic: 'boardroom',
          payload: { type: 'joined_session', session: mockSession },
          timestamp: new Date().toISOString(),
        })
      })

      await act(async () => {
        await result.current.leaveSession()
      })

      expect(wsClient.send).toHaveBeenCalledWith({
        type: 'leave_session',
        topic: 'boardroom',
        payload: { session_id: 'session-1' },
      })
      expect(result.current.activeSession).toBeNull()
    })

    it('sendMessage sends send_message', async () => {
      const { result } = renderHook(() => useBoardroom())

      // Set active session
      await act(async () => {
        messageHandler!({
          type: 'boardroom',
          topic: 'boardroom',
          payload: { type: 'joined_session', session: mockSession },
          timestamp: new Date().toISOString(),
        })
      })

      await act(async () => {
        await result.current.sendMessage('session-1', 'Hello boardroom')
      })

      expect(wsClient.send).toHaveBeenCalledWith({
        type: 'send_message',
        topic: 'boardroom',
        payload: { session_id: 'session-1', content: 'Hello boardroom' },
      })
    })

    it('startDeliberation sends start_deliberation', async () => {
      const { result } = renderHook(() => useBoardroom())

      await act(async () => {
        await result.current.startDeliberation('session-1', 'Q4 Planning')
      })

      expect(wsClient.send).toHaveBeenCalledWith({
        type: 'start_deliberation',
        topic: 'boardroom',
        payload: { session_id: 'session-1', topic: 'Q4 Planning' },
      })
    })

    it('endDeliberation sends end_deliberation', async () => {
      const { result } = renderHook(() => useBoardroom())

      await act(async () => {
        await result.current.endDeliberation('session-1')
      })

      expect(wsClient.send).toHaveBeenCalledWith({
        type: 'end_deliberation',
        topic: 'boardroom',
        payload: { session_id: 'session-1' },
      })
    })

    it('vote sends vote message', async () => {
      const { result } = renderHook(() => useBoardroom())

      await act(async () => {
        await result.current.vote('session-1', 'proposal-1', 'yes')
      })

      expect(wsClient.send).toHaveBeenCalledWith({
        type: 'vote',
        topic: 'boardroom',
        payload: { session_id: 'session-1', proposal_id: 'proposal-1', vote: 'yes' },
      })
    })

    it('getSession sends get_session', async () => {
      const { result } = renderHook(() => useBoardroom())

      await act(async () => {
        await result.current.getSession('session-1')
      })

      expect(wsClient.send).toHaveBeenCalledWith({
        type: 'get_session',
        topic: 'boardroom',
        payload: { session_id: 'session-1' },
      })
    })
  })

  describe('Cleanup', () => {
    it('unsubscribes on unmount', () => {
      const unsubscribeBoardroom = jest.fn()
      const unsubscribeAgents = jest.fn()
      wsClient.unsubscribe
        .mockReturnValueOnce(unsubscribeBoardroom)
        .mockReturnValueOnce(unsubscribeAgents)

      const { unmount } = renderHook(() => useBoardroom())

      unmount()

      expect(wsClient.unsubscribe).toHaveBeenCalledWith('boardroom')
      expect(wsClient.unsubscribe).toHaveBeenCalledWith('agents')
    })
  })
})