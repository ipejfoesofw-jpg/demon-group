'use client'

import { useState, useEffect, useRef, useCallback } from 'react'
import { cn } from '@/lib/utils'
import { Button } from '@/components/ui/Button'
import { Badge } from '@/components/ui/Badge'
import { X, Pause, Play, Trash2, ChevronUp, ChevronDown, Filter } from 'lucide-react'
import { useWebSocket } from '@/hooks/useWebSocket'
import { useAppStore } from '@/store/useAppStore'
import type { WebSocketMessage } from '@/types'

export function LogPanel() {
  const { logPanelOpen, logPanelHeight, logPaused, setLogPanelOpen, setLogPanelHeight, setLogPaused } = useAppStore()
  const { messages, clearHistory } = useWebSocket()
  const [filter, setFilter] = useState<string>('')
  const [expandedIndex, setExpandedIndex] = useState<number | null>(null)
  const logsContainerRef = useRef<HTMLDivElement>(null)
  const isDraggingRef = useRef(false)
  const startYRef = useRef(0)
  const startHeightRef = useRef(0)

  // Auto-scroll to bottom when new messages arrive (unless paused or user scrolled up)
  const [userScrolled, setUserScrolled] = useState(false)
  const observerRef = useRef<MutationObserver | null>(null)

  useEffect(() => {
    const container = logsContainerRef.current
    if (!container) return

    observerRef.current = new MutationObserver(() => {
      if (!logPaused && !userScrolled) {
        container.scrollTop = container.scrollHeight
      }
    })

    observerRef.current.observe(container, { childList: true, subtree: true })

    return () => {
      observerRef.current?.disconnect()
    }
  }, [logPaused, userScrolled])

  const handleScroll = useCallback(() => {
    const container = logsContainerRef.current
    if (!container) return
    const { scrollTop, scrollHeight, clientHeight } = container
    const isAtBottom = scrollHeight - scrollTop - clientHeight < 50
    setUserScrolled(!isAtBottom)
  }, [])

  const handleMouseDown = useCallback((e: React.MouseEvent) => {
    isDraggingRef.current = true
    startYRef.current = e.clientY
    startHeightRef.current = logPanelHeight
    document.body.style.cursor = 'row-resize'
    document.body.style.userSelect = 'none'
  }, [logPanelHeight])

  useEffect(() => {
    const handleMouseMove = (e: MouseEvent) => {
      if (!isDraggingRef.current) return
      const deltaY = startYRef.current - e.clientY
      const newHeight = Math.max(100, Math.min(600, startHeightRef.current + deltaY))
      setLogPanelHeight(newHeight)
    }

    const handleMouseUp = () => {
      isDraggingRef.current = false
      document.body.style.cursor = ''
      document.body.style.userSelect = ''
    }

    document.addEventListener('mousemove', handleMouseMove)
    document.addEventListener('mouseup', handleMouseUp)

    return () => {
      document.removeEventListener('mousemove', handleMouseMove)
      document.removeEventListener('mouseup', handleMouseUp)
    }
  }, [setLogPanelHeight])

  const filteredMessages = messages.filter((msg) => {
    if (!filter) return true
    const searchStr = JSON.stringify(msg).toLowerCase()
    return searchStr.includes(filter.toLowerCase())
  })

  const getSeverityColor = (type: string) => {
    const colors: Record<string, string> = {
      agent_status: 'text-trustguard-teal',
      metric_update: 'text-trustguard-yellow',
      task_start: 'text-trustguard-blue',
      task_complete: 'text-trustguard-green',
      task_failed: 'text-trustguard-red',
      job_update: 'text-trustguard-purple',
      job_created: 'text-trustguard-teal',
      job_completed: 'text-trustguard-green',
      job_failed: 'text-trustguard-red',
      init: 'text-gray-400',
      pong: 'text-gray-500',
      error: 'text-trustguard-red',
      subscribe: 'text-trustguard-blue',
      unsubscribe: 'text-trustguard-blue',
      agent_command: 'text-trustguard-orange',
      get_history: 'text-gray-400',
      history: 'text-gray-400',
    }
    return colors[type] || 'text-gray-300'
  }

  const formatTimestamp = (timestamp?: string) => {
    if (!timestamp) return ''
    const date = new Date(timestamp)
    return date.toLocaleTimeString('en-US', {
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
      fractionalSecondDigits: 3,
    })
  }

  if (!logPanelOpen) return null

  return (
    <div
      className={cn(
        'fixed bottom-0 left-0 right-0 z-40',
        'bg-trustguard-bg/95 backdrop-blur-xl border-t border-trustguard-border',
        'transition-transform duration-300',
        'lg:ml-64'
      )}
      style={{ height: `${logPanelHeight}px` }}
    >
      {/* Resize handle */}
      <div
        className="absolute top-0 left-0 right-0 h-1 cursor-row-resize bg-trustguard-border/50 hover:bg-trustguard-teal/50 transition-colors"
        onMouseDown={handleMouseDown}
        aria-label="Resize log panel"
      />

      <div className="flex flex-col h-full">
        {/* Header */}
        <div className="flex items-center justify-between p-3 border-b border-trustguard-border">
          <div className="flex items-center gap-3">
            <h3 className="font-semibold text-white">Live Activity Log</h3>
            <Badge variant="outline" size="sm" className={logPaused ? 'bg-trustguard-yellow/20 text-trustguard-yellow' : 'bg-trustguard-green/20 text-trustguard-green'}>
              {logPaused ? 'PAUSED' : 'LIVE'}
            </Badge>
            <span className="text-xs text-gray-500">{filteredMessages.length} messages</span>
          </div>

          <div className="flex items-center gap-2">
            <div className="relative">
              <Filter className="absolute left-2 top-1/2 -translate-y-1/2 h-4 w-4 text-gray-500" />
              <input
                type="text"
                placeholder="Filter..."
                value={filter}
                onChange={(e) => setFilter(e.target.value)}
                className="pl-8 pr-8 py-1.5 text-sm bg-trustguard-surface border border-trustguard-border rounded-lg text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-trustguard-teal w-48"
              />
            </div>
            <Button
              variant="ghost"
              size="icon"
              onClick={() => setLogPaused(!logPaused)}
              className={logPaused ? 'text-trustguard-yellow' : 'text-trustguard-green'}
              aria-label={logPaused ? 'Resume logging' : 'Pause logging'}
            >
              {logPaused ? <Play className="h-4 w-4" /> : <Pause className="h-4 w-4" />}
            </Button>
            <Button
              variant="ghost"
              size="icon"
              onClick={clearHistory}
              className="text-gray-400 hover:text-trustguard-red"
              aria-label="Clear log history"
            >
              <Trash2 className="h-4 w-4" />
            </Button>
            <Button
              variant="ghost"
              size="icon"
              onClick={() => setLogPanelOpen(false)}
              className="text-gray-400 hover:text-white"
              aria-label="Close log panel"
            >
              <X className="h-4 w-4" />
            </Button>
          </div>
        </div>

        {/* Log messages */}
        <div
          ref={logsContainerRef}
          className="flex-1 overflow-y-auto p-3 space-y-1"
          onScroll={handleScroll}
        >
          {filteredMessages.length === 0 ? (
            <div className="flex items-center justify-center h-full text-gray-500 text-sm">
              {logPaused ? 'Logging paused...' : 'No messages yet. Waiting for activity...'}
            </div>
          ) : (
            filteredMessages.map((msg, index) => (
              <LogMessage
                key={`${msg.timestamp}-${index}`}
                message={msg}
                index={filteredMessages.length - 1 - index}
                expandedIndex={expandedIndex}
                onToggleExpand={setExpandedIndex}
                getSeverityColor={getSeverityColor}
                formatTimestamp={formatTimestamp}
              />
            ))
          )}
        </div>
      </div>
    </div>
  )
}

