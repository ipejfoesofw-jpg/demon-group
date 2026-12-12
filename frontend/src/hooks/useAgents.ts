import { useState, useEffect, useCallback } from 'react'
import { api } from '@/lib/api'
import { wsClient } from '@/lib/websocket'
import { useWebSocket } from './useWebSocket'
import type { Agent, WebSocketMessage } from '@/types'

export function useAgents() {
  const [agents, setAgents] = useState<Map<string, Agent>>(new Map())
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const { subscribe, unsubscribe, lastMessage } = useWebSocket()

  // Fetch initial agents
  const fetchAgents = useCallback(async () => {
    try {
      setLoading(true)
      const data = await api.getRuntimeAgents()
      const agentMap = new Map<string, Agent>()
      data.forEach((agent: Agent) => agentMap.set(agent.id, agent))
      setAgents(agentMap)
      setError(null)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch agents')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    fetchAgents()
  }, [fetchAgents])

  // Subscribe to agent updates
  useEffect(() => {
    subscribe('agents')
    subscribe('system')

    // Subscribe to all known agents for real-time updates
    agents.forEach((_, agentId) => {
      subscribeAgent(agentId)
    })

    return () => {
      unsubscribe('agents')
      unsubscribe('system')
      agents.forEach((_, agentId) => {
        unsubscribeAgent(agentId)
      })
    }
  }, [agents, subscribe, unsubscribe])

  // Handle incoming agent messages
  useEffect(() => {
    if (!lastMessage) return

    if (lastMessage.type === 'agent_status' || lastMessage.type === 'metric_update') {
      const agentId = lastMessage.agent_id || lastMessage.from
      if (agentId && agents.has(agentId)) {
        setAgents((prev) => {
          const newMap = new Map(prev)
          const agent = newMap.get(agentId)!
          newMap.set(agentId, {
            ...agent,
            status: lastMessage.payload.status || agent.status,
            metrics: { ...agent.metrics, ...lastMessage.payload },
            current_task: lastMessage.payload.current_task || agent.current_task,
          })
          return newMap
        })
      }
    }

    if (lastMessage.type === 'init' && lastMessage.payload?.agents) {
      const agentMap = new Map<string, Agent>()
      lastMessage.payload.agents.forEach((agent: Agent) => agentMap.set(agent.id, agent))
      setAgents(agentMap)
    }
  }, [lastMessage, agents])

  const subscribeAgent = useCallback((agentId: string) => {
    wsClient.subscribeAgent(agentId)
  }, [])

  const unsubscribeAgent = useCallback((agentId: string) => {
    wsClient.unsubscribeAgent(agentId)
  }, [])

  const getAgent = useCallback((agentId: string): Agent | undefined => {
    return agents.get(agentId)
  }, [agents])

  const getAgentsByDepartment = useCallback((department: string): Agent[] => {
    return Array.from(agents.values()).filter((a) => a.department === department)
  }, [agents])

  const getAllAgents = useCallback((): Agent[] => {
    return Array.from(agents.values())
  }, [agents])

  const sendCommand = useCallback(async (agentId: string, command: string, payload?: Record<string, any>) => {
    try {
      await api.sendAgentCommand(agentId, command, payload)
    } catch (err) {
      console.error('Failed to send command:', err)
    }
  }, [])

  return {
    agents: getAllAgents(),
    agentsMap: agents,
    loading,
    error,
    getAgent,
    getAgentsByDepartment,
    sendCommand,
    refresh: fetchAgents,
  }
}

export function useAgent(agentId: string) {
  const { agentsMap, getAgent, sendCommand, loading, error, refresh } = useAgents()
  const agent = getAgent(agentId)

  return {
    agent,
    loading,
    error,
    sendCommand: (command: string, payload?: Record<string, any>) => sendCommand(agentId, command, payload),
    refresh,
  }
}