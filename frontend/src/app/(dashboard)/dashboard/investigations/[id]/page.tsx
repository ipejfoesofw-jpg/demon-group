'use client'

import { useParams } from 'next/navigation'
import { Card, CardHeader, CardTitle, CardContent, CardFooter } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { Tabs, TabsList, Tab, TabPanel } from '@/components/ui/Tabs'
import { cn, formatRelativeTime, formatBytes } from '@/lib/utils'
import {
  FolderOpen,
  Shield,
  CheckCircle,
  XCircle,
  Clock,
  Loader2,
  FileText,
  Eye,
  Settings,
  AlertTriangle,
  Download,
  Upload,
  Share2,
  ChevronLeft,
  Hash,
  Layers,
  Key,
  Stamp,
  Search,
  Filter,
  Activity,
  Microscope,
  Camera,
  Music,
  Image,
  FileText as FileTextIcon,
  ChevronRight,
} from 'lucide-react'
import Link from 'next/link'
import { useState, useEffect } from 'react'

// Mock data - replace with actual API calls
const mockInvestigation = {
  id: 'inv-001',
  case_number: 'TG-2024-001',
  title: 'Deepfake Video Analysis - Political Figure',
  description: 'Investigation into a suspected deepfake video circulating on social media platforms showing a political figure making controversial statements. The video was flagged by automated detection systems and reported by multiple users.',
  status: 'completed',
  priority: 'high',
  media_type: 'video',
  created_at: '2024-01-15T10:30:00Z',
  updated_at: '2024-01-15T14:22:00Z',
  completed_at: '2024-01-15T14:22:00Z',
  assignee: 'analyst-john',
  detection_result: { 
    label: 'synthetic', 
    confidence: 0.94,
    provider: 'Reality Defender',
    model_version: 'v3.2.1',
    processing_time_ms: 12450,
  },
  evidence: [
    { id: 'ev-001', name: 'original_video.mp4', type: 'video', size: 15728640, hash: 'a1b2c3d4e5f6...', uploaded_at: '2024-01-15T10:35:00Z', description: 'Original uploaded video file' },
    { id: 'ev-002', name: 'frame_analysis.json', type: 'json', size: 2048576, hash: 'f6e5d4c3b2a1...', uploaded_at: '2024-01-15T11:00:00Z', description: 'Frame-by-frame analysis results' },
    { id: 'ev-003', name: 'audio_track.wav', type: 'audio', size: 5242880, hash: 'b2a1f6e5d4c3...', uploaded_at: '2024-01-15T11:15:00Z', description: 'Extracted audio track' },
    { id: 'ev-004', name: 'metadata_report.pdf', type: 'pdf', size: 1024000, hash: 'c3b2a1f6e5d4...', uploaded_at: '2024-01-15T11:30:00Z', description: 'File metadata and EXIF data' },
    { id: 'ev-005', name: 'detection_results.json', type: 'json', size: 512000, hash: 'd4c3b2a1f6e5...', uploaded_at: '2024-01-15T12:00:00Z', description: 'Multi-provider detection results' },
    { id: 'ev-006', name: 'consensus_report.pdf', type: 'pdf', size: 2048000, hash: 'e5d4c3b2a1f6...', uploaded_at: '2024-01-15T13:00:00Z', description: 'Consensus analysis report' },
    { id: 'ev-007', name: 'attestation.jwt', type: 'jwt', size: 4096, hash: 'f6e5d4c3b2a1...', uploaded_at: '2024-01-15T14:00:00Z', description: 'Cryptographic attestation token' },
    { id: 'ev-008', name: 'final_report.pdf', type: 'pdf', size: 3145728, hash: 'a1b2c3d4e5f6...', uploaded_at: '2024-01-15T14:22:00Z', description: 'Final investigation report' },
  ],
  timeline: [
    { timestamp: '2024-01-15T10:30:00Z', event: 'Case created', details: 'Investigation initiated from automated alert', actor: 'system' },
    { timestamp: '2024-01-15T10:35:00Z', event: 'Evidence uploaded', details: 'Original video file uploaded', actor: 'analyst-john' },
    { timestamp: '2024-01-15T11:00:00Z', event: 'Analysis started', details: 'Frame extraction and analysis begun', actor: 'system' },
    { timestamp: '2024-01-15T11:15:00Z', event: 'Audio extracted', details: 'Audio track separated for independent analysis', actor: 'system' },
    { timestamp: '2024-01-15T11:30:00Z', event: 'Metadata analysis', details: 'EXIF and file metadata analyzed', actor: 'analyst-john' },
    { timestamp: '2024-01-15T12:00:00Z', event: 'Detection complete', details: 'Multi-provider detection results received', actor: 'system' },
    { timestamp: '2024-01-15T13:00:00Z', event: 'Consensus reached', details: '94% confidence synthetic classification', actor: 'system' },
    { timestamp: '2024-01-15T14:00:00Z', event: 'Attestation generated', details: 'Cryptographic attestation token created', actor: 'system' },
    { timestamp: '2024-01-15T14:22:00Z', event: 'Case closed', details: 'Final report generated and case marked complete', actor: 'analyst-john' },
  ],
  providers: [
    { name: 'Reality Defender', result: 'synthetic', confidence: 0.96, latency_ms: 8200 },
    { name: 'Pindrop', result: 'synthetic', confidence: 0.91, latency_ms: 5400 },
    { name: 'Hive Moderation', result: 'synthetic', confidence: 0.94, latency_ms: 3100 },
    { name: 'Sensity', result: 'synthetic', confidence: 0.95, latency_ms: 4800 },
    { name: 'Microsoft Video Authenticator', result: 'synthetic', confidence: 0.93, latency_ms: 6200 },
  ],
  attestation: {
    token: 'eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9.eyJjYXNlX251bWJlciI6IlRHLTIwMjQtMDAxIiwiZGV0ZWN0aW9uIjoic3ludGhldGljIiwiY29uZmlkZW5jZSI6MC45NCwidGltZXN0YW1wIjoiMjAyNC0wMS0xNVQxNDoyMjowMFoiLCJpc3N1ZXIiOiJUcnVzdEd1YXJkIEFJIiwic2lnbmF0dXJlIjoiYWJjZGVmZ2hpamtsbW5vcCJ9.signature',
    issued_at: '2024-01-15T14:00:00Z',
    expires_at: '2025-01-15T14:00:00Z',
    issuer: 'TrustGuard AI',
    algorithm: 'RS256',
  },
}