interface LogMessageProps {
  message: WebSocketMessage
  index: number
  expandedIndex: number | null
  onToggleExpand: (index: number | null) => void
  getSeverityColor: (type: string) => string
  formatTimestamp: (timestamp?: string) => string
}

function LogMessage({
  message,
  index,
  expandedIndex,
  onToggleExpand,
  getSeverityColor,
  formatTimestamp,
}: LogMessageProps) {
  const isExpanded = expandedIndex === index
  const color = getSeverityColor(message.type)
  const timestamp = formatTimestamp(message.timestamp)

  return (
    <div
      className={cn(
        'flex gap-2 px-2 py-1.5 rounded-lg transition-colors',
        'hover:bg-trustguard-surface/50',
        'border-l-2',
        `border-${color.replace('text-', '')}/50`
      )}
    >
      <span className="font-mono text-xs text-gray-500 w-24 shrink-0">{timestamp}</span>
      <span className={cn('font-mono text-xs font-medium px-2 py-0.5 rounded', color)}>
        {message.type.toUpperCase()}
      </span>
      <span className="text-xs text-gray-400 w-20 shrink-0">
        {message.agent_id || message.from || 'system'}
      </span>
      <div className="flex-1 min-w-0 text-xs text-gray-300 font-mono">
        {isExpanded ? (
          <pre className="whitespace-pre-wrap break-words">{JSON.stringify(message.payload ?? {}, null, 2)}</pre>
        ) : (
          <span className="truncate block">
            {JSON.stringify(message.payload ?? {}).slice(0, 120)}
            {JSON.stringify(message.payload ?? {}).length > 120 && '...'}
          </span>
        )}
      </div>
      <button
        onClick={() => onToggleExpand(isExpanded ? null : index)}
        className="p-1 text-gray-500 hover:text-white transition-colors flex-shrink-0"
        aria-label={isExpanded ? 'Collapse' : 'Expand'}
      >
        {isExpanded ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
      </button>
    </div>
  )
}