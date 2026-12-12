'use client'

import { useFrame, useThree } from '@react-three/fiber'
import { useMemo, useRef, useState, useEffect } from 'react'
import { Html } from '@react-three/drei'
import * as THREE from 'three'
import type { Agent } from '@/types'
import { cn } from '@/lib/utils'

interface AgentNodeProps {
  agent: Agent
  position: THREE.Vector3 | [number, number, number] | { x: number; y: number; z: number }
  onClick: () => void
  onHover: (agentId: string, hovered: boolean) => void
}

export function AgentNode({ agent, position, onClick, onHover }: AgentNodeProps) {
  const { viewport } = useThree()
  const [hovered, setHovered] = useState(false)
  const [working, setWorking] = useState(agent.status === 'working')
  const meshRef = useRef<THREE.Group>(null)
  const pulseRef = useRef(0)

  // Convert position to Vector3
  const positionVector = useMemo(() => {
    if (Array.isArray(position)) {
      return new THREE.Vector3(...position)
    }
    if (position instanceof THREE.Vector3) {
      return position
    }
    return new THREE.Vector3(position.x, position.y, position.z)
  }, [position])

  useFrame((state, delta) => {
    if (meshRef.current) {
      // Pulse animation for working agents
      if (working) {
        pulseRef.current += delta * 3
        const scale = 1 + Math.sin(pulseRef.current) * 0.15
        meshRef.current.children.forEach((child) => {
          if (child instanceof THREE.Mesh) {
            child.scale.setScalar(scale)
          }
        })
      }

      // Rotate ring
      meshRef.current.children.forEach((child) => {
        if (child.name === 'ring') {
          child.rotation.z += delta * 0.5
        }
      })
    }
  })

  useEffect(() => {
    setWorking(agent.status === 'working')
  }, [agent.status])

  const handlePointerOver = () => {
    setHovered(true)
    onHover(agent.id, true)
  }

  const handlePointerOut = () => {
    setHovered(false)
    onHover(agent.id, false)
  }

  const handleClick = () => onClick()

  // Convert hex color to THREE color
  const color = useMemo(() => new THREE.Color(agent.color), [agent.color])

  return (
    <group
      ref={meshRef}
      position={positionVector}
      onPointerOver={handlePointerOver}
      onPointerOut={handlePointerOut}
      onClick={handleClick}
    >
      {/* Outer glow ring */}
      <mesh name="ring">
        <torusGeometry args={[1.2, 0.08, 16, 32]} />
        <meshBasicMaterial
          color={color}
          transparent
          opacity={hovered ? 0.6 : working ? 0.4 : 0.2}
          side={THREE.DoubleSide}
        />
      </mesh>

      {/* Core sphere */}
      <mesh>
        <sphereGeometry args={[0.9, 32, 32]} />
        <meshPhysicalMaterial
          color={color}
          metalness={0.1}
          roughness={0.3}
          clearcoat={0.5}
          clearcoatRoughness={0.1}
          transparent
          opacity={0.9}
        />
      </mesh>

      {/* Emoji label using HTML overlay */}
      <Html
        transform
        position={[0, 0, 1.5]}
        style={{
          pointerEvents: 'none',
          fontSize: '2rem',
          textShadow: '0 2px 8px rgba(0,0,0,0.8)',
          filter: 'drop-shadow(0 2px 8px rgba(0,0,0,0.8))',
        }}
      >
        {agent.emoji}
      </Html>

      {/* Tooltip */}
      {hovered && (
        <Html
          transform
          position={[0, -2.5, 0]}
          style={{
            pointerEvents: 'none',
            background: 'rgba(17, 24, 39, 0.95)',
            border: `1px solid ${agent.color}`,
            borderRadius: '8px',
            padding: '0.5rem 1rem',
            fontSize: '0.75rem',
            whiteSpace: 'nowrap',
            color: 'white',
            boxShadow: '0 10px 40px rgba(0,0,0,0.5)',
            backdropFilter: 'blur(10px)',
          }}
        >
          <strong>{agent.name}</strong><br />
          <span style={{ color: '#9ca3af' }}>{agent.role}</span>
        </Html>
      )}
    </group>
  )
}

// Wrapper component that handles 2D screen position for HTML overlay
export function AgentNodeWrapper({
  agent,
  position,
  onClick,
  onHover,
}: AgentNodeProps) {
  const { camera, viewport } = useThree()
  const [screenPos, setScreenPos] = useState({ x: 0, y: 0 })
  const vector = useMemo(() => new THREE.Vector3(), [])
  const nodeRef = useRef<THREE.Group>(null)

  // Convert position to Vector3 if needed
  const positionVector = useMemo(() => {
    if (Array.isArray(position)) {
      return new THREE.Vector3(...position)
    }
    if (position instanceof THREE.Vector3) {
      return position
    }
    return new THREE.Vector3(position.x, position.y, position.z)
  }, [position])

  useFrame(() => {
    if (nodeRef.current) {
      vector.setFromMatrixPosition(nodeRef.current.matrixWorld)
      vector.project(camera)

      const x = (vector.x * 0.5 + 0.5) * viewport.width
      const y = (-(vector.y * 0.5) + 0.5) * viewport.height

      setScreenPos({ x, y })
    }
  })

  return (
    <>
      <group ref={nodeRef} position={positionVector}>
        <AgentNode agent={agent} position={positionVector} onClick={onClick} onHover={onHover} />
      </group>
    </>
  )
}
