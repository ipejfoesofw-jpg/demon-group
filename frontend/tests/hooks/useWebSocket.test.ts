import { act, renderHook, waitFor } from '@testing-library/react'
import { useWebSocket } from '@/hooks/useWebSocket'
import { wsClient } from '@/lib/websocket'
import type { WebSocketMessage, ConnectionStatus } from '@/types'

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

describe('useWebSocket', () => {
  const mockToken = 'test-token'
  const mockMessage: WebSocketMessage = {
    type: 'test_message',
    topic: 'test',
    payload: { data: 'test' },
    timestamp: new Date().toISOString(),
  }

  beforeEach(() => {
    jest.clearAllMocks()
    localStorage.clear()
  })

  describe('Initial state', () => {
    it('returns initial disconnected state', () => {
      const { result } = renderHook(() => useWebSocket())
      expect(result.current.status).toEqual({
        connected: false,
        connecting: false,
        error: null,
      })
      expect(result.current.messages).toEqual([])
      expect(result.current.lastMessage).toBeNull()
    })

    it('reads token from localStorage when not provided', () => {
      localStorage.setItem('auth_token', 'localstorage-token')
      const { result } = renderHook(() => useWebSocket())
      expect(wsClient.setToken).toHaveBeenCalledWith('localstorage-token')
    })

    it('uses provided token over localStorage', () => {
      localStorage.setItem('auth_token', 'localstorage-token')
      const { result } = renderHook(() => useWebSocket('provided-token'))
      expect(wsClient.setToken).toHaveBeenCalledWith('provided-token')
    })
  })

  describe('Connection', () => {
    it('attempts to connect on mount with token', () => {
      renderHook(() => useWebSocket(mockToken))
      expect(wsClient.connect).toHaveBeenCalled()
    })

    it('subscribes to connection changes', () => {
      renderHook(() => useWebSocket(mockToken))
      expect(wsClient.onConnectionChange).toHaveBeenCalled()
    })

    it('subscribes to messages', () => {
      renderHook(() => useWebSocket(mockToken))
      expect(wsClient.onMessage).toHaveBeenCalled()
    })

    it('subscribes to errors', () => {
      renderHook(() => useWebSocket(mockToken))
      expect(wsClient.onError).toHaveBeenCalled()
    })

    it('updates status when connected', async () => {
      let connectionHandler: (connected: boolean) => void
      wsClient.onConnectionChange.mockImplementation((handler) => {
        connectionHandler = handler
        return jest.fn()
      })

      const { result } = renderHook(() => useWebSocket(mockToken))

      await act(async () => {
        connectionHandler!(true)
      })

      expect(result.current.status).toEqual({
        connected: true,
        connecting: false,
        error: null,
      })
    })

    it('updates status when disconnected', async () => {
      let connectionHandler: (connected: boolean) => void
      wsClient.onConnectionChange.mockImplementation((handler) => {
        connectionHandler = handler
        return jest.fn()
      })

      const { result } = renderHook(() => useWebSocket(mockToken))

      // First connect
      await act(async () => {
        connectionHandler!(true)
      })

      // Then disconnect
      await act(async () => {
        connectionHandler!(false)
      })

      expect(result.current.status).toEqual({
        connected: false,
        connecting: false,
        error: null,
      })
    })

    it('sets error on connection failure', async () => {
      let errorHandler: (error: Error) => void
      wsClient.onError.mockImplementation((handler) => {
        errorHandler = handler
        return jest.fn()
      })

      const { result } = renderHook(() => useWebSocket(mockToken))

      await act(async () => {
        errorHandler!(new Error('Connection failed'))
      })

      expect(result.current.status.error).toBe('Connection failed')
    })
  })

  describe('Message handling', () => {
    let messageHandler: (message: WebSocketMessage) => void

    beforeEach(() => {
      wsClient.onMessage.mockImplementation((handler) => {
        messageHandler = handler
        return jest.fn()
      })
    })

    it('receives and stores messages', async () => {
      const { result } = renderHook(() => useWebSocket(mockToken))

      await act(async () => {
        messageHandler!(mockMessage)
      })

      expect(result.current.lastMessage).toEqual(mockMessage)
      expect(result.current.messages).toContainEqual(mockMessage)
    })

    it('limits message history to maxHistory', async () => {
      const { result } = renderHook(() => useWebSocket(mockToken))

      // Send 550 messages (maxHistory is 500)
      for (let i = 0; i < 550; i++) {
        await act(async () => {
          messageHandler!({
            ...mockMessage,
            type: `message_${i}`,
            payload: { index: i },
          })
        })
      }

      expect(result.current.messages.length).toBeLessThanOrEqual(500)
    })

    it('clears history with clearHistory', async () => {
      const { result } = renderHook(() => useWebSocket(mockToken))

      await act(async () => {
        messageHandler!(mockMessage)
      })

      expect(result.current.messages.length).toBe(1)

      act(() => {
        result.current.clearHistory()
      })

      expect(result.current.messages).toEqual([])
    })
  })

  describe('send', () => {
    it('sends message through wsClient', () => {
      const { result } = renderHook(() => useWebSocket(mockToken))

      act(() => {
        result.current.send(mockMessage)
      })

      expect(wsClient.send).toHaveBeenCalledWith(mockMessage)
    })
  })

  describe('Subscription methods', () => {
    it('subscribes to topic', () => {
      const { result } = renderHook(() => useWebSocket(mockToken))

      act(() => {
        result.current.subscribe('test-topic')
      })

      expect(wsClient.subscribe).toHaveBeenCalledWith('test-topic')
    })

    it('unsubscribes from topic', () => {
      const { result } = renderHook(() => useWebSocket(mockToken))

      act(() => {
        result.current.unsubscribe('test-topic')
      })

      expect(wsClient.unsubscribe).toHaveBeenCalledWith('test-topic')
    })

    it('subscribes to agent', () => {
      const { result } = renderHook(() => useWebSocket(mockToken))

      act(() => {
        result.current.subscribeAgent('agent-123')
      })

      expect(wsClient.subscribeAgent).toHaveBeenCalledWith('agent-123')
    })

    it('unsubscribes from agent', () => {
      const { result } = renderHook(() => useWebSocket(mockToken))

      act(() => {
        result.current.unsubscribeAgent('agent-123')
      })

      expect(wsClient.unsubscribeAgent).toHaveBeenCalledWith('agent-123')
    })
  })

  describe('History and commands', () => {
    it('requests history with default params', () => {
      const { result } = renderHook(() => useWebSocket(mockToken))

      act(() => {
        result.current.requestHistory()
      })

      expect(wsClient.requestHistory).toHaveBeenCalledWith(100, undefined, undefined)
    })

    it('requests history with custom params', () => {
      const { result } = renderHook(() => useWebSocket(mockToken))

      act(() => {
        result.current.requestHistory(50, 'boardroom', 'agent-1')
      })

      expect(wsClient.requestHistory).toHaveBeenCalledWith(50, 'boardroom', 'agent-1')
    })

    it('sends agent command', () => {
      const { result } = renderHook(() => useWebSocket(mockToken))

      act(() => {
        result.current.sendAgentCommand('agent-1', 'analyze', { target: 'test' })
      })

      expect(wsClient.sendAgentCommand).toHaveBeenCalledWith('agent-1', 'analyze', { target: 'test' })
    })
  })

  describe('Connect/Disconnect helpers', () => {
    it('connect calls wsClient.connect', () => {
      const { result } = renderHook(() => useWebSocket(mockToken))

      act(() => {
        result.current.connect()
      })

      expect(wsClient.connect).toHaveBeenCalled()
    })

    it('disconnect calls wsClient.disconnect', () => {
      const { result } = renderHook(() => useWebSocket(mockToken))

      act(() => {
        result.current.disconnect()
      })

      expect(wsClient.disconnect).toHaveBeenCalled()
    })
  })

  describe('Token changes', () => {
    it('reconnects when token changes', () => {
      const { result, rerender } = renderHook(
        ({ token }: { token?: string }) => useWebSocket(token),
        { initialProps: { token: 'token1' } }
      )

      expect(wsClient.connect).toHaveBeenCalledTimes(1)

      rerender({ token: 'token2' })

      expect(wsClient.setToken).toHaveBeenCalledWith('token2')
      expect(wsClient.connect).toHaveBeenCalledTimes(2)
    })

    it('cleans up subscriptions on unmount', () => {
      const unsubscribeConnection = jest.fn()
      const unsubscribeMessage = jest.fn()
      const unsubscribeError = jest.fn()

      wsClient.onConnectionChange.mockReturnValue(unsubscribeConnection)
      wsClient.onMessage.mockReturnValue(unsubscribeMessage)
      wsClient.onError.mockReturnValue(unsubscribeError)

      const { unmount } = renderHook(() => useWebSocket(mockToken))

      unmount()

      expect(unsubscribeConnection).toHaveBeenCalled()
      expect(unsubscribeMessage).toHaveBeenCalled()
      expect(unsubscribeError).toHaveBeenCalled()
    })
  })

  describe('useMessageType', () => {
    it('filters messages by type', async () => {
      let messageHandler: (message: WebSocketMessage) => void
      wsClient.onMessage.mockImplementation((handler) => {
        messageHandler = handler
        return jest.fn()
      })

      const { result } = renderHook(() => useWebSocket(mockToken))

      // Send messages of different types
      await act(async () => {
        messageHandler!({ type: 'agent_status', topic: 'agents', payload: { status: 'working' }, timestamp: new Date().toISOString() })
        messageHandler!({ type: 'job_update', topic: 'pipeline', payload: { jobId: '1' }, timestamp: new Date().toISOString() })
        messageHandler!({ type: 'agent_status', topic: 'agents', payload: { status: 'idle' }, timestamp: new Date().toISOString() })
      })

      // Test filtering - we need to use the hook directly
      // Since useMessageType is exported, we can test it
      const { result: typeResult } = renderHook(() => {
        const { messages } = useWebSocket(mockToken)
        return messages.filter((m) => m.type === 'agent_status')
      })

      expect(typeResult.current).toHaveLength(2)
      expect(typeResult.current.every((m) => m.type === 'agent_status')).toBe(true)
    })
  })
})