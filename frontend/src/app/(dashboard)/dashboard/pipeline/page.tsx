'use client'

import { usePipeline } from '@/hooks/usePipeline'
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { Select, SelectTrigger, SelectValue, SelectContent, SelectItem } from '@/components/ui/Select'
import { Tabs, TabsList, TabsTrigger, TabsContent } from '@/components/ui/Tabs'
import { cn, formatDuration, formatRelativeTime } from '@/lib/utils'
import {
  Zap,
  Shield,
  TrendingUp,
  Clock,
  CheckCircle,
  XCircle,
  Loader2,
  ChevronLeft,
  ChevronRight,
  Play,
  Pause,
  Square,
  Filter,
  Search,
  Download,
  Settings,
  GitBranch,
} from 'lucide-react'
import { useState, useEffect } from 'react'

export default function PipelinePage() {
  const {
    stats,
    activeJobs,
    queuedJobs,
    completedJobs,
    failedJobs,
    allJobs,
    loading,
    submitJob,
    refresh,
    pausePipeline,
    resumePipeline,
    pipelineStatus
  } = usePipeline()

  const [activeTab, setActiveTab] = useState<'active' | 'queued' | 'completed' | 'failed' | 'all'>('active')
  const [searchQuery, setSearchQuery] = useState('')
  const [mediaTypeFilter, setMediaTypeFilter] = useState<string>('all')
  const [statusFilter, setStatusFilter] = useState<string>('all')
  const [page, setPage] = useState(1)
  const pageSize = 20

  const getJobsForTab = () => {
    switch (activeTab) {
      case 'active': return activeJobs
      case 'queued': return queuedJobs
      case 'completed': return completedJobs
      case 'failed': return failedJobs
      default: return allJobs
    }
  }

  const filteredJobs = getJobsForTab()
    .filter(job => {
      if (searchQuery && job.job_id && !job.job_id.toLowerCase().includes(searchQuery.toLowerCase())) return false
      if (mediaTypeFilter !== 'all' && job.media_type !== mediaTypeFilter) return false
      if (statusFilter !== 'all' && job.status !== statusFilter) return false
      return true
    })

  const paginatedJobs = filteredJobs.slice((page - 1) * pageSize, page * pageSize)
  const totalPages = Math.ceil(filteredJobs.length / pageSize)

  const statusBadgeConfig: Record<string, { variant: 'success' | 'danger' | 'info' | 'warning' | 'outline'; icon: any }> = {
    completed: { variant: 'success', icon: CheckCircle },
    failed: { variant: 'danger', icon: XCircle },
    active: { variant: 'info', icon: Loader2 },
    queued: { variant: 'warning', icon: Clock },
    pending: { variant: 'outline', icon: Clock },
  }

  return (
    <div className="p-4 md:p-6 space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-white">Pipeline</h1>
          <p className="text-trustguard-teal-light mt-1">Monitor and manage detection jobs</p>
        </div>
        <div className="flex items-center gap-3">
          <Button variant="outline" onClick={refresh} disabled={loading} className="gap-2">
            <Loader2 className={cn('h-4 w-4', loading && 'animate-spin')} />
            Refresh
          </Button>
          <Button onClick={() => submitJob('test-media', 'video')} className="gap-2">
            <Play className="h-4 w-4" />
            Submit Job
          </Button>
        </div>
      </div>

      {/* Pipeline Status & Controls */}
      <Card variant="elevated" padding="md">
        <CardContent className="flex flex-col sm:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-4">
            <div className={cn('p-3 rounded-xl', pipelineStatus === 'running' ? 'bg-trustguard-green/10 border border-trustguard-green/20' : 'bg-trustguard-yellow/10 border border-trustguard-yellow/20')}>
              <div className={cn('w-3 h-3 rounded-full', pipelineStatus === 'running' ? 'bg-trustguard-green animate-pulse' : 'bg-trustguard-yellow')} />
            </div>
            <div>
              <p className="text-sm text-gray-400">Pipeline Status</p>
              <p className="font-bold text-white capitalize">{pipelineStatus}</p>
            </div>
          </div>
          <div className="flex items-center gap-4 text-sm text-gray-400">
            <span className="flex items-center gap-1">
              <Zap className="h-4 w-4" /> Throughput: {stats?.throughput_per_minute?.toFixed(1) || '0'}/min
            </span>
            <span className="flex items-center gap-1">
              <Shield className="h-4 w-4" /> Success Rate: {stats?.success_rate?.toFixed(1) || '0'}%
            </span>
            <span className="flex items-center gap-1">
              <TrendingUp className="h-4 w-4" /> Avg Latency: {stats?.avg_latency_ms ? formatDuration(stats.avg_latency_ms) : '0ms'}
            </span>
          </div>
          <div className="flex items-center gap-2">
            {pipelineStatus === 'running' ? (
              <Button variant="outline" onClick={pausePipeline} className="gap-2">
                <Pause className="h-4 w-4" />
                Pause
              </Button>
            ) : (
              <Button onClick={resumePipeline} className="gap-2">
                <Play className="h-4 w-4" />
                Resume
              </Button>
            )}
            <Button variant="ghost" onClick={() => setActiveTab('all')} className="gap-2">
              <Settings className="h-4 w-4" />
              Settings
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Stats Cards */}
      <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
        {[
          { label: 'Total Jobs', value: stats?.total_jobs || 0, icon: GitBranch, color: 'text-trustguard-teal', bg: 'bg-trustguard-teal/10' },
          { label: 'Active', value: activeJobs.length, icon: Loader2, color: 'text-trustguard-yellow', bg: 'bg-trustguard-yellow/10' },
          { label: 'Queued', value: queuedJobs.length, icon: Clock, color: 'text-trustguard-blue', bg: 'bg-trustguard-blue/10' },
          { label: 'Completed', value: stats?.completed || 0, icon: CheckCircle, color: 'text-trustguard-green', bg: 'bg-trustguard-green/10' },
          { label: 'Failed', value: stats?.failed || 0, icon: XCircle, color: 'text-trustguard-red', bg: 'bg-trustguard-red/10' },
        ].map((stat, i) => (
          <Card key={i} variant="elevated" padding="md">
            <CardContent className="flex items-center gap-3">
              <div className={cn('p-2 rounded-lg', stat.bg)}>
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

      {/* Tabs & Filters */}
      <Card variant="outlined" padding="md">
        <div className="flex flex-col lg:flex-row gap-4">
          <Tabs value={activeTab} onValueChange={(tab: string) => setActiveTab(tab as "active" | "queued" | "completed" | "failed" | "all")}>
            <TabsList className="grid grid-cols-5">
              <TabsTrigger value="active">
                <Loader2 className="h-4 w-4 mr-1" /> Active <span className="ml-1 px-1.5 py-0.5 text-xs bg-trustguard-yellow/20 text-trustguard-yellow rounded">{activeJobs.length}</span>
              </TabsTrigger>
              <TabsTrigger value="queued">
                <Clock className="h-4 w-4 mr-1" /> Queued <span className="ml-1 px-1.5 py-0.5 text-xs bg-trustguard-blue/20 text-trustguard-blue rounded">{queuedJobs.length}</span>
              </TabsTrigger>
              <TabsTrigger value="completed">
                <CheckCircle className="h-4 w-4 mr-1" /> Completed <span className="ml-1 px-1.5 py-0.5 text-xs bg-trustguard-green/20 text-trustguard-green rounded">{stats?.completed || 0}</span>
              </TabsTrigger>
              <TabsTrigger value="failed">
                <XCircle className="h-4 w-4 mr-1" /> Failed <span className="ml-1 px-1.5 py-0.5 text-xs bg-trustguard-red/20 text-trustguard-red rounded">{stats?.failed || 0}</span>
              </TabsTrigger>
              <TabsTrigger value="all">
                <GitBranch className="h-4 w-4 mr-1" /> All <span className="ml-1 px-1.5 py-0.5 text-xs bg-gray-500/20 text-gray-400 rounded">{allJobs.length}</span>
              </TabsTrigger>
            </TabsList>
          </Tabs>

          <div className="flex items-center gap-2 lg:ml-auto">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-gray-500" />
              <Input
                placeholder="Search job ID..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="pl-10 w-64"
              />
            </div>
            <Select value={mediaTypeFilter} onValueChange={setMediaTypeFilter}>
              <SelectTrigger className="w-40"><SelectValue placeholder="Media Type" /></SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All Types</SelectItem>
                <SelectItem value="video">Video</SelectItem>
                <SelectItem value="audio">Audio</SelectItem>
                <SelectItem value="image">Image</SelectItem>
                <SelectItem value="text">Text</SelectItem>
              </SelectContent>
            </Select>
            <Select value={statusFilter} onValueChange={setStatusFilter}>
              <SelectTrigger className="w-36"><SelectValue placeholder="Status" /></SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All</SelectItem>
                <SelectItem value="active">Active</SelectItem>
                <SelectItem value="queued">Queued</SelectItem>
                <SelectItem value="completed">Completed</SelectItem>
                <SelectItem value="failed">Failed</SelectItem>
                <SelectItem value="pending">Pending</SelectItem>
              </SelectContent>
            </Select>
            <Button variant="ghost" size="icon">
              <Download className="h-4 w-4" />
            </Button>
          </div>
        </div>
      </Card>

      {/* Jobs Table */}
      <Card variant="elevated" padding="none">
        <CardContent className="p-0">
          {loading ? (
            <div className="p-8 text-center text-gray-500">Loading jobs...</div>
          ) : filteredJobs.length === 0 ? (
            <div className="p-8 text-center text-gray-500">No jobs found</div>
          ) : (
            <>
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead>
                    <tr className="border-b border-trustguard-border bg-trustguard-surface/50">
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Job ID</th>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Media</th>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Stage</th>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Status</th>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Progress</th>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Duration</th>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Started</th>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Result</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-trustguard-border">
                    {paginatedJobs.map((job) => {
                      const statusConfig = statusBadgeConfig[job.status] || { variant: 'outline', icon: Clock }
                      const StatusIcon = statusConfig.icon
                      return (
                        <tr key={job.job_id || job.id} className="hover:bg-trustguard-surface/50 transition-colors">
                          <td className="px-4 py-3 font-mono text-sm text-white">{job.job_id || job.id}</td>
                          <td className="px-4 py-3">
                            <Badge variant="outline" size="sm">{job.media_type}</Badge>
                          </td>
                          <td className="px-4 py-3 text-sm text-gray-300">{job.stage}</td>
                          <td className="px-4 py-3">
                            <Badge variant={statusConfig.variant} size="sm" className="gap-1" dot>
                              <StatusIcon className="h-3 w-3" />
                              {job.status}
                            </Badge>
                          </td>
                          <td className="px-4 py-3">
                            <div className="w-32 h-2 bg-trustguard-border rounded-full overflow-hidden">
                              <div
                                className="h-full transition-all duration-300"
                                style={{
                                  width: `${job.progress * 100}%`,
                                  background: job.status === 'completed' ? '#00ff88' :
                                             job.status === 'failed' ? '#ff4444' :
                                             job.status === 'active' ? '#ffaa00' : '#00aaff'
                                }}
                              />
                            </div>
                          </td>
                          <td className="px-4 py-3 font-mono text-sm text-gray-300">
                            {job.duration_ms ? formatDuration(job.duration_ms) :
                             job.started_at && job.completed_at ? formatDuration(new Date(job.completed_at).getTime() - new Date(job.started_at).getTime()) : '-'}
                          </td>
                          <td className="px-4 py-3 text-sm text-gray-400">
                            {job.started_at ? formatRelativeTime(job.started_at) : '-'}
                          </td>
                          <td className="px-4 py-3">
                            {job.detection && (
                              <div className="flex items-center gap-2">
                                <Badge
                                  variant={job.detection.label === 'authentic' ? 'success' : 'danger'}
                                  size="sm"
                                >
                                  {job.detection.label}
                                </Badge>
                                <span className="text-xs text-gray-400 font-mono">
                                  {Math.round(job.detection.confidence * 100)}%
                                </span>
                              </div>
                            )}
                            {job.results?.error && (
                              <span className="text-xs text-trustguard-red">{job.results.error}</span>
                            )}
                            {!job.detection && !job.results?.error && job.status !== 'active' && job.status !== 'queued' && (
                              <span className="text-xs text-gray-500">-</span>
                            )}
                          </td>
                        </tr>
                      )
                    })}
                  </tbody>
                </table>
              </div>

              {/* Pagination */}
              {totalPages > 1 && (
                <div className="px-4 py-3 border-t border-trustguard-border flex items-center justify-between">
                  <p className="text-sm text-gray-400">
                    Showing {(page - 1) * pageSize + 1} to {Math.min(page * pageSize, filteredJobs.length)} of {filteredJobs.length} jobs
                  </p>
                  <div className="flex items-center gap-2">
                    <Button variant="ghost" size="sm" onClick={() => setPage(p => Math.max(1, p - 1))} disabled={page === 1}>
                      <ChevronLeft className="h-4 w-4" />
                    </Button>
                    {Array.from({ length: Math.min(5, totalPages) }, (_, i) => {
                      let pageNum
                      if (totalPages <= 5) pageNum = i + 1
                      else if (page <= 3) pageNum = i + 1
                      else if (page >= totalPages - 2) pageNum = totalPages - 4 + i
                      else pageNum = page - 2 + i

                      return (
                        <Button
                          key={pageNum}
                          variant={page === pageNum ? 'outline' : 'ghost'}
                          size="sm"
                          onClick={() => setPage(pageNum)}
                          className="min-w-[36px]"
                        >
                          {pageNum}
                        </Button>
                      )
                    })}
                    <Button variant="ghost" size="sm" onClick={() => setPage(p => Math.min(totalPages, p + 1))} disabled={page === totalPages}>
                      <ChevronRight className="h-4 w-4" />
                    </Button>
                  </div>
                </div>
              )}
            </>
          )}
        </CardContent>
      </Card>
    </div>
  )
}