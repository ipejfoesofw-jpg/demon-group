import { useMemo } from 'react'
import type { Agent } from '@/types'

interface AgentPosition {
  id: string
  x: number
  y: number
  z: number
}

// Role-based positioning for consistent layout (fallback)
const rolePositions: Record<string, { x: number; y: number; z: number }> = {
  chief: { x: 0, y: 20, z: 0 },
  ensemble_detector: { x: -25, y: 10, z: 5 },
  c2pa_verifier: { x: 25, y: 10, z: 5 },
  evidence_chain: { x: 0, y: -10, z: 10 },
  attestor: { x: 0, y: -25, z: 0 },
  redteam: { x: 30, y: -5, z: -5 },
}

const connections = [
  { from: 'chief', to: 'c2pa_verifier' },
  { from: 'chief', to: 'ensemble_detector' },
  { from: 'chief', to: 'evidence_chain' },
  { from: 'chief', to: 'redteam' },
  { from: 'ensemble_detector', to: 'evidence_chain' },
  { from: 'c2pa_verifier', to: 'evidence_chain' },
  { from: 'evidence_chain', to: 'attestor' },
  { from: 'redteam', to: 'ensemble_detector' },
]

// Map 0-100% to 3D coordinate space
const MAP_MIN = -40
const MAP_MAX = 40
const MAP_RANGE = MAP_MAX - MAP_MIN

function mapPercentToCoordinate(percent: number): number {
  return MAP_MIN + (percent / 100) * MAP_RANGE
}

export function useAgentPositions(agents: Agent[]): { positions: Map<string, AgentPosition>; connections: typeof connections } {
  const positions = useMemo(() => {
    const map = new Map<string, AgentPosition>()
    agents.forEach((agent, index) => {
      let x: number, y: number, z: number

      // Use agent x/y (0-100%) if available, mapping to 3D coordinates
      if (typeof agent.x === 'number' && typeof agent.y === 'number') {
        x = mapPercentToCoordinate(agent.x)
        y = mapPercentToCoordinate(agent.y)
        z = (agent as any).z ?? 0 // Optional z coordinate
      } else {
        // Fallback to role-based position
        const rolePos = rolePositions[agent.role] || rolePositions[agent.id] || null

        if (rolePos) {
          x = rolePos.x
          y = rolePos.y
          z = rolePos.z
        } else {
          // Distribute unknown agents in a circle around the center
          const angle = (index / Math.max(1, agents.length)) * Math.PI * 2
          const radius = 35
          x = Math.cos(angle) * radius
          y = Math.sin(angle) * radius
          z = (Math.random() - 0.5) * 5
        }
      }

      map.set(agent.id, { id: agent.id, x, y, z })
    })
    return map
  }, [agents])

  return { positions, connections }
}

export function getAgentPosition(agent: Agent): AgentPosition {
  // Use agent x/y (0-100%) if available, mapping to 3D coordinates
  if (typeof agent.x === 'number' && typeof agent.y === 'number') {
    return {
      id: agent.id,
      x: mapPercentToCoordinate(agent.x),
      y: mapPercentToCoordinate(agent.y),
      z: (agent as any).z ?? 0,
    }
  }

  // Fallback to role-based position
  const rolePos = rolePositions[agent.role] || rolePositions[agent.id]

  if (rolePos) {
    return { id: agent.id, ...rolePos }
  }

  // Final fallback
  return { id: agent.id, x: 0, y: 0, z: 0 }
}