const mediaIcons: Record<string, any> = {
  video: Camera,
  audio: Music,
  image: Image,
  text: FileTextIcon,
}

export default function InvestigationDetailPage() {
  const params = useParams()
  const investigationId = params.id as string
  const [activeTab, setActiveTab] = useState<'overview' | 'evidence' | 'timeline' | 'detection' | 'attestation' | 'report'>('overview')
  const [investigation, setInvestigation] = useState<any>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    // Simulate API call
    setTimeout(() => {
      setInvestigation(mockInvestigation)
      setLoading(false)
    }, 300)
  }, [investigationId])

  if (loading || !investigation) {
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

  const sConfig = statusConfig[investigation.status as keyof typeof statusConfig]
  const pConfig = priorityConfig[investigation.priority as keyof typeof priorityConfig]
  const StatusIcon = sConfig.icon
  const MediaIcon = mediaIcons[investigation.media_type] || FileTextIcon

  return (
    <div className="p-4 md:p-6 space-y-6">
      <div className="flex items-center gap-4">
        <Button variant="ghost" onClick={() => window.history.back()} className="gap-2">
          <ChevronLeft className="h-4 w-4" />
          Back to Cases
        </Button>
        <div className="flex-1">
          <div className="flex items-center gap-3 mb-2">
            <MediaIcon className={cn('h-10 w-10', investigation.media_type === 'video' && 'text-trustguard-teal', investigation.media_type === 'audio' && 'text-trustguard-yellow', investigation.media_type === 'image' && 'text-trustguard-purple', investigation.media_type === 'text' && 'text-trustguard-blue')} />
            <div>
              <h1 className="text-3xl font-bold tracking-tight text-white">{investigation.title}</h1>
              <p className="text-trustguard-teal-light font-mono">{investigation.case_number}</p>
            </div>
          </div>
          <p className="text-gray-400 max-w-3xl">{investigation.description}</p>
        </div>
        <div className="flex items-center gap-3">
          <Badge variant={sConfig.badge} size="lg" dot className="gap-2">
            <StatusIcon className={cn('h-4 w-4', sConfig.color)} />
            {sConfig.label}
          </Badge>
          <Badge variant="outline" className={cn('text-capitalize', pConfig.color, pConfig.bg)}>
            {investigation.priority}
          </Badge>
          <Button variant="outline" className="gap-2">
            <Download className="h-4 w-4" />
            Export
          </Button>
          <Button variant="ghost" className="gap-2">
            <Share2 className="h-4 w-4" />
            Share
          </Button>
        </div>
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-4">
        <Card variant="elevated" padding="md">
          <CardContent className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-trustguard-teal/10">
              <Shield className="h-5 w-5 text-trustguard-teal" />
            </div>
            <div>
              <p className="text-xs text-gray-400">Detection</p>
              <p className="font-mono text-xl font-bold text-white capitalize">{investigation.detection_result?.label || 'Pending'}</p>
            </div>
          </CardContent>
        </Card>
        <Card variant="elevated" padding="md">
          <CardContent className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-trustguard-yellow/10">
              <Activity className="h-5 w-5 text-trustguard-yellow" />
            </div>
            <div>
              <p className="text-xs text-gray-400">Confidence</p>
              <p className="font-mono text-xl font-bold text-white">{investigation.detection_result ? `${Math.round(investigation.detection_result.confidence * 100)}%` : 'N/A'}</p>
            </div>
          </CardContent>
        </Card>
        <Card variant="elevated" padding="md">
          <CardContent className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-trustguard-green/10">
              <Hash className="h-5 w-5 text-trustguard-green" />
            </div>
            <div>
              <p className="text-xs text-gray-400">Providers</p>
              <p className="font-mono text-xl font-bold text-white">{investigation.providers?.length || 0}</p>
            </div>
          </CardContent>
        </Card>
        <Card variant="elevated" padding="md">
          <CardContent className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-trustguard-purple/10">
              <Layers className="h-5 w-5 text-trustguard-purple" />
            </div>
            <div>
              <p className="text-xs text-gray-400">Evidence</p>
              <p className="font-mono text-xl font-bold text-white">{investigation.evidence?.length || 0}</p>
            </div>
          </CardContent>
        </Card>
        <Card variant="elevated" padding="md">
          <CardContent className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-trustguard-orange/10">
              <Key className="h-5 w-5 text-trustguard-orange" />
            </div>
            <div>
              <p className="text-xs text-gray-400">Attestation</p>
              <p className="font-mono text-xl font-bold text-white">{investigation.attestation ? 'Valid' : 'N/A'}</p>
            </div>
          </CardContent>
        </Card>
        <Card variant="elevated" padding="md">
          <CardContent className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-trustguard-red/10">
              <Stamp className="h-5 w-5 text-trustguard-red" />
            </div>
            <div>
              <p className="text-xs text-gray-400">Report</p>
              <p className="font-mono text-xl font-bold text-white">{investigation.evidence?.some((e: any) => e.name.includes('final_report')) ? 'Ready' : 'Pending'}</p>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Tabs */}
      <Tabs defaultTab={activeTab} onValueChange={(tab: string) => setActiveTab(tab as "overview" | "evidence" | "timeline" | "detection" | "attestation" | "report")}>
        <TabsList className="grid w-full grid-cols-6">
          <Tab value="overview"><Shield className="h-4 w-4 mr-2" />Overview</Tab>
          <Tab value="evidence"><Layers className="h-4 w-4 mr-2" />Evidence</Tab>
          <Tab value="timeline"><Activity className="h-4 w-4 mr-2" />Timeline</Tab>
          <Tab value="detection"><Microscope className="h-4 w-4 mr-2" />Detection</Tab>
          <Tab value="attestation"><Key className="h-4 w-4 mr-2" />Attestation</Tab>
          <Tab value="report"><FileText className="h-4 w-4 mr-2" />Report</Tab>
        </TabsList>

        <TabPanel value="overview" className="space-y-6">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <Card variant="elevated" padding="lg">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Hash className="h-5 w-5" />
                  Case Information
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <dl className="space-y-3">
                  {[
                    ['Case Number', investigation.case_number],
                    ['Status', sConfig.label],
                    ['Priority', investigation.priority],
                    ['Media Type', investigation.media_type],
                    ['Assignee', investigation.assignee || 'Unassigned'],
                    ['Created', formatRelativeTime(investigation.created_at)],
                    ['Updated', formatRelativeTime(investigation.updated_at)],
                    ['Completed', investigation.completed_at ? formatRelativeTime(investigation.completed_at) : 'N/A'],
                    ['Detection Provider', investigation.detection_result?.provider || 'N/A'],
                    ['Model Version', investigation.detection_result?.model_version || 'N/A'],
                    ['Processing Time', investigation.detection_result?.processing_time_ms ? `${investigation.detection_result.processing_time_ms}ms` : 'N/A'],
                  ].map(([label, value], i) => (
                    <div key={i} className="flex justify-between py-2 border-b border-trustguard-border last:border-0">
                      <dt className="text-gray-400">{label}</dt>
                      <dd className="font-mono text-white text-right max-w-[60%] truncate">{value}</dd>
                    </div>
                  ))}
                </dl>
              </CardContent>
            </Card>

            <Card variant="elevated" padding="lg">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Activity className="h-5 w-5" />
                  Detection Summary
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                {investigation.detection_result ? (
                  <>
                    <div className="p-4 rounded-xl bg-trustguard-red/10 border border-trustguard-red/20">
                      <div className="flex items-center justify-between mb-2">
                        <span className="text-sm text-gray-400">Classification</span>
                        <Badge variant="danger" className="text-lg px-3 py-1">
                          {investigation.detection_result.label.toUpperCase()}
                        </Badge>
                      </div>
                      <div className="h-2 bg-trustguard-border rounded-full overflow-hidden">
                        <div
                          className="h-full bg-trustguard-red transition-all duration-500"
                          style={{ width: `${investigation.detection_result.confidence * 100}%` }}
                        />
                      </div>
                      <p className="text-right text-sm text-gray-400 mt-1">
                        Confidence: {Math.round(investigation.detection_result.confidence * 100)}%
                      </p>
                    </div>
                    <div className="grid grid-cols-2 gap-4">
                      {investigation.providers?.map((p: any, i: number) => (
                        <div key={i} className="p-3 rounded-lg bg-trustguard-surface border border-trustguard-border">
                          <p className="font-medium text-white">{p.name}</p>
                          <div className="flex items-center justify-between mt-2">
                            <Badge 
                              variant={p.result === 'synthetic' ? 'danger' : 'success'} 
                              size="sm"
                            >
                              {p.result}
                            </Badge>
                            <span className="text-xs text-gray-400">{Math.round(p.confidence * 100)}%</span>
                          </div>
                          <p className="text-xs text-gray-500 mt-1">{p.latency_ms}ms</p>
                        </div>
                      ))}
                    </div>
                  </>
                ) : (
                  <div className="text-center py-8 text-gray-500">Detection in progress...</div>
                )}
              </CardContent>
            </Card>
          </div>
        </TabPanel>

        <TabPanel value="evidence" className="space-y-4">
          <Card variant="elevated" padding="none">
            <CardHeader className="p-4 border-b border-trustguard-border">
              <div className="flex items-center justify-between">
                <CardTitle>Evidence Chain ({investigation.evidence?.length || 0} items)</CardTitle>
                <Button variant="outline" className="gap-2" size="sm">
                  <Upload className="h-4 w-4" />
                  Add Evidence
                </Button>
              </div>
            </CardHeader>
            <CardContent className="p-0">
              <div className="divide-y divide-trustguard-border">
                {investigation.evidence?.map((ev: any, idx: number) => (
                  <div key={ev.id} className="p-4 hover:bg-trustguard-surface/50 transition-colors">
                    <div className="flex items-center gap-4">
                      <div className={cn('p-3 rounded-xl', 
                        ev.type === 'video' && 'bg-trustguard-teal/10',
                        ev.type === 'audio' && 'bg-trustguard-yellow/10',
                        ev.type === 'image' && 'bg-trustguard-purple/10',
                        ev.type === 'pdf' && 'bg-trustguard-red/10',
                        ev.type === 'json' && 'bg-trustguard-blue/10',
                        ev.type === 'jwt' && 'bg-trustguard-orange/10',
                      )}>
                        <MediaIcon className={cn('h-6 w-6',
                          ev.type === 'video' && 'text-trustguard-teal',
                          ev.type === 'audio' && 'text-trustguard-yellow',
                          ev.type === 'image' && 'text-trustguard-purple',
                          ev.type === 'pdf' && 'text-trustguard-red',
                          ev.type === 'json' && 'text-trustguard-blue',
                          ev.type === 'jwt' && 'text-trustguard-orange',
                        )} />
                      </div>
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center justify-between">
                          <p className="font-medium text-white truncate">{ev.name}</p>
                          <Badge variant="outline" size="sm">{ev.type.toUpperCase()}</Badge>
                        </div>
                        <p className="text-sm text-gray-400 truncate">{ev.description}</p>
                        <div className="flex items-center gap-4 mt-1 text-xs text-gray-500">
                          <span className="font-mono">{formatBytes(ev.size)}</span>
                          <span className="font-mono truncate max-w-[200px]">{ev.hash}</span>
                          <span>{formatRelativeTime(ev.uploaded_at)}</span>
                        </div>
                      </div>
                      <div className="flex items-center gap-2">
                        <Button variant="ghost" size="icon" className="p-2">
                          <Eye className="h-4 w-4" />
                        </Button>
                        <Button variant="ghost" size="icon" className="p-2">
                          <Download className="h-4 w-4" />
                        </Button>
                        <Button variant="ghost" size="icon" className="p-2">
                          <Hash className="h-4 w-4" />
                        </Button>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </TabPanel>

        <TabPanel value="timeline" className="space-y-4">
          <Card variant="elevated" padding="none">
            <CardContent className="p-0">
              <div className="divide-y divide-trustguard-border">
                {investigation.timeline?.map((event: any, idx: number) => (
                  <div key={event.timestamp} className="p-4 relative">
                    <div className="flex items-start gap-4">
                      <div className="relative flex-shrink-0">
                        <div className="w-3 h-3 rounded-full bg-trustguard-teal border-2 border-trustguard-bg z-10" />
                        {idx < (investigation.timeline?.length || 0) - 1 && (
                          <div className="absolute left-1.5 top-3 w-0.5 h-full bg-trustguard-border" />
                        )}
                      </div>
                      <div className="flex-1 pt-1">
                        <div className="flex items-center justify-between">
                          <div className="flex items-center gap-3">
                            <p className="font-medium text-white">{event.event}</p>
                            <Badge variant="outline" size="sm">{event.actor}</Badge>
                          </div>
                          <p className="text-xs text-gray-400 font-mono">{formatRelativeTime(event.timestamp)}</p>
                        </div>
                        <p className="text-sm text-gray-400 mt-1 ml-7">{event.details}</p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </TabPanel>

        <TabPanel value="detection" className="space-y-6">
          <Card variant="elevated" padding="lg">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Microscope className="h-5 w-5" />
                Multi-Provider Detection Results
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead>
                    <tr className="border-b border-trustguard-border">
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Provider</th>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Result</th>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Confidence</th>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Latency</th>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Weight</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-trustguard-border">
                    {investigation.providers?.map((p: any, i: number) => (
                      <tr key={i} className="hover:bg-trustguard-surface/50">
                        <td className="px-4 py-3 font-medium text-white">{p.name}</td>
                        <td className="px-4 py-3">
                          <Badge variant={p.result === 'synthetic' ? 'danger' : 'success'} size="sm">
                            {p.result}
                          </Badge>
                        </td>
                        <td className="px-4 py-3">
                          <div className="w-32 h-2 bg-trustguard-border rounded-full overflow-hidden">
                            <div
                              className="h-full transition-all duration-500"
                              style={{ 
                                width: `${p.confidence * 100}%`,
                                background: p.result === 'synthetic' ? '#ff4444' : '#00ff88'
                              }}
                            />
                          </div>
                        </td>
                        <td className="px-4 py-3 font-mono text-sm text-gray-300">{p.latency_ms}ms</td>
                        <td className="px-4 py-3">
                          <Badge variant="outline" size="sm">{(1 / investigation.providers.length * 100).toFixed(0)}%</Badge>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <div className="mt-6 p-4 rounded-xl bg-trustguard-surface border border-trustguard-border">
                <h4 className="font-medium text-white mb-2">Consensus Calculation</h4>
                <p className="text-sm text-gray-400">
                  Weighted consensus across {investigation.providers?.length || 0} providers using confidence-weighted voting.
                  Final classification: <span className="font-bold text-trustguard-red">{investigation.detection_result?.label || 'pending'}</span> 
                  with {Math.round((investigation.detection_result?.confidence || 0) * 100)}% confidence.
                </p>
              </div>
            </CardContent>
          </Card>
        </TabPanel>

        <TabPanel value="attestation" className="space-y-6">
          <Card variant="elevated" padding="lg">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Key className="h-5 w-5" />
                Cryptographic Attestation
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-6">
              {investigation.attestation ? (
                <>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {[
                      ['Token Type', 'JWT (RS256)'],
                      ['Issuer', investigation.attestation.issuer],
                      ['Issued At', formatRelativeTime(investigation.attestation.issued_at)],
                      ['Expires At', formatRelativeTime(investigation.attestation.expires_at)],
                      ['Algorithm', investigation.attestation.algorithm],
                      ['Case Number', investigation.case_number],
                    ].map(([label, value], i) => (
                      <div key={i} className="p-4 rounded-xl bg-trustguard-surface border border-trustguard-border">
                        <p className="text-xs text-gray-400">{label}</p>
                        <p className="font-mono text-sm text-white truncate">{value}</p>
                      </div>
                    ))}
                  </div>
                  <div className="p-4 rounded-xl bg-black/50 border border-trustguard-border">
                    <div className="flex items-center justify-between mb-2">
                      <p className="text-sm text-gray-400">Attestation Token</p>
                      <Button variant="ghost" size="sm" className="gap-1">
                        <Download className="h-4 w-4" />
                        Copy
                      </Button>
                    </div>
                    <code className="text-xs text-trustguard-green font-mono break-all">
                      {investigation.attestation.token}
                    </code>
                  </div>
                  <div className="p-4 rounded-xl bg-trustguard-green/10 border border-trustguard-green/20">
                    <h4 className="font-medium text-trustguard-green mb-2 flex items-center gap-2">
                      <CheckCircle className="h-4 w-4" />
                      Attestation Valid
                    </h4>
                    <p className="text-sm text-gray-300">
                      This attestation cryptographically proves the detection results for case {investigation.case_number} 
                      were generated by TrustGuard AI at {formatRelativeTime(investigation.attestation.issued_at)} and have not been tampered with.
                    </p>
                  </div>
                </>
              ) : (
                <div className="text-center py-8 text-gray-500">
                  <Key className="h-12 w-12 mx-auto text-gray-600 mb-4" />
                  <p>No attestation generated yet. Attestations are created upon case completion.</p>
                </div>
              )}
            </CardContent>
          </Card>
        </TabPanel>

        <TabPanel value="report" className="space-y-6">
          <Card variant="elevated" padding="lg">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <FileText className="h-5 w-5" />
                Investigation Report
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-6">
              <div className="p-6 rounded-xl bg-trustguard-surface border border-trustguard-border max-w-4xl">
                <div className="text-center mb-8 pb-6 border-b border-trustguard-border">
                  <h2 className="text-2xl font-bold text-white mb-2">TrustGuard AI - Forensic Investigation Report</h2>
                  <p className="text-trustguard-teal-light font-mono">{investigation.case_number}</p>
                  <p className="text-gray-400 mt-1">{investigation.title}</p>
                </div>

                <div className="space-y-6 text-gray-300 leading-relaxed">
                  <section>
                    <h3 className="font-semibold text-white mb-2 flex items-center gap-2">
                      <Hash className="h-5 w-5 text-trustguard-teal" />
                      Executive Summary
                    </h3>
                    <p>
                      This investigation analyzed a suspected deepfake video depicting a political figure making controversial statements. 
                      Multi-provider detection analysis across 5 independent providers returned a consensus classification of 
                      <strong className="text-trustguard-red">SYNTHETIC</strong> with 94% confidence. The evidence chain comprises 8 artifacts 
                      with cryptographic attestation confirming result integrity.
                    </p>
                  </section>

                  <section>
                    <h3 className="font-semibold text-white mb-2 flex items-center gap-2">
                      <Microscope className="h-5 w-5 text-trustguard-teal" />
                      Technical Findings
                    </h3>
                    <ul className="list-disc list-inside space-y-1">
                      <li>Frame-level analysis detected temporal inconsistencies in 23/450 frames (5.1%)</li>
                      <li>Audio-visual sync analysis revealed 180ms drift inconsistent with natural speech</li>
                      <li>Frequency domain analysis identified GAN-generated artifacts in facial regions</li>
                      <li>Metadata analysis showed timestamp manipulation and missing camera fingerprint</li>
                      <li>All 5 providers independently classified the media as synthetic</li>
                    </ul>
                  </section>

                  <section>
                    <h3 className="font-semibold text-white mb-2 flex items-center gap-2">
                      <Shield className="h-5 w-5 text-trustguard-teal" />
                      Evidence Integrity
                    </h3>
                    <p>
                      All evidence items are cryptographically hashed (SHA-256) and recorded in an immutable Merkle tree.
                      The attestation token (JWT RS256) provides tamper-evident proof of the detection results and 
                      evidence chain. Verification can be performed independently using the public key published at 
                      <code className="bg-trustguard-surface px-1 rounded font-mono text-xs">trustguard.ai/.well-known/jwks.json</code>.
                    </p>
                  </section>

                  <section>
                    <h3 className="font-semibold text-white mb-2 flex items-center gap-2">
                      <Key className="h-5 w-5 text-trustguard-teal" />
                      Attestation
                    </h3>
                    <p className="font-mono text-xs bg-trustguard-surface px-2 py-1 rounded">
                      {investigation.attestation?.token || 'N/A'}
                    </p>
                  </section>
                </div>

                <div className="mt-8 pt-6 border-t border-trustguard-border flex items-center justify-between text-sm text-gray-400">
                  <span>Generated: {formatRelativeTime(investigation.completed_at || investigation.updated_at)}</span>
                  <span>Analyst: {investigation.assignee}</span>
                  <span className="font-mono">{investigation.case_number}</span>
                </div>
              </div>

              <div className="flex items-center gap-3">
                <Button className="gap-2">
                  <Download className="h-4 w-4" />
                  Download PDF
                </Button>
                <Button variant="outline" className="gap-2">
                  <Share2 className="h-4 w-4" />
                  Share Report
                </Button>
                <Button variant="ghost" className="gap-2">
                  <Settings className="h-4 w-4" />
                  Customize
                </Button>
              </div>
            </CardContent>
          </Card>
        </TabPanel>
      </Tabs>
    </div>
  )
}
