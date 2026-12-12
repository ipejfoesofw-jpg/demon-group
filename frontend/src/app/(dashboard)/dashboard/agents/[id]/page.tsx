'use client'

import { useParams } from 'next/navigation'
import { useAgent } from '@/hooks/useAgents'
import { Card, CardHeader, CardTitle, CardContent, CardFooter } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { Tabs, TabsList, Tab, TabPanel } from '@/components/ui/Tabs'
import { cn, formatDuration, formatRelativeTime, formatBytes } from '@/lib/utils'
import {
  Bot,
  Activity,
  CheckCircle,
  XCircle,
  Clock,
  Cpu,
  MemoryStick,
  Network,
  HardDrive,
  Zap,
  Settings,
  List,
  Terminal,
  TrendingUp,
  Download,
  RefreshCw,
  ChevronLeft,
} from 'lucide-react'
import Link from 'next/link'
import { useState, useEffect } from 'react'

export default function AgentDetailPage() {
  const params = useParams()
  const agentId = params.id as string
  const { agent, loading, refresh } = useAgent(agentId)
  const [activeTab, setActiveTab] = useState<'overview' | 'jobs' | 'metrics' | 'logs'>('overview')
  const [logs, setLogs] = useState<string[]>([])
  const [jobs, setJobs] = useState<any[]>([])

  useEffect(() => {
    if (agent) {
      // Fetch agent logs and jobs
      fetch(`/api/agents/${agentId}/logs`).then(r => r.json()).then(setLogs).catch(() => setLogs(['Failed to load logs']))
      fetch(`/api/agents/${agentId}/jobs`).then(r => r.json()).then(setJobs).catch(() => setJobs([]))
    }
  }, [agentId, agent])

  if (loading || !agent) {
    return (
      <div className="p-4 md:p-6 space-y-6">
        <div className="flex items-center gap-4">
          <Button variant="ghost" onClick={() => window.history.back()} className="gap-2">
            <ChevronLeft className="h-4 w-4" />
            Back
          </Button>
          <div className="animate-pulse space-y-2">
            <div className="h-8 w-48 bg-trustguard-surface rounded" />
            <div className="h-4 w-96 bg-trustguard-surface rounded" />
          </div>
        </div>
      </div>
    )
  }

  const statusConfig = {
    working: { icon: Activity, color: 'text-trustguard-yellow', bg: 'bg-trustguard-yellow/10', badge: 'info' as const },
    idle: { icon: CheckCircle, color: 'text-trustguard-green', bg: 'bg-trustguard-green/10', badge: 'success' as const },
    error: { icon: XCircle, color: 'text-trustguard-red', bg: 'bg-trustguard-red/10', badge: 'danger' as const },
    offline: { icon: Clock, color: 'text-gray-500', bg: 'bg-gray-500/10', badge: 'outline' as const },
  }

  const config = statusConfig[agent.status as keyof typeof statusConfig] || statusConfig.offline
  const StatusIcon = config.icon

  return (
    <div className="p-4 md:p-6 space-y-6">
      <div className="flex items-center gap-4">
        <Button variant="ghost" onClick={() => window.history.back()} className="gap-2">
          <ChevronLeft className="h-4 w-4" />
          Back to Agents
        </Button>
        <div className="flex-1">
          <h1 className="text-3xl font-bold tracking-tight text-white">{agent.name}</h1>
          <p className="text-trustguard-teal-light mt-1 font-mono">{agent.id}</p>
        </div>
        <div className="flex items-center gap-3">
          <Badge variant={config.badge} size="lg" dot className="gap-2">
            <StatusIcon className={cn('h-4 w-4', config.color)} />
            {agent.status}
          </Badge>
          <Button variant="outline" onClick={refresh} disabled={loading} className="gap-2">
            <RefreshCw className={cn('h-4 w-4', loading && 'animate-spin')} />
            Refresh
          </Button>
        </div>
      </div>

      {/* Overview Stats */}
      <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-4">
        <Card variant="elevated" padding="md">
          <CardContent className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-trustguard-teal/10">
              <Cpu className="h-5 w-5 text-trustguard-teal" />
            </div>
            <div>
              <p className="text-xs text-gray-400">CPU</p>
              <p className="font-mono text-xl font-bold text-white">{agent.resources?.cpu_percent?.toFixed(1) || '0'}%</p>
            </div>
          </CardContent>
        </Card>
        <Card variant="elevated" padding="md">
          <CardContent className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-trustguard-yellow/10">
              <MemoryStick className="h-5 w-5 text-trustguard-yellow" />
            </div>
            <div>
              <p className="text-xs text-gray-400">Memory</p>
              <p className="font-mono text-xl font-bold text-white">{formatBytes((agent.resources?.memory_mb || 0) * 1024 * 1024)}</p>
            </div>
          </CardContent>
        </Card>
        <Card variant="elevated" padding="md">
          <CardContent className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-trustguard-green/10">
              <Network className="h-5 w-5 text-trustguard-green" />
            </div>
            <div>
              <p className="text-xs text-gray-400">Network I/O</p>
              <p className="font-mono text-xl font-bold text-white">
                {formatBytes((agent.resources?.network_mbps || 0) * 1024 * 1024)}
              </p>
            </div>
          </CardContent>
        </Card>
        <Card variant="elevated" padding="md">
          <CardContent className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-trustguard-red/10">
              <HardDrive className="h-5 w-5 text-trustguard-red" />
            </div>
            <div>
              <p className="text-xs text-gray-400">Disk I/O</p>
              <p className="font-mono text-xl font-bold text-white">
                N/A
              </p>
            </div>
          </CardContent>
        </Card>
        <Card variant="elevated" padding="md">
          <CardContent className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-trustguard-purple/10">
              <Zap className="h-5 w-5 text-trustguard-purple" />
            </div>
            <div>
              <p className="text-xs text-gray-400">Uptime</p>
              <p className="font-mono text-xl font-bold text-white">{formatDuration((agent.uptime_seconds || 0) * 1000)}</p>
            </div>
          </CardContent>
        </Card>
        <Card variant="elevated" padding="md">
          <CardContent className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-trustguard-orange/10">
              <TrendingUp className="h-5 w-5 text-trustguard-orange" />
            </div>
            <div>
              <p className="text-xs text-gray-400">Jobs Done</p>
              <p className="font-mono text-xl font-bold text-white">{agent.stats?.jobs_completed || 0}</p>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Tabs */}
      <Tabs defaultTab={activeTab} onValueChange={(tab: string) => setActiveTab(tab as "overview" | "jobs" | "metrics" | "logs")}>
        <TabsList className="grid w-full grid-cols-4">
          <Tab value="overview"><List className="h-4 w-4 mr-2" />Overview</Tab>
          <Tab value="jobs"><Terminal className="h-4 w-4 mr-2" />Jobs</Tab>
          <Tab value="metrics"><TrendingUp className="h-4 w-4 mr-2" />Metrics</Tab>
          <Tab value="logs"><Download className="h-4 w-4 mr-2" />Logs</Tab>
        </TabsList>

        <TabPanel value="overview" className="space-y-6">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <Card variant="elevated" padding="lg">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Settings className="h-5 w-5" />
                  Configuration
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <dl className="space-y-3">
                  {[
                    ['Type', agent.type || 'specialist'],
                    ['Version', agent.version || '1.0.0'],
                    ['Department', agent.department || 'N/A'],
                    ['Last Heartbeat', agent.last_heartbeat ? formatRelativeTime(agent.last_heartbeat) : 'Never'],
                    ['Registered', agent.created_at ? formatRelativeTime(agent.created_at) : 'Unknown'],
                  ].map(([label, value], i) => (
                    <div key={i} className="flex justify-between py-2 border-b border-trustguard-border last:border-0">
                      <dt className="text-gray-400">{label}</dt>
                      <dd className="font-mono text-white">{value}</dd>
                    </div>
                  ))}
                </dl>
              </CardContent>
            </Card>
            <Card variant="elevated" padding="lg">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Bot className="h-5 w-5" />
                  Capabilities
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="flex flex-wrap gap-2">
                  {agent.capabilities.length > 0 ? (
                    agent.capabilities.map((cap) => (
                      <Badge key={cap} variant="outline" size="sm">{cap}</Badge>
                    ))
                  ) : (
                    <span className="text-gray-500 text-sm">No capabilities listed</span>
                  )}
                </div>
              </CardContent>
            </Card>
          </div>

          <Card variant="elevated" padding="lg">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Cpu className="h-5 w-5" />
                Resource Usage
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div className="p-4 rounded-xl bg-trustguard-surface border border-trustguard-border">
                  <p className="text-xs text-gray-400">CPU Usage</p>
                  <p className="font-mono text-2xl font-bold text-trustguard-teal">{agent.resources?.cpu_percent?.toFixed(1) || '0'}%</p>
                </div>
                <div className="p-4 rounded-xl bg-trustguard-surface border border-trustguard-border">
                  <p className="text-xs text-gray-400">Memory</p>
                  <p className="font-mono text-2xl font-bold text-trustguard-yellow">{formatBytes((agent.resources?.memory_mb || 0) * 1024 * 1024)}</p>
                </div>
                <div className="p-4 rounded-xl bg-trustguard-surface border border-trustguard-border">
                  <p className="text-xs text-gray-400">GPU</p>
                  <p className="font-mono text-2xl font-bold text-trustguard-green">{agent.resources?.gpu_percent?.toFixed(1) || '0'}%</p>
                </div>
                <div className="p-4 rounded-xl bg-trustguard-surface border border-trustguard-border">
                  <p className="text-xs text-gray-400">Network</p>
                  <p className="font-mono text-2xl font-bold text-trustguard-purple">{agent.resources?.network_mbps || '0'} MB/s</p>
                </div>
              </div>
            </CardContent>
          </Card>
        </TabPanel>

        <TabPanel value="jobs" className="space-y-4">
          <Card variant="elevated" padding="none">
            <CardHeader className="p-6 border-b border-trustguard-border">
              <CardTitle className="flex items-center gap-2">
                <Terminal className="h-5 w-5" />
                Recent Jobs
              </CardTitle>
            </CardHeader>
            <CardContent className="p-6 pt-0">
              {jobs.length === 0 ? (
                <div className="text-center py-8 text-gray-500">No jobs found</div>
              ) : (
                <div className="space-y-2">
                  {jobs.slice(0, 20).map((job: any) => (
                    <div
                      key={job.id || job.job_id}
                      className="flex items-center justify-between p-3 rounded-xl bg-trustguard-surface border border-trustguard-border"
                    >
                      <div className="flex items-center gap-3">
                        <div className={cn('w-2 h-2 rounded-full', job.status === 'completed' && 'bg-trustguard-green', job.status === 'failed' && 'bg-trustguard-red', job.status === 'active' && 'bg-trustguard-yellow animate-pulse', job.status === 'queued' && 'bg-trustguard-teal')} />
                        <div>
                          <p className="font-mono text-sm font-bold text-white">{job.id || job.job_id}</p>
                          <p className="text-xs text-gray-400">{job.media_type || job.mediaType} • {job.status}</p>
                        </div>
                      </div>
                      <Badge
                        variant={job.status === 'completed' ? 'success' : job.status === 'failed' ? 'danger' : job.status === 'active' ? 'info' : 'outline'}
                        size="sm"
                      >
                        {job.status}
                      </Badge>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        </TabPanel>

        <TabPanel value="metrics" className="space-y-4">
          <Card variant="elevated" padding="lg">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <TrendingUp className="h-5 w-5" />
                Performance Metrics
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div className="p-4 rounded-xl bg-trustguard-surface border border-trustguard-border">
                  <p className="text-xs text-gray-400">Avg Duration</p>
                  <p className="font-mono text-2xl font-bold text-trustguard-teal">{agent.stats?.avg_duration_ms ? formatDuration(agent.stats.avg_duration_ms) : '0ms'}</p>
                </div>
                <div className="p-4 rounded-xl bg-trustguard-surface border border-trustguard-border">
                  <p className="text-xs text-gray-400">Success Rate</p>
                  <p className="font-mono text-2xl font-bold text-trustguard-green">
                    {agent.stats?.jobs_completed && agent.stats?.jobs_failed
                      ? `${((agent.stats.jobs_completed / (agent.stats.jobs_completed + agent.stats.jobs_failed)) * 100).toFixed(1)}%`
                      : '100%'}
                  </p>
                </div>
                <div className="p-4 rounded-xl bg-trustguard-surface border border-trustguard-border">
                  <p className="text-xs text-gray-400">Jobs Completed</p>
                  <p className="font-mono text-2xl font-bold text-white">{agent.stats?.jobs_completed || 0}</p>
                </div>
                <div className="p-4 rounded-xl bg-trustguard-surface border border-trustguard-border">
                  <p className="text-xs text-gray-400">Jobs Failed</p>
                  <p className="font-mono text-2xl font-bold text-trustguard-red">{agent.stats?.jobs_failed || 0}</p>
                </div>
              </div>
            </CardContent>
          </Card>

          <Card variant="elevated" padding="lg">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Activity className="h-5 w-5" />
                Real-time Metrics
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div className="p-4 rounded-xl bg-trustguard-surface border border-trustguard-border">
                  <p className="text-xs text-gray-400">Current CPU</p>
                  <p className="font-mono text-2xl font-bold text-trustguard-teal">{agent.resources?.cpu_percent?.toFixed(1) || '0'}%</p>
                </div>
                <div className="p-4 rounded-xl bg-trustguard-surface border border-trustguard-border">
                  <p className="text-xs text-gray-400">Current Memory</p>
                  <p className="font-mono text-2xl font-bold text-trustguard-yellow">{formatBytes((agent.resources?.memory_mb || 0) * 1024 * 1024)}</p>
                </div>
                <div className="p-4 rounded-xl bg-trustguard-surface border border-trustguard-border">
                  <p className="text-xs text-gray-400">Current GPU</p>
                  <p className="font-mono text-2xl font-bold text-trustguard-green">{agent.resources?.gpu_percent?.toFixed(1) || '0'}%</p>
                </div>
                <div className="p-4 rounded-xl bg-trustguard-surface border border-trustguard-border">
                  <p className="text-xs text-gray-400">Network</p>
                  <p className="font-mono text-2xl font-bold text-trustguard-purple">{agent.resources?.network_mbps || '0'} MB/s</p>
                </div>
              </div>
            </CardContent>
          </Card>
        </TabPanel>

        <TabPanel value="logs" className="space-y-4">
          <Card variant="elevated" padding="none">
            <CardHeader className="p-6 border-b border-trustguard-border">
              <div className="flex items-center justify-between">
                <CardTitle className="flex items-center gap-2">
                  <Download className="h-5 w-5" />
                  Activity Logs
                </CardTitle>
                <Button variant="ghost" size="sm" onClick={() => setLogs([])}>
                  <RefreshCw className="h-4 w-4 mr-1" />
                  Clear
                </Button>
              </div>
            </CardHeader>
            <CardContent className="p-6 pt-0">
              {logs.length === 0 ? (
                <div className="text-center py-8 text-gray-500">No logs available</div>
              ) : (
                <div className="max-h-96 overflow-y-auto font-mono text-sm space-y-1">
                  {logs.slice(-100).map((log, i) => (
                    <div key={i} className="text-gray-300 border-l-2 border-trustguard-teal/30 pl-3 py-1">
                      {log}
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        </TabPanel>
      </Tabs>
    </div>
  )
}