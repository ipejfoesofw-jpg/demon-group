'use client'

import { useFrame } from '@react-three/fiber'
import { useMemo, useRef } from 'react'
import * as THREE from 'three'

export function KineticWords() {
  const groupRef = useRef<THREE.Group | null>(null)

  const words = [
    { text: 'detect', color: 0xffffff, size: 8, y: 15, opacity: 0.08 },
    { text: 'verify', color: 0xfae67a, size: 10, y: 5, opacity: 0.1 },
    { text: 'attest', color: 0xffffff, size: 8, y: -5, opacity: 0.08 },
  ]

  useMemo(() => {
    const group = new THREE.Group()
    words.forEach((word) => {
      const canvas = document.createElement('canvas')
      const context = canvas.getContext('2d')!
      canvas.width = 512
      canvas.height = 128
      context.font = `bold ${word.size * 8}px Inter, sans-serif`
      context.fillStyle = `#${word.color.toString(16).padStart(6, '0')}`
      context.textAlign = 'center'
      context.fillText(word.text, 256, 80)

      const texture = new THREE.CanvasTexture(canvas)
      texture.needsUpdate = true

      const material = new THREE.SpriteMaterial({
        map: texture,
        transparent: true,
        opacity: word.opacity,
        depthTest: false,
      })

      const sprite = new THREE.Sprite(material)
      sprite.scale.set(word.size * 4, word.size, 1)
      sprite.position.set(0, word.y, -30)
      sprite.renderOrder = -1
      group.add(sprite)
    })
    if (!groupRef.current) {
      groupRef.current = group
    }
  }, [])

  useFrame((state) => {
    if (groupRef.current) {
      groupRef.current.rotation.y = Math.sin(state.clock.getElapsedTime() * 0.05) * 0.1
    }
  })

  if (!groupRef.current) return null

  return <primitive object={groupRef.current} />
}