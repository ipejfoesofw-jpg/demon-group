'use client'

import { usePipeline } from '@/hooks/usePipeline'
import { useAgents } from '@/hooks/useAgents'
import { Card, CardHeader, CardTitle, CardContent, CardFooter } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { cn, formatDuration } from '@/lib/utils'
import {
  Brain,
  Shield,
  TrendingUp,
  Zap,
  Users,
  GitBranch,
  Activity,
  CheckCircle,
  XCircle,
  Clock,
} from 'lucide-react'

export default function DashboardPage() {
  const { stats, activeJobs, queuedJobs, completedJobs, failedJobs, loading, submitJob } = usePipeline()
  const { agents } = useAgents()

  const workingAgents = agents.filter((a) => a.status === 'working').length
  const idleAgents = agents.filter((a) => a.status === 'idle').length
  const errorAgents = agents.filter((a) => a.status === 'error').length

  const statCards = [
    {
      icon: Brain,
      label: 'Total Jobs',
      value: stats?.total_jobs || 0,
      color: 'text-trustguard-yellow',
      bg: 'bg-trustguard-yellow/10',
      border: 'border-trustguard-yellow/20',
    },
    {
      icon: Shield,
      label: 'Completed',
      value: stats?.completed || 0,
      color: 'text-trustguard-green',
      bg: 'bg-trustguard-green/10',
      border: 'border-trustguard-green/20',
    },
    {
      icon: XCircle,
      label: 'Failed',
      value: stats?.failed || 0,
      color: 'text-trustguard-red',
      bg: 'bg-trustguard-red/10',
      border: 'border-trustguard-red/20',
    },
    {
      icon: TrendingUp,
      label: 'Avg Duration',
      value: stats?.avg_duration ? formatDuration(stats.avg_duration * 1000) : '0ms',
      color: 'text-trustguard-teal',
      bg: 'bg-trustguard-teal/10',
      border: 'border-trustguard-teal/20',
    },
  ]

  const agentStatusCards = [
    { label: 'Working', value: workingAgents, icon: Activity, color: 'text-trustguard-yellow', bg: 'bg-trustguard-yellow/10' },
    { label: 'Idle', value: idleAgents, icon: CheckCircle, color: 'text-trustguard-green', bg: 'bg-trustguard-green/10' },
    { label: 'Error', value: errorAgents, icon: XCircle, color: 'text-trustguard-red', bg: 'bg-trustguard-red/10' },
    { label: 'Total', value: agents.length, icon: Users, color: 'text-trustguard-teal', bg: 'bg-trustguard-teal/10' },
  ]

  return (
    <div className="p-4 md:p-6 space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-white">Dashboard</h1>
          <p className="text-trustguard-teal-light mt-1">Real-time pipeline and agent overview</p>
        </div>
        <Button onClick={() => submitJob('test-media', 'video')}>
          <Zap className="h-4 w-4" />
          Submit Test Job
        </Button>
      </div>

      {/* Pipeline Stats */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {statCards.map((stat, i) => (
          <Card key={i} variant="elevated" padding="md">
            <CardContent className="flex items-center gap-4">
              <div className={cn('p-3 rounded-xl', stat.bg, stat.border)}>
                <stat.icon className={cn('h-6 w-6', stat.color)} />
              </div>
              <div>
                <p className="text-sm text-gray-400">{stat.label}</p>
                <p className="font-mono text-2xl font-bold text-white">{stat.value}</p>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Agent Status */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {agentStatusCards.map((stat, i) => (
          <Card key={i} variant="outlined" padding="md">
            <CardContent className="flex items-center gap-3">
              <div className={cn('p-2 rounded-lg', stat.bg)}>
                <stat.icon className={cn('h-5 w-5', stat.color)} />
              </div>
              <div>
                <p className="text-xs text-gray-400">{stat.label}</p>
                <p className="font-mono text-xl font-bold text-white">{stat.value}</p>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Active Jobs & Pipeline */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Active Jobs */}
        <Card variant="elevated" padding="none">
          <CardHeader className="p-6 border-b border-trustguard-border">
            <div className="flex items-center justify-between">
              <CardTitle className="flex items-center gap-2">
                <Activity className="h-5 w-5 text-trustguard-yellow" />
                Active Jobs
              </CardTitle>
              <Badge variant="success" size="sm" dot>{activeJobs.length}</Badge>
            </div>
          </CardHeader>
          <CardContent className="p-6 pt-0">
            {activeJobs.length === 0 ? (
              <div className="text-center py-8 text-gray-500">No active jobs</div>
            ) : (
              <div className="space-y-3 max-h-96 overflow-y-auto">
                {activeJobs.slice(0, 10).map((job) => (
                  <div
                    key={job.job_id}
                    className="flex items-center justify-between p-3 rounded-xl bg-trustguard-surface border border-trustguard-border"
                  >
                    <div className="flex items-center gap-3">
                      <div className="w-2 h-2 rounded-full bg-trustguard-yellow animate-pulse" />
                      <div>
                        <p className="font-mono text-sm font-bold text-white">{job.job_id}</p>
                        <p className="text-xs text-gray-400">{job.stage} • {job.media_type}</p>
                      </div>
                    </div>
                    <div className="flex items-center gap-3">
                      <div className="w-32">
                        <div className="h-2 bg-trustguard-border rounded-full overflow-hidden">
                          <div
                            className="h-full bg-trustguard-yellow"
                            style={{ width: `${job.progress * 100}%` }}
                          />
                        </div>
                      </div>
                      <Badge variant="info" size="sm">{Math.round(job.progress * 100)}%</Badge>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>

        {/* Queued Jobs */}
        <Card variant="elevated" padding="none">
          <CardHeader className="p-6 border-b border-trustguard-border">
            <div className="flex items-center justify-between">
              <CardTitle className="flex items-center gap-2">
                <Clock className="h-5 w-5 text-trustguard-teal" />
                Queued Jobs
              </CardTitle>
              <Badge variant="info" size="sm" dot>{queuedJobs.length}</Badge>
            </div>
          </CardHeader>
          <CardContent className="p-6 pt-0">
            {queuedJobs.length === 0 ? (
              <div className="text-center py-8 text-gray-500">No queued jobs</div>
            ) : (
              <div className="space-y-2 max-h-96 overflow-y-auto">
                {queuedJobs.slice(0, 10).map((job) => (
                  <div
                    key={job.job_id}
                    className="flex items-center justify-between p-3 rounded-xl bg-trustguard-surface border border-trustguard-border"
                  >
                    <div className="flex items-center gap-3">
                      <div className="w-2 h-2 rounded-full bg-trustguard-teal" />
                      <div>
                        <p className="font-mono text-sm font-bold text-white">{job.job_id}</p>
                        <p className="text-xs text-gray-400">{job.media_type} • Priority: {job.priority}</p>
                      </div>
                    </div>
                    <Badge variant="outline" size="sm">Queued</Badge>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Recent Completed & Failed */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card variant="elevated" padding="none">
          <CardHeader className="p-6 border-b border-trustguard-border">
            <CardTitle className="flex items-center gap-2">
              <CheckCircle className="h-5 w-5 text-trustguard-green" />
              Recent Completed
            </CardTitle>
          </CardHeader>
          <CardContent className="p-6 pt-0">
            <div className="space-y-2 max-h-96 overflow-y-auto">
              {completedJobs.slice(0, 10).map((job) => (
                <div
                  key={job.job_id}
                  className="flex items-center justify-between p-3 rounded-xl bg-trustguard-surface border border-trustguard-border"
                >
                  <div className="flex items-center gap-3">
                    <CheckCircle className="h-4 w-4 text-trustguard-green" />
                    <div>
                      <p className="font-mono text-sm font-bold text-white">{job.job_id}</p>
                      <p className="text-xs text-gray-400">
                        {job.detection?.label || 'Completed'} • {job.detection?.confidence ? `${Math.round(job.detection.confidence * 100)}%` : ''}
                      </p>
                    </div>
                    <Badge variant="success" size="sm">Done</Badge>
                  </div>
                </div>
              ))}
              {completedJobs.length === 0 && <div className="text-center py-8 text-gray-500">No completed jobs yet</div>}
            </div>
          </CardContent>
        </Card>

        <Card variant="elevated" padding="none">
          <CardHeader className="p-6 border-b border-trustguard-border">
            <CardTitle className="flex items-center gap-2">
              <XCircle className="h-5 w-5 text-trustguard-red" />
              Recent Failed
            </CardTitle>
          </CardHeader>
          <CardContent className="p-6 pt-0">
            <div className="space-y-2 max-h-96 overflow-y-auto">
              {failedJobs.slice(0, 10).map((job) => (
                <div
                  key={job.job_id}
                  className="flex items-center justify-between p-3 rounded-xl bg-trustguard-surface border border-trustguard-border"
                >
                  <div className="flex items-center gap-3">
                    <XCircle className="h-4 w-4 text-trustguard-red" />
                    <div>
                      <p className="font-mono text-sm font-bold text-white">{job.job_id}</p>
                      <p className="text-xs text-gray-400">{job.results?.error || 'Unknown error'}</p>
                    </div>
                  </div>
                  <Badge variant="danger" size="sm">Failed</Badge>
                </div>
              ))}
              {failedJobs.length === 0 && <div className="text-center py-8 text-gray-500">No failed jobs</div>}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
