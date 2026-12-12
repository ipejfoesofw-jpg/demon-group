'use client'

import { useState } from 'react'
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { Select, SelectTrigger, SelectValue, SelectContent, SelectItem } from '@/components/ui/Select'
import { cn, formatRelativeTime } from '@/lib/utils'
import {
  FolderOpen,
  Shield,
  CheckCircle,
  XCircle,
  Clock,
  Loader2,
  Search,
  Filter,
  Download,
  ChevronLeft,
  ChevronRight,
  FileText,
  Eye,
  Settings,
  AlertTriangle,
} from 'lucide-react'
import Link from 'next/link'

// Mock data - replace with actual hook
const mockInvestigations = [
  {
    id: 'inv-001',
    case_number: 'TG-2024-001',
    title: 'Deepfake Video Analysis - Political Figure',
    status: 'completed',
    priority: 'high',
    media_type: 'video',
    created_at: '2024-01-15T10:30:00Z',
    updated_at: '2024-01-15T14:22:00Z',
    assignee: 'analyst-john',
    detection_result: { label: 'synthetic', confidence: 0.94 },
    evidence_count: 12,
  },
  {
    id: 'inv-002',
    case_number: 'TG-2024-002',
    title: 'Audio Deepfake Detection - CEO Voice Clone',
    status: 'in_progress',
    priority: 'critical',
    media_type: 'audio',
    created_at: '2024-01-16T08:15:00Z',
    updated_at: '2024-01-16T12:00:00Z',
    assignee: 'analyst-sarah',
    detection_result: null,
    evidence_count: 8,
  },
  {
    id: 'inv-003',
    case_number: 'TG-2024-003',
    title: 'Synthetic Image Campaign - Social Media',
    status: 'queued',
    priority: 'medium',
    media_type: 'image',
    created_at: '2024-01-16T14:00:00Z',
    updated_at: '2024-01-16T14:00:00Z',
    assignee: null,
    detection_result: null,
    evidence_count: 24,
  },
  {
    id: 'inv-004',
    case_number: 'TG-2024-004',
    title: 'Text Generation Attribution - Phishing Email',
    status: 'failed',
    priority: 'low',
    media_type: 'text',
    created_at: '2024-01-14T16:45:00Z',
    updated_at: '2024-01-14T17:10:00Z',
    assignee: 'analyst-mike',
    detection_result: { label: 'authentic', confidence: 0.67 },
    evidence_count: 3,
  },
  {
    id: 'inv-005',
    case_number: 'TG-2024-005',
    title: 'Multi-modal Deepfake - Video + Audio Sync',
    status: 'completed',
    priority: 'high',
    media_type: 'video',
    created_at: '2024-01-13T09:00:00Z',
    updated_at: '2024-01-13T18:30:00Z',
    assignee: 'analyst-john',
    detection_result: { label: 'synthetic', confidence: 0.98 },
    evidence_count: 18,
  },
]

