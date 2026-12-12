'use client'

import { useAgents } from '@/hooks/useAgents'
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { cn, formatDuration, formatRelativeTime } from '@/lib/utils'
import {
  Bot,
  Activity,
  CheckCircle,
  XCircle,
  Clock,
  Cpu,
  MemoryStick,
  Network,
  Search,
  Filter,
  ChevronDown,
  MoreHorizontal,
} from 'lucide-react'
import { useState } from 'react'
import Link from 'next/link'

export default function AgentsPage() {
  const { agents, loading, refresh } = useAgents()
  const [searchQuery, setSearchQuery] = useState('')
  const [statusFilter, setStatusFilter] = useState<string>('all')
  const [sortBy, setSortBy] = useState<'name' | 'status' | 'jobs' | 'uptime'>('name')

  const filteredAgents = agents
    .filter((a) => {
      if (searchQuery && !a.name.toLowerCase().includes(searchQuery.toLowerCase()) && 
          !a.id.toLowerCase().includes(searchQuery.toLowerCase())) return false
      if (statusFilter !== 'all' && a.status !== statusFilter) return false
      return true
    })
    .sort((a, b) => {
      switch (sortBy) {
        case 'status': return a.status.localeCompare(b.status)
        case 'jobs': return (b.stats?.jobs_completed || 0) - (a.stats?.jobs_completed || 0)
        case 'uptime': return (b.uptime_seconds || 0) - (a.uptime_seconds || 0)
        default: return a.name.localeCompare(b.name)
      }
    })

  const statusCounts = {
    all: agents.length,
    working: agents.filter(a => a.status === 'working').length,
    idle: agents.filter(a => a.status === 'idle').length,
    error: agents.filter(a => a.status === 'error').length,
    offline: agents.filter(a => a.status === 'offline').length,
  }

  return (
    <div className="p-4 md:p-6 space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-white">Agents</h1>
          <p className="text-trustguard-teal-light mt-1">Monitor and manage detection agents</p>
        </div>
        <Button variant="outline" onClick={refresh} disabled={loading} className="gap-2">
          <Activity className={cn('h-4 w-4', loading && 'animate-spin')} />
          Refresh
        </Button>
      </div>

      {/* Search & Filters */}
      <Card variant="outlined" padding="md">
        <div className="flex flex-col sm:flex-row gap-4">
          <div className="relative flex-1">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-gray-500" />
            <input
              type="text"
              placeholder="Search agents..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-10 pr-4 py-2 bg-trustguard-surface border border-trustguard-border rounded-xl text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-trustguard-teal/50"
            />
          </div>
          <div className="flex items-center gap-2">
            <Filter className="h-4 w-4 text-gray-500" />
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              className="px-4 py-2 bg-trustguard-surface border border-trustguard-border rounded-xl text-white focus:outline-none focus:ring-2 focus:ring-trustguard-teal/50"
            >
              <option value="all">All ({statusCounts.all})</option>
              <option value="working">Working ({statusCounts.working})</option>
              <option value="idle">Idle ({statusCounts.idle})</option>
              <option value="error">Error ({statusCounts.error})</option>
              <option value="offline">Offline ({statusCounts.offline})</option>
            </select>
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value as any)}
              className="px-4 py-2 bg-trustguard-surface border border-trustguard-border rounded-xl text-white focus:outline-none focus:ring-2 focus:ring-trustguard-teal/50"
            >
              <option value="name">Name</option>
              <option value="status">Status</option>
              <option value="jobs">Jobs Completed</option>
              <option value="uptime">Uptime</option>
            </select>
          </div>
        </div>
      </Card>

      {/* Status Summary */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {[
          { label: 'Total', value: statusCounts.all, icon: Bot, color: 'text-trustguard-teal' },
          { label: 'Working', value: statusCounts.working, icon: Activity, color: 'text-trustguard-yellow' },
          { label: 'Idle', value: statusCounts.idle, icon: CheckCircle, color: 'text-trustguard-green' },
          { label: 'Issues', value: statusCounts.error + statusCounts.offline, icon: XCircle, color: 'text-trustguard-red' },
        ].map((stat, i) => (
          <Card key={i} variant="elevated" padding="md">
            <CardContent className="flex items-center gap-3">
              <div className={cn('p-2 rounded-lg bg-white/5')}>
                <stat.icon className={cn('h-5 w-5', stat.color)} />
              </div>
              <div>
                <p className="text-xs text-gray-400">{stat.label}</p>
                <p className="font-mono text-2xl font-bold text-white">{stat.value}</p>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Agents Grid */}
      <Card variant="elevated" padding="none">
        <CardContent className="p-0">
          {loading ? (
            <div className="p-8 text-center text-gray-500">Loading agents...</div>
          ) : filteredAgents.length === 0 ? (
            <div className="p-8 text-center text-gray-500">No agents found</div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 p-4">
              {filteredAgents.map((agent) => (
                <Link key={agent.id} href={`/agents/${agent.id}`} className="block">
                  <div className="p-4 rounded-xl bg-trustguard-surface border border-trustguard-border hover:border-trustguard-teal/50 transition-colors">
                    <div className="flex items-start justify-between mb-3">
                      <div className="flex items-center gap-3">
                        <div className={cn('p-2 rounded-lg', agent.status === 'working' && 'bg-trustguard-yellow/10', agent.status === 'idle' && 'bg-trustguard-green/10', agent.status === 'error' && 'bg-trustguard-red/10', agent.status === 'offline' && 'bg-gray-500/10')}>
                          <Bot className={cn('h-5 w-5', agent.status === 'working' && 'text-trustguard-yellow', agent.status === 'idle' && 'text-trustguard-green', agent.status === 'error' && 'text-trustguard-red', agent.status === 'offline' && 'text-gray-500')} />
                        </div>
                        <div>
                          <p className="font-bold text-white">{agent.name}</p>
                          <p className="text-xs text-gray-400 font-mono">{agent.id.slice(0, 12)}...</p>
                        </div>
                      </div>
                      <Badge 
                        variant={agent.status === 'working' ? 'info' : agent.status === 'idle' ? 'success' : agent.status === 'error' ? 'danger' : 'outline'} 
                        size="sm" 
                        dot
                      >
                        {agent.status}
                      </Badge>
                    </div>

                    <div className="grid grid-cols-3 gap-3 mb-3 text-center">
                      <div className="p-2 rounded-lg bg-white/5">
                        <p className="font-mono text-lg font-bold text-white">{agent.stats?.jobs_completed || 0}</p>
                        <p className="text-xs text-gray-400">Completed</p>
                      </div>
                      <div className="p-2 rounded-lg bg-white/5">
                        <p className="font-mono text-lg font-bold text-white">{agent.stats?.jobs_failed || 0}</p>
                        <p className="text-xs text-gray-400">Failed</p>
                      </div>
                      <div className="p-2 rounded-lg bg-white/5">
                        <p className="font-mono text-lg font-bold text-white">{agent.stats?.avg_duration_ms ? formatDuration(agent.stats.avg_duration_ms) : '0ms'}</p>
                        <p className="text-xs text-gray-400">Avg Time</p>
                      </div>
                    </div>

                    <div className="flex items-center justify-between text-xs text-gray-500 border-t border-trustguard-border pt-3">
                      <span>{agent.last_heartbeat ? formatRelativeTime(agent.last_heartbeat) : 'Never'}</span>
                      <span className="font-mono">{formatDuration((agent.uptime_seconds || 0) * 1000)}</span>
                    </div>

                    {agent.capabilities && agent.capabilities.length > 0 && (
                      <div className="mt-3 flex flex-wrap gap-1">
                        {agent.capabilities.slice(0, 4).map((cap) => (
                          <span key={cap} className="px-2 py-0.5 text-xs bg-white/5 rounded text-gray-400">{cap}</span>
                        ))}
                        {agent.capabilities.length > 4 && (
                          <span className="px-2 py-0.5 text-xs bg-white/5 rounded text-gray-500">+{agent.capabilities.length - 4}</span>
                        )}
                      </div>
                    )}
                  </div>
                </Link>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
