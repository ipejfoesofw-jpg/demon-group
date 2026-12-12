'use client'

import { Canvas, useFrame } from '@react-three/fiber'
import { Html, OrbitControls, Stars } from '@react-three/drei'
import { useRef, useMemo } from 'react'
import * as THREE from 'three'

function Grid() {
  const ref = useRef<THREE.LineSegments>(null!)
  const time = useRef(0)

  useFrame((_, dt) => {
    time.current += dt
    if (ref.current) {
      ref.current.rotation.z = time.current * 0.02
      const positions = ref.current.geometry.attributes.position
      for (let i = 0; i < positions.count; i += 6) {
        const z = positions.getZ(i / 3)
        const wave = Math.sin(time.current * 2 + z * 0.5) * 0.5
        positions.setZ(i / 3, wave)
      }
      positions.needsUpdate = true
    }
  })

  const geometry = useMemo(() => {
    const geom = new THREE.BufferGeometry()
    const vertices = []
    const size = 50
    const divisions = 50
    const step = size / divisions

    for (let i = -size / 2; i <= size / 2; i += step) {
      vertices.push(-size / 2, 0, i, size / 2, 0, i)
      vertices.push(i, 0, -size / 2, i, 0, size / 2)
    }

    geom.setAttribute('position', new THREE.Float32BufferAttribute(vertices, 3))
    return geom
  }, [])

  const material = useMemo(() =>
    new THREE.LineBasicMaterial({
      color: 0x14b8a6,
      transparent: true,
      opacity: 0.15,
      linewidth: 1,
    }),
  [])

  return <lineSegments ref={ref} geometry={geometry} material={material} position={[0, -5, 0]} />
}

function FloatingParticles() {
  const ref = useRef<THREE.Points>(null!)
  const time = useRef(0)

  useFrame((_, dt) => {
    time.current += dt
    if (ref.current) {
      ref.current.rotation.y += dt * 0.01
      const positions = ref.current.geometry.attributes.position
      for (let i = 0; i < positions.count; i++) {
        const y = positions.getY(i)
        const wave = Math.sin(time.current * 1.5 + y * 0.3) * 0.3
        positions.setX(i, positions.getX(i) + wave * 0.01)
        positions.setZ(i, positions.getZ(i) + wave * 0.01)
      }
      positions.needsUpdate = true
    }
  })

  const geometry = useMemo(() => {
    const geom = new THREE.BufferGeometry()
    const count = 500
    const positions = new Float32Array(count * 3)
    const sizes = new Float32Array(count)
    const colors = new Float32Array(count * 3)

    for (let i = 0; i < count; i++) {
      const radius = 15 + Math.random() * 20
      const theta = Math.random() * Math.PI * 2
      const phi = Math.acos(2 * Math.random() - 1)

      positions[i * 3] = radius * Math.sin(phi) * Math.cos(theta)
      positions[i * 3 + 1] = radius * Math.sin(phi) * Math.sin(theta) - 5
      positions[i * 3 + 2] = radius * Math.cos(phi)

      sizes[i] = Math.random() * 2 + 0.5

      const colorChoice = Math.random()
      if (colorChoice < 0.4) {
        colors[i * 3] = 0x14 / 255
        colors[i * 3 + 1] = 0xb8 / 255
        colors[i * 3 + 2] = 0xa6 / 255
      } else if (colorChoice < 0.7) {
        colors[i * 3] = 0x8b / 255
        colors[i * 3 + 1] = 0x5c / 255
        colors[i * 3 + 2] = 0xf6 / 255
      } else {
        colors[i * 3] = 0xfa / 255
        colors[i * 3 + 1] = 0xe6 / 255
        colors[i * 3 + 2] = 0x7a / 255
      }
    }

    geom.setAttribute('position', new THREE.BufferAttribute(positions, 3))
    geom.setAttribute('size', new THREE.BufferAttribute(sizes, 1))
    geom.setAttribute('color', new THREE.BufferAttribute(colors, 3))
    return geom
  }, [])

  const material = useMemo(() =>
    new THREE.PointsMaterial({
      size: 1,
      vertexColors: true,
      transparent: true,
      opacity: 0.6,
      sizeAttenuation: true,
    }),
  [])

  return <points ref={ref} geometry={geometry} material={material} />
}

function ShieldIcon() {
  const groupRef = useRef<THREE.Group>(null!)
  const time = useRef(0)

  useFrame((_, dt) => {
    time.current += dt
    if (groupRef.current) {
      groupRef.current.rotation.y = Math.sin(time.current * 0.5) * 0.3
      groupRef.current.rotation.x = Math.cos(time.current * 0.3) * 0.1
      groupRef.current.position.y = Math.sin(time.current) * 0.5
    }
  })

  return (
    <group ref={groupRef} position={[0, 0, 0]} scale={2}>
      <mesh>
        <coneGeometry args={[1.5, 2, 4, 1]} />
        <meshPhysicalMaterial
          color={0x14b8a6}
          metalness={0.3}
          roughness={0.2}
          transparent
          opacity={0.3}
          transmission={0.5}
          thickness={0.5}
        />
      </mesh>
      <mesh>
        <coneGeometry args={[1.4, 1.8, 4, 1]} />
        <meshBasicMaterial
          color={0x8b5cf6}
          wireframe
          transparent
          opacity={0.5}
        />
      </mesh>
      <mesh>
        <ringGeometry args={[0.5, 1.5, 4]} />
        <meshBasicMaterial
          color={0xfae67a}
          transparent
          opacity={0.4}
          side={THREE.DoubleSide}
        />
        <mesh position={[0, 0, 0.01]} />
      </mesh>
      <mesh>
        <ringGeometry args={[0.5, 1.5, 4]} />
        <meshBasicMaterial
          color={0xfae67a}
          transparent
          opacity={0.4}
          side={THREE.DoubleSide}
        />
        <mesh position={[0, 0, -0.01]} rotation={[Math.PI, 0, 0]} />
      </mesh>
    </group>
  )
}

export function ThreeBackground() {
  return (
    <div className="fixed inset-0 -z-10 pointer-events-none">
      <Canvas
        camera={{ position: [0, 0, 30], fov: 50 }}
        style={{ width: '100%', height: '100%' }}
        gl={{ antialias: true, alpha: true, preserveDrawingBuffer: false }}
      >
        <fog attach="fog" args={[0x0a0f1a, 20, 60]} />
        <ambientLight color={0xffffff} intensity={0.5} />
        <directionalLight position={[10, 20, 10]} color={0x14b8a6} intensity={0.3} />
        <directionalLight position={[-10, 10, -10]} color={0x8b5cf6} intensity={0.2} />
        <pointLight position={[0, 5, 15]} color={0xfae67a} intensity={0.5} decay={2} distance={50} />

        <Stars radius={100} depth={50} count={2000} factor={4} saturation={0} />
        <Grid />
        <FloatingParticles />
        <ShieldIcon />

        <OrbitControls
          enableZoom={false}
          enablePan={false}
          enableRotate={true}
          autoRotate={true}
          autoRotateSpeed={0.2}
          minPolarAngle={Math.PI / 3}
          maxPolarAngle={Math.PI / 1.5}
        />
      </Canvas>
    </div>
  )
}