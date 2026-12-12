'use client'

export const dynamic = 'force-dynamic'

import { useState, useEffect, useCallback } from 'react'
import dynamicImport from 'next/dynamic'
import Link from 'next/link'
import { useAgents } from '@/hooks/useAgents'
import { useWebSocket } from '@/hooks/useWebSocket'
import { useAppStore } from '@/store/useAppStore'
import { RightPanel } from '@/components/layout/RightPanel'
import { cn } from '@/lib/utils'
import { Button } from '@/components/ui/Button'
import { Lock, ArrowRight } from 'lucide-react'
import type { Agent, WebSocketMessage } from '@/types'

// This page is the homepage at / - it will be called by Next.js App Router
// It reads auth_token from localStorage, agents from useAgents hook
// No existing homepage serves the same purpose after moving to (home) route group
// User verbatim instruction: "the whole thing is the UI and the accual 3d town isn't on neithe localhost:3000 or /dashboard and the bottons don't work"

const TownSceneWrapper = dynamicImport(() => import('@/components/3d/TownScene').then((mod) => mod.TownSceneWrapper), {
  ssr: false,
  loading: () => <div className="absolute inset-0 flex items-center justify-center bg-trustguard-bg" />
})

export default function HomePage() {
  const { agents, loading, error, getAgent } = useAgents()
  const { messages } = useWebSocket()
  const { rightPanelOpen, rightPanelContent, setRightPanelOpen } = useAppStore()
  const [selectedAgent, setSelectedAgent] = useState<Agent | null>(null)
  const [showLoginPrompt, setShowLoginPrompt] = useState(false)

  // Check for auth token on mount
  useEffect(() => {
    const token = localStorage.getItem('auth_token')
    if (!token) {
      setShowLoginPrompt(true)
    }
  }, [])

  const handleAgentClick = useCallback((agentId: string) => {
    const agent = getAgent(agentId)
    if (agent) {
      setSelectedAgent(agent)
      setRightPanelOpen(true, agent.name)
    }
  }, [getAgent, setRightPanelOpen])

  if (showLoginPrompt) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-trustguard-bg px-4">
        <div className="w-full max-w-2xl text-center">
          <div className="w-20 h-20 mx-auto mb-6 rounded-2xl bg-gradient-to-br from-trustguard-teal to-trustguard-yellow flex items-center justify-center">
            <Lock className="h-10 w-10 text-trustguard-bg" />
          </div>
          <h1 className="text-4xl font-bold tracking-tight text-white mb-4">TrustGuard AI</h1>
          <p className="text-trustguard-teal-light text-lg mb-8">Live Graphical Forensic Detection Company</p>
          <p className="text-gray-400 mb-8 max-w-md mx-auto">
            Access the 3D Agent Town visualization and professional control center to monitor real-time agent activity, pipeline jobs, and forensic investigations.
          </p>
          <Link href="/login?callbackUrl=/">
            <Button size="lg" className="gap-2">
              <ArrowRight className="h-5 w-5" />
              Sign In to Continue
            </Button>
          </Link>
        </div>
      </div>
    )
  }

  return (
    <div className="relative h-[calc(100vh-4rem)] md:h-[calc(100vh-3.5rem)]">
      {/* 3D Town Scene */}
      <div className="absolute inset-0">
        <TownSceneWrapper
          agents={agents}
          messages={messages}
          onAgentClick={handleAgentClick}
        />
      </div>

      {/* Kinetic background words */}
      <div className="absolute inset-0 pointer-events-none overflow-hidden" aria-hidden="true">
        <div className="absolute inset-0 flex items-center justify-center">
          <div className="text-center px-4 opacity-10">
            <div className="kinetic-word big mb-2" style={{ opacity: 0.1 }}>detect</div>
            <div className="kinetic-word big yellow mb-2" style={{ opacity: 0.1 }}>verify</div>
            <div className="kinetic-word big mb-2" style={{ opacity: 0.1 }}>attest</div>
          </div>
        </div>
      </div>

      {/* Loading state */}
      {loading && (
        <div className="absolute inset-0 flex items-center justify-center z-10 bg-trustguard-bg/90 backdrop-blur-sm">
          <div className="text-center">
            <div className="w-12 h-12 border-4 border-trustguard-teal border-t-transparent rounded-full animate-spin mx-auto mb-4" />
            <p className="text-trustguard-teal font-medium">Starting agent workforce...</p>
          </div>
        </div>
      )}

      {/* Error state */}
      {error && !loading && (
        <div className="absolute inset-0 flex items-center justify-center z-10 bg-trustguard-bg/90 backdrop-blur-sm">
          <div className="text-center p-8">
            <p className="text-trustguard-red mb-4">Failed to load agents: {error}</p>
            <button
              onClick={() => window.location.reload()}
              className="px-6 py-3 bg-trustguard-teal text-trustguard-bg rounded-xl font-medium hover:bg-trustguard-teal-light transition-colors"
            >
              Retry
            </button>
          </div>
        </div>
      )}

      {/* Empty state */}
      {!loading && !error && agents.length === 0 && (
        <div className="absolute inset-0 flex items-center justify-center z-10">
          <div className="text-center p-8">
            <p className="text-gray-500">No agents connected. Starting workforce...</p>
          </div>
        </div>
      )}
    </div>
  )
}