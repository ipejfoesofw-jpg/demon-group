'use client'

import { useFrame } from '@react-three/fiber'
import { useMemo, useRef, useState } from 'react'
import * as THREE from 'three'
import type { Agent, WebSocketMessage } from '@/types'

interface Particle {
  id: string
  from: string
  to: string
  color: THREE.Color
  startPos: THREE.Vector3
  endPos: THREE.Vector3
  progress: number
  startTime: number
  duration: number
}

interface ParticleSystemProps {
  agents: Agent[]
  positions: Map<string, { x: number; y: number; z: number }>
  messages: WebSocketMessage[]
}

export function ParticleSystem({ agents, positions, messages }: ParticleSystemProps) {
  const [particles, setParticles] = useState<Particle[]>([])
  const particlesRef = useRef<Particle[]>([])
  const messageIndexRef = useRef(0)

  const pointsRef = useRef<THREE.Points | null>(null)

  // Initialize points
  useMemo(() => {
    const geometry = new THREE.BufferGeometry()
    const material = new THREE.PointsMaterial({
      size: 0.15,
      vertexColors: true,
      transparent: true,
      opacity: 1,
      sizeAttenuation: true,
    })
    pointsRef.current = new THREE.Points(geometry, material)
  }, [])

  useFrame((state, delta) => {
    // Check for new messages to spawn particles
    if (messages.length > messageIndexRef.current) {
      for (let i = messageIndexRef.current; i < messages.length; i++) {
        const msg = messages[i]
        if (msg.from && msg.to && msg.from !== msg.to) {
          const fromPos = positions.get(msg.from)
          const toPos = positions.get(msg.to)
          const fromAgent = agents.find((a) => a.id === msg.from)

          if (fromPos && toPos && fromAgent) {
            const particle: Particle = {
              id: `${msg.from}-${msg.to}-${Date.now()}-${Math.random()}`,
              from: msg.from,
              to: msg.to,
              color: new THREE.Color(fromAgent.color),
              startPos: new THREE.Vector3(fromPos.x, fromPos.y, fromPos.z),
              endPos: new THREE.Vector3(toPos.x, toPos.y, toPos.z),
              progress: 0,
              startTime: state.clock.getElapsedTime(),
              duration: 0.8,
            }
            particlesRef.current.push(particle)
          }
        }
      }
      messageIndexRef.current = messages.length
    }

    // Update particles
    const now = state.clock.getElapsedTime()
    const activeParticles: Particle[] = []
    const particlePositions: number[] = []
    const colors: number[] = []
    const sizes: number[] = []

    particlesRef.current.forEach((particle) => {
      const elapsed = now - particle.startTime
      particle.progress = Math.min(elapsed / particle.duration, 1)

      if (particle.progress < 1) {
        activeParticles.push(particle)

        const currentPos = new THREE.Vector3().lerpVectors(particle.startPos, particle.endPos, particle.progress)
        const scale = particle.progress < 0.5 ? particle.progress * 2 : (1 - particle.progress) * 2

        particlePositions.push(currentPos.x, currentPos.y, currentPos.z)
        colors.push(particle.color.r, particle.color.g, particle.color.b)
        sizes.push(0.15 * scale)
      }
    })

    particlesRef.current = activeParticles

    if (pointsRef.current && particlePositions.length > 0) {
      pointsRef.current.geometry.setAttribute('position', new THREE.Float32BufferAttribute(particlePositions, 3))
      pointsRef.current.geometry.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3))
      pointsRef.current.geometry.setAttribute('size', new THREE.Float32BufferAttribute(sizes, 1))
      pointsRef.current.geometry.attributes.position.needsUpdate = true
      pointsRef.current.geometry.attributes.color.needsUpdate = true
      pointsRef.current.geometry.attributes.size.needsUpdate = true
    } else if (pointsRef.current) {
      pointsRef.current.geometry.setAttribute('position', new THREE.Float32BufferAttribute([], 3))
      pointsRef.current.geometry.attributes.position.needsUpdate = true
    }
  })

  if (!pointsRef.current) return null

  return <primitive object={pointsRef.current} />
}