export default function InvestigationsPage() {
  const [searchQuery, setSearchQuery] = useState('')
  const [statusFilter, setStatusFilter] = useState<string>('all')
  const [priorityFilter, setPriorityFilter] = useState<string>('all')
  const [mediaTypeFilter, setMediaTypeFilter] = useState<string>('all')
  const [page, setPage] = useState(1)
  const pageSize = 15

  const filteredInvestigations = mockInvestigations
    .filter(inv => {
      if (searchQuery && !inv.case_number.toLowerCase().includes(searchQuery.toLowerCase()) &&
          !inv.title.toLowerCase().includes(searchQuery.toLowerCase())) return false
      if (statusFilter !== 'all' && inv.status !== statusFilter) return false
      if (priorityFilter !== 'all' && inv.priority !== priorityFilter) return false
      if (mediaTypeFilter !== 'all' && inv.media_type !== mediaTypeFilter) return false
      return true
    })
    .sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime())

  const paginatedInvestigations = filteredInvestigations.slice((page - 1) * pageSize, page * pageSize)
  const totalPages = Math.ceil(filteredInvestigations.length / pageSize)

  const statusConfig = {
    completed: { icon: CheckCircle, color: 'text-trustguard-green', bg: 'bg-trustguard-green/10', badge: 'success' as const, label: 'Completed' },
    in_progress: { icon: Loader2, color: 'text-trustguard-yellow', bg: 'bg-trustguard-yellow/10', badge: 'info' as const, label: 'In Progress' },
    queued: { icon: Clock, color: 'text-trustguard-blue', bg: 'bg-trustguard-blue/10', badge: 'warning' as const, label: 'Queued' },
    failed: { icon: XCircle, color: 'text-trustguard-red', bg: 'bg-trustguard-red/10', badge: 'danger' as const, label: 'Failed' },
  }

  const priorityConfig = {
    critical: { color: 'text-trustguard-red', bg: 'bg-trustguard-red/10' },
    high: { color: 'text-trustguard-orange', bg: 'bg-trustguard-orange/10' },
    medium: { color: 'text-trustguard-yellow', bg: 'bg-trustguard-yellow/10' },
    low: { color: 'text-trustguard-green', bg: 'bg-trustguard-green/10' },
  }

  const mediaIcons: Record<string, any> = {
    video: '🎬',
    audio: '🎵',
    image: '🖼️',
    text: '📝',
  }

  return (
    <div className="p-4 md:p-6 space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-white">Investigations</h1>
          <p className="text-trustguard-teal-light mt-1">Case management and forensic analysis</p>
        </div>
        <div className="flex items-center gap-3">
          <Button variant="outline" className="gap-2">
            <Download className="h-4 w-4" />
            Export Report
          </Button>
          <Button className="gap-2">
            <FolderOpen className="h-4 w-4" />
            New Case
          </Button>
        </div>
      </div>

      {/* Stats Summary */}
      <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
        {[
          { label: 'Total Cases', value: mockInvestigations.length, icon: FolderOpen, color: 'text-trustguard-teal' },
          { label: 'Active', value: mockInvestigations.filter(i => i.status === 'in_progress').length, icon: Loader2, color: 'text-trustguard-yellow' },
          { label: 'Completed', value: mockInvestigations.filter(i => i.status === 'completed').length, icon: CheckCircle, color: 'text-trustguard-green' },
          { label: 'Queued', value: mockInvestigations.filter(i => i.status === 'queued').length, icon: Clock, color: 'text-trustguard-blue' },
          { label: 'Critical', value: mockInvestigations.filter(i => i.priority === 'critical').length, icon: AlertTriangle, color: 'text-trustguard-red' },
        ].map((stat, i) => (
          <Card key={i} variant="elevated" padding="md">
            <CardContent className="flex items-center gap-3">
              <div className={cn('p-2 rounded-lg', stat.color.replace('text-', 'bg-').replace('trustguard-', 'trustguard-') + '/10')}>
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

      {/* Filters */}
      <Card variant="outlined" padding="md">
        <div className="flex flex-col lg:flex-row gap-4">
          <div className="relative flex-1">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-gray-500" />
            <Input
              placeholder="Search case number, title, assignee..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-10"
            />
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <Filter className="h-4 w-4 text-gray-500" />
            <Select onValueChange={setStatusFilter} value={statusFilter}>
              <SelectTrigger className="w-40"><SelectValue placeholder="Status" /></SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All Status</SelectItem>
                <SelectItem value="in_progress">In Progress</SelectItem>
                <SelectItem value="completed">Completed</SelectItem>
                <SelectItem value="queued">Queued</SelectItem>
                <SelectItem value="failed">Failed</SelectItem>
              </SelectContent>
            </Select>
            <Select onValueChange={setPriorityFilter} value={priorityFilter}>
              <SelectTrigger className="w-36"><SelectValue placeholder="Priority" /></SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All Priority</SelectItem>
                <SelectItem value="critical">Critical</SelectItem>
                <SelectItem value="high">High</SelectItem>
                <SelectItem value="medium">Medium</SelectItem>
                <SelectItem value="low">Low</SelectItem>
              </SelectContent>
            </Select>
            <Select onValueChange={setMediaTypeFilter} value={mediaTypeFilter}>
              <SelectTrigger className="w-36"><SelectValue placeholder="Media" /></SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All Media</SelectItem>
                <SelectItem value="video">Video</SelectItem>
                <SelectItem value="audio">Audio</SelectItem>
                <SelectItem value="image">Image</SelectItem>
                <SelectItem value="text">Text</SelectItem>
              </SelectContent>
            </Select>
          </div>
        </div>
      </Card>

      {/* Investigations Table */}
      <Card variant="elevated" padding="none">
        <CardContent className="p-0">
          {filteredInvestigations.length === 0 ? (
            <div className="p-8 text-center text-gray-500">No investigations found</div>
          ) : (
            <>
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead>
                    <tr className="border-b border-trustguard-border bg-trustguard-surface/50">
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Case #</th>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Title</th>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Media</th>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Status</th>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Priority</th>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Detection</th>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Evidence</th>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Assignee</th>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Updated</th>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-trustguard-border">
                    {paginatedInvestigations.map((inv) => {
                      const sConfig = statusConfig[inv.status as keyof typeof statusConfig]
                      const pConfig = priorityConfig[inv.priority as keyof typeof priorityConfig]
                      const StatusIcon = sConfig.icon
                      return (
                        <tr key={inv.id} className="hover:bg-trustguard-surface/50 transition-colors">
                          <td className="px-4 py-3 font-mono text-sm text-trustguard-teal">{inv.case_number}</td>
                          <td className="px-4 py-3">
                            <Link href={`/investigations/${inv.id}`} className="font-medium text-white hover:text-trustguard-teal transition-colors">
                              {inv.title}
                            </Link>
                          </td>
                          <td className="px-4 py-3 text-center text-2xl">{mediaIcons[inv.media_type] || '📄'}</td>
                          <td className="px-4 py-3">
                            <Badge variant={sConfig.badge} className="gap-1" dot>
                              <StatusIcon className={cn('h-3 w-3', sConfig.color)} />
                              {sConfig.label}
                            </Badge>
                          </td>
                          <td className="px-4 py-3">
                            <Badge variant="outline" className={cn('text-capitalize', pConfig.color, pConfig.bg)}>
                              {inv.priority}
                            </Badge>
                          </td>
                          <td className="px-4 py-3">
                            {inv.detection_result ? (
                              <div className="flex items-center gap-2">
                                <Badge 
                                  variant={inv.detection_result.label === 'synthetic' ? 'danger' : 'success'} 
                                  size="sm"
                                >
                                  {inv.detection_result.label}
                                </Badge>
                                <span className="text-xs text-gray-400 font-mono">
                                  {Math.round(inv.detection_result.confidence * 100)}%
                                </span>
                              </div>
                            ) : (
                              <span className="text-xs text-gray-500">Pending</span>
                            )}
                          </td>
                          <td className="px-4 py-3 text-center font-mono text-gray-300">{inv.evidence_count}</td>
                          <td className="px-4 py-3 text-sm text-gray-300">{inv.assignee || '<unassigned>'}</td>
                          <td className="px-4 py-3 text-sm text-gray-400">{formatRelativeTime(inv.updated_at)}</td>
                          <td className="px-4 py-3">
                            <div className="flex items-center gap-1">
                              <Link href={`/investigations/${inv.id}`} className="p-2 rounded-lg hover:bg-trustguard-surface transition-colors" title="View">
                                <Eye className="h-4 w-4 text-gray-400 hover:text-white" />
                              </Link>
                              <Button variant="ghost" size="icon" className="p-2" title="Report">
                                <FileText className="h-4 w-4 text-gray-400 hover:text-white" />
                              </Button>
                              <Button variant="ghost" size="icon" className="p-2" title="Settings">
                                <Settings className="h-4 w-4 text-gray-400 hover:text-white" />
                              </Button>
                            </div>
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
                    Showing {(page - 1) * pageSize + 1} to {Math.min(page * pageSize, filteredInvestigations.length)} of {filteredInvestigations.length} cases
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
