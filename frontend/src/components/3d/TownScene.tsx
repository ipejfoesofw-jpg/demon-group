'use client'

import { Canvas, useFrame } from '@react-three/fiber'
import { OrbitControls, ContactShadows, Environment } from '@react-three/drei'
import { useState, useCallback, useRef, useEffect, useMemo } from 'react'
import * as THREE from 'three'
import type { Agent, WebSocketMessage } from '@/types'
import { useAgentPositions } from './useAgentPositions'
import { AgentNode } from './AgentNode'
import { ConnectionLines } from './ConnectionLines'
import { ParticleSystem } from './ParticleSystem'
import { BackgroundGrid } from './BackgroundGrid'
import { KineticWords } from './KineticWords'
import { cn } from '@/lib/utils'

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

interface TownSceneProps {
  agents: Agent[]
  messages: WebSocketMessage[]
  onAgentClick: (agentId: string) => void
  reducedMotion?: boolean
}

// Component that runs inside Canvas to update active connections via useFrame
function ConnectionUpdater({
  messages,
  activeConnections,
  setActiveConnections
}: {
  messages: WebSocketMessage[]
  activeConnections: Set<string>
  setActiveConnections: React.Dispatch<React.SetStateAction<Set<string>>>
}) {
  const messageRef = useRef<WebSocketMessage[]>(messages)
  messageRef.current = messages

  useFrame(() => {
    const recentMessages = messageRef.current.slice(-10)
    const newActiveConnections = new Set<string>()

    recentMessages.forEach((msg) => {
      if (msg.from && msg.to && msg.from !== msg.to) {
        const connName = `${msg.from}-${msg.to}`
        const reverseConn = `${msg.to}-${msg.from}`
        if (connections.some((c) => `${c.from}-${c.to}` === connName || `${c.from}-${c.to}` === reverseConn)) {
          newActiveConnections.add(connName)
          newActiveConnections.add(reverseConn)
        }
      }
    })

    setActiveConnections(newActiveConnections)
  })

  return null
}

export function TownScene({ agents, messages, onAgentClick, reducedMotion = false }: TownSceneProps) {
  const { positions } = useAgentPositions(agents)
  const [hoveredAgent, setHoveredAgent] = useState<string | null>(null)
  const [activeConnections, setActiveConnections] = useState<Set<string>>(new Set())

  const handleAgentHover = useCallback((agentId: string, isHovered: boolean) => {
    setHoveredAgent(isHovered ? agentId : null)
  }, [])

  const handleAgentClick = useCallback((agent: Agent) => {
    onAgentClick(agent.id)
  }, [onAgentClick])

  // Memoize derived values to avoid re-renders
  const agentNodes = useMemo(() =>
    agents.map((agent) => {
      const pos = positions.get(agent.id)
      if (!pos) return null

      const isHovered = hoveredAgent === agent.id
      const isActive = activeConnections.has(`${agent.id}`) ||
        connections.some((c) => (c.from === agent.id || c.to === agent.id) && activeConnections.has(`${c.from}-${c.to}`))

      return (
        <AgentNode
          key={agent.id}
          agent={{ ...agent, status: isActive && agent.status === 'idle' ? 'working' : agent.status }}
          position={[pos.x, pos.y, pos.z]}
          onClick={() => handleAgentClick(agent)}
          onHover={handleAgentHover}
        />
      )
    }), [agents, positions, hoveredAgent, activeConnections, handleAgentClick, handleAgentHover]
  )

  const contactShadows = useMemo(() =>
    agents.map((agent) => {
      const pos = positions.get(agent.id)
      if (!pos) return null
      return (
        <ContactShadows
          key={agent.id}
          position={[pos.x, pos.y - 2, pos.z]}
          opacity={0.15}
          scale={3}
          blur={2}
          color={agent.color}
        />
      )
    }), [agents, positions]
  )

  return (
    <Canvas
      camera={{ position: [0, 0, 50], fov: 45 }}
      style={{ width: '100%', height: '100%', touchAction: 'none' }}
      gl={{ antialias: true, alpha: true, preserveDrawingBuffer: true }}
      shadows={!reducedMotion}
    >
      <color attach="background" args={['#0a0f1a']} />
      <fog attach="fog" args={['#0a0f1a', 30, 100]} />

      {/* Environment lighting */}
      <Environment
        preset="city"
        background={false}
        ground={false}
      />

      {/* Ambient light */}
      <ambientLight intensity={0.5} color="#ffffff" />

      {/* Directional lights for depth */}
      <directionalLight position={[20, 20, 30]} intensity={1.5} color="#ffffff" castShadow={!reducedMotion} />
      <directionalLight position={[-20, -10, 20]} intensity={0.8} color="#14b8a6" />
      <directionalLight position={[0, 30, 10]} intensity={0.5} color="#fae67a" />

      {/* Background elements */}
      {!reducedMotion && <BackgroundGrid />}
      {!reducedMotion && <KineticWords />}

      {/* Connection updater (runs useFrame inside Canvas) */}
      <ConnectionUpdater
        messages={messages}
        activeConnections={activeConnections}
        setActiveConnections={setActiveConnections}
      />

      {/* Contact shadows for grounding */}
      {contactShadows}

      {/* Connection lines */}
      <ConnectionLines
        agents={agents}
        positions={positions}
        connections={connections}
        activeConnections={activeConnections}
      />

      {/* Particle system for messages */}
      {!reducedMotion && <ParticleSystem agents={agents} positions={positions} messages={messages} />}

      {/* Agent nodes */}
      {agentNodes}

      {/* Orbit controls */}
      <OrbitControls
        enablePan={true}
        enableZoom={true}
        enableRotate={true}
        minZoom={0.5}
        maxZoom={3}
        minPolarAngle={0}
        maxPolarAngle={Math.PI / 2}
        autoRotate={!reducedMotion}
        autoRotateSpeed={0.2}
      />
    </Canvas>
  )
}

// Wrapper to handle resize and reduced motion
export function TownSceneWrapper({ agents, messages, onAgentClick }: TownSceneProps) {
  const [reducedMotion, setReducedMotion] = useState(false)

  useEffect(() => {
    const mediaQuery = window.matchMedia('(prefers-reduced-motion: reduce)')
    setReducedMotion(mediaQuery.matches)
    const handler = (e: MediaQueryListEvent) => setReducedMotion(e.matches)
    mediaQuery.addEventListener('change', handler)
    return () => mediaQuery.removeEventListener('change', handler)
  }, [])

  return <TownScene agents={agents} messages={messages} onAgentClick={onAgentClick} reducedMotion={reducedMotion} />
}
