'use client'

import { useFrame, useThree } from '@react-three/fiber'
import { useMemo, useRef, useState, useEffect } from 'react'
import * as THREE from 'three'

export function BackgroundGrid() {
  const { camera } = useThree()

  const grid = useMemo(() => {
    const geometry = new THREE.BufferGeometry()
    const vertices: number[] = []
    const size = 100
    const divisions = 20
    const step = size / divisions

    for (let i = -size / 2; i <= size / 2; i += step) {
      vertices.push(i, -size / 2, 0, i, size / 2, 0)
      vertices.push(-size / 2, i, 0, size / 2, i, 0)
    }

    geometry.setAttribute('position', new THREE.Float32BufferAttribute(vertices, 3))
    return geometry
  }, [])

  const material = useMemo(() => {
    return new THREE.LineBasicMaterial({
      color: 0x14b8a6,
      opacity: 0.08,
      transparent: true,
    })
  }, [])

  const meshRef = useRef<THREE.LineSegments | null>(null)

  useEffect(() => {
    const newMesh = new THREE.LineSegments(grid, material)
    meshRef.current = newMesh
    return () => {
      grid.dispose()
      material.dispose()
    }
  }, [grid, material])

  useFrame((state, delta) => {
    if (meshRef.current) {
      meshRef.current.position.z = Math.sin(state.clock.getElapsedTime() * 0.1) * 2
    }
  })

  if (!meshRef.current) return null

  return <primitive object={meshRef.current} />
}