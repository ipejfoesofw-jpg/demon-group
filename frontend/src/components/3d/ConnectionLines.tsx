'use client'

import { useFrame } from '@react-three/fiber'
import { useMemo, useRef, useState, useEffect } from 'react'
import * as THREE from 'three'
import type { Agent } from '@/types'

interface ConnectionLinesProps {
  agents: Agent[]
  positions: Map<string, { x: number; y: number; z: number }>
  connections: { from: string; to: string }[]
  activeConnections: Set<string>
}

export function ConnectionLines({ agents, positions, connections, activeConnections }: ConnectionLinesProps) {
  const [group, setGroup] = useState<THREE.Group | null>(null)

  useEffect(() => {
    const newGroup = new THREE.Group()

    connections.forEach((conn) => {
      const fromPos = positions.get(conn.from)
      const toPos = positions.get(conn.to)
      if (!fromPos || !toPos) return

      const fromAgent = agents.find((a) => a.id === conn.from)
      const color = fromAgent ? new THREE.Color(fromAgent.color) : new THREE.Color(0x14b8a6)

      const points = [
        new THREE.Vector3(fromPos.x, fromPos.y, fromPos.z),
        new THREE.Vector3(toPos.x, toPos.y, toPos.z),
      ]

      const geometry = new THREE.BufferGeometry().setFromPoints(points)
      const material = new THREE.LineBasicMaterial({
        color: color,
        transparent: true,
        opacity: 0.2,
        linewidth: 1,
      })

      const line = new THREE.Line(geometry, material)
      line.name = `${conn.from}-${conn.to}`
      newGroup.add(line)

      // Add arrow head
      const direction = new THREE.Vector3().subVectors(points[1], points[0]).normalize()
      const arrowLength = 0.5
      const arrowGeometry = new THREE.ConeGeometry(0.15, arrowLength, 8, 1, true)
      const arrowMaterial = new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.4 })
      const arrow = new THREE.Mesh(arrowGeometry, arrowMaterial)
      arrow.position.copy(points[1]).sub(direction.clone().multiplyScalar(arrowLength))
      arrow.lookAt(points[1])
      arrow.rotateX(Math.PI / 2)
      arrow.name = `arrow-${conn.from}-${conn.to}`
      newGroup.add(arrow)
    })

    setGroup(newGroup)
    return () => {
      newGroup.children.forEach(child => {
        if (child instanceof THREE.Line) {
          child.geometry.dispose()
          ;(child.material as THREE.Material).dispose()
        } else if (child instanceof THREE.Mesh) {
          child.geometry.dispose()
          ;(child.material as THREE.Material).dispose()
        }
      })
    }
  }, [agents, positions, connections])

  useFrame((state, delta) => {
    if (group) {
      const time = state.clock.getElapsedTime()
      group.children.forEach((child) => {
        if (child instanceof THREE.Line) {
          const isActive = activeConnections.has(child.name)
          const material = child.material as THREE.LineBasicMaterial
          material.opacity = isActive ? 0.8 : 0.2
        } else if (child instanceof THREE.Mesh && child.name.startsWith('arrow-')) {
          const connName = child.name.replace('arrow-', '')
          const isActive = activeConnections.has(connName)
          const material = child.material as THREE.MeshBasicMaterial
          material.opacity = isActive ? 0.6 : 0.2

          // Animate arrow along path for active connections
          if (isActive) {
            // Find the corresponding line to get start/end positions
            const line = group.children.find(
              (c) => c instanceof THREE.Line && c.name === connName
            ) as THREE.Line | undefined
            if (line && line.geometry.attributes.position) {
              const positions = line.geometry.attributes.position.array as Float32Array
              const startPos = new THREE.Vector3(positions[0], positions[1], positions[2])
              const endPos = new THREE.Vector3(positions[3], positions[4], positions[5])

              // Animate arrow position along the line
              const progress = (time * 2) % 1 // 2x speed, loops every 0.5s
              const currentPos = new THREE.Vector3().lerpVectors(startPos, endPos, progress)

              // Position arrow at current position, pointing toward end
              const direction = new THREE.Vector3().subVectors(endPos, startPos).normalize()
              child.position.copy(currentPos).sub(direction.clone().multiplyScalar(0.5))
              child.lookAt(endPos)
              child.rotateX(Math.PI / 2)
            }
          }
        }
      })
    }
  })

  return group ? <primitive object={group} /> : null
}