import { useState, useEffect, useCallback, useRef } from 'react'
import { wsClient } from '@/lib/websocket'
import type { WebSocketMessage, ConnectionStatus } from '@/types'

export function useWebSocket(token?: string) {
  const [status, setStatus] = useState<ConnectionStatus>({
    connected: false,
    connecting: false,
    error: null,
  })
  const [messages, setMessages] = useState<WebSocketMessage[]>([])
  const [lastMessage, setLastMessage] = useState<WebSocketMessage | null>(null)
  const messageHistoryRef = useRef<WebSocketMessage[]>([])
  const maxHistory = 500

  // Auto-read token from localStorage if not provided
  const effectiveToken = token || (typeof window !== 'undefined' ? localStorage.getItem('auth_token') : null)

  useEffect(() => {
    if (effectiveToken) {
      wsClient.setToken(effectiveToken)
    }

    const unsubscribeConnection = wsClient.onConnectionChange((connected) => {
      setStatus((prev) => ({ ...prev, connected, connecting: false }))
    })

    const unsubscribeMessage = wsClient.onMessage((message) => {
      setLastMessage(message)
      setMessages((prev) => {
        const newMessages = [message, ...prev].slice(0, maxHistory)
        messageHistoryRef.current = newMessages
        return newMessages
      })
    })

    const unsubscribeError = wsClient.onError((error) => {
      setStatus((prev) => ({ ...prev, error: error.message }))
    })

    wsClient.connect().catch((error) => {
      setStatus((prev) => ({ ...prev, connecting: false, error: error.message }))
    })

    return () => {
      unsubscribeConnection()
      unsubscribeMessage()
      unsubscribeError()
    }
  }, [effectiveToken])

  const send = useCallback((message: WebSocketMessage) => {
    wsClient.send(message)
  }, [])

  const subscribe = useCallback((topic: string) => {
    wsClient.subscribe(topic)
  }, [])

  const unsubscribe = useCallback((topic: string) => {
    wsClient.unsubscribe(topic)
  }, [])

  const subscribeAgent = useCallback((agentId: string) => {
    wsClient.subscribeAgent(agentId)
  }, [])

  const unsubscribeAgent = useCallback((agentId: string) => {
    wsClient.unsubscribeAgent(agentId)
  }, [])

  const requestHistory = useCallback((limit = 100, topic?: string, agentId?: string) => {
    wsClient.requestHistory(limit, topic, agentId)
  }, [])

  const sendAgentCommand = useCallback((agentId: string, command: string, payload?: Record<string, any>) => {
    wsClient.sendAgentCommand(agentId, command, payload)
  }, [])

  const clearHistory = useCallback(() => {
    setMessages([])
    messageHistoryRef.current = []
  }, [])

  return {
    status,
    messages,
    lastMessage,
    send,
    subscribe,
    unsubscribe,
    subscribeAgent,
    unsubscribeAgent,
    requestHistory,
    sendAgentCommand,
    clearHistory,
    connect: () => wsClient.connect(),
    disconnect: () => wsClient.disconnect(),
  }
}

export function useMessageType<T = WebSocketMessage>(messageType: string) {
  const { messages } = useWebSocket()
  return messages.filter((m) => m.type === messageType) as T[]
}
