'use client'

import { useAppStore } from '@/store/useAppStore'
import { cn } from '@/lib/utils'
import { X, ChevronLeft } from 'lucide-react'
import { Button } from '@/components/ui/Button'
import { Badge } from '@/components/ui/Badge'
import { Agent } from '@/types'

interface RightPanelProps {
  children?: React.ReactNode
}

export function RightPanel({ children }: RightPanelProps) {
  const { rightPanelOpen, rightPanelContent, setRightPanelOpen } = useAppStore()

  if (!rightPanelOpen) return null

  return (
    <>
      <div
        className="fixed inset-0 z-40 bg-black/50 backdrop-blur-sm lg:hidden"
        onClick={() => setRightPanelOpen(false)}
        aria-hidden="true"
      />
      <aside
        className={cn(
          'fixed top-0 right-0 z-50 h-full w-full md:w-96',
          'bg-trustguard-bg/95 backdrop-blur-xl border-l border-trustguard-border',
          'transform transition-transform duration-300 ease-in-out',
          'translate-x-0',
          'lg:translate-x-0'
        )}
        aria-label="Agent details"
      >
        <div className="flex flex-col h-full">
          <div className="flex items-center justify-between p-4 border-b border-trustguard-border">
            <h3 className="text-lg font-bold text-white capitalize">{rightPanelContent || 'Details'}</h3>
            <Button
              variant="ghost"
              size="icon"
              onClick={() => setRightPanelOpen(false)}
              className="text-gray-400 hover:text-white"
              aria-label="Close panel"
            >
              <X className="h-5 w-5" />
            </Button>
          </div>
          <div className="flex-1 overflow-y-auto p-4">
            {children}
          </div>
        </div>
      </aside>
    </>
  )
}

export function AgentDetailPanel({ agent }: { agent: Agent | null }) {
  if (!agent) return <div className="text-center py-8 text-gray-500">Select an agent to view details</div>

  const { setRightPanelOpen } = useAppStore()

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <div
          className="w-16 h-16 rounded-2xl flex items-center justify-center text-3xl border-2"
          style={{ background: `radial-gradient(circle at 30% 30%, ${agent.color}44, ${agent.color}11)`, borderColor: agent.color }}
        >
          {agent.emoji}
        </div>
        <div className="flex-1 min-w-0">
          <h4 className="font-bold text-xl text-white truncate">{agent.name}</h4>
          <p className="text-trustguard-teal-light text-sm">{agent.role}</p>
          <div className="flex items-center gap-2 mt-1">
            <Badge variant={agent.status === 'working' ? 'success' : agent.status === 'error' ? 'danger' : 'default'} size="sm" dot>
              {agent.status}
            </Badge>
            {agent.current_task && (
              <Badge variant="info" size="sm">
                {agent.current_task}
              </Badge>
            )}
          </div>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-3">
        {Object.entries(agent.metrics).map(([key, value]) => (
          <div key={key} className="p-3 rounded-xl bg-trustguard-surface border border-trustguard-border">
            <p className="text-xs text-gray-400 capitalize">{key.replace(/_/g, ' ')}</p>
            <p className="font-mono text-lg font-bold text-trustguard-yellow">{String(value)}</p>
          </div>
        ))}
        {Object.keys(agent.metrics).length === 0 && (
          <div className="col-span-2 text-center py-8 text-gray-500">No metrics available</div>
        )}
      </div>

      {agent.capabilities.length > 0 && (
        <div>
          <h5 className="text-sm font-medium text-gray-400 mb-2">Capabilities</h5>
          <div className="flex flex-wrap gap-2">
            {agent.capabilities.map((cap) => (
              <Badge key={cap} variant="outline" size="sm">{cap}</Badge>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
