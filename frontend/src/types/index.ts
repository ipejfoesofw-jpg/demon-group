export interface Agent {
  id: string
  name: string
  role: string
  department: string
  status: 'idle' | 'working' | 'error' | 'offline'
  color: string
  emoji: string
  capabilities: string[]
  metrics: Record<string, number | string>
  current_task?: string
  last_seen: string
  // Extended properties for UI
  stats?: {
    jobs_completed: number
    jobs_failed: number
    avg_duration_ms: number
  }
  uptime_seconds?: number
  last_heartbeat?: string
  created_at?: string
  type?: string
  version?: string
  resources?: {
    cpu_percent: number
    memory_mb: number
    gpu_percent?: number
    network_mbps?: number
  }
  // 3D position properties for TownScene
  x?: number
  y?: number
}

export interface Message {
  id: string
  type: string
  agent_id?: string
  topic?: string
  payload: Record<string, any>
  from?: string
  timestamp: string
}

export interface Job {
  id: string
  job_id?: string
  media_id: string
  media_type: 'audio' | 'video' | 'image' | 'document'
  status: 'queued' | 'active' | 'completed' | 'failed'
  priority: number
  created_at: string
  started_at?: string
  completed_at?: string
  duration_ms?: number
  progress: number
  current_stage?: string
  stage?: string
  result?: JobResult
  detection?: JobResult
  error?: string
  results?: {
    error?: string
  }
}

export interface JobResult {
  detection_score: number
  confidence: number
  label?: string
  model_versions: string[]
  artifacts: string[]
}

export interface PipelineStats {
  total_jobs: number
  queued_jobs: number
  active_jobs: number
  completed_jobs: number
  failed_jobs: number
  avg_processing_time: number
  throughput_per_minute: number
  workers_online: number
  workers_total: number
  success_rate?: number
  avg_latency_ms?: number
  // Aliases for UI
  total?: number
  completed?: number
  failed?: number
  avg_duration?: number
}

export interface Investigation {
  id: string
  title: string
  description: string
  status: 'open' | 'in_progress' | 'completed' | 'archived'
  severity: 'critical' | 'high' | 'medium' | 'low'
  assignee?: string
  tags: string[]
  created_at: string
  updated_at: string
  evidence: Evidence[]
  findings: Finding[]
}

export interface Evidence {
  id: string
  type: 'file' | 'log' | 'screenshot' | 'network_capture'
  url: string
  description: string
  uploaded_at: string
}

export interface Finding {
  id: string
  title: string
  description: string
  severity: 'critical' | 'high' | 'medium' | 'low'
  status: 'open' | 'acknowledged' | 'fixed' | 'false_positive'
  created_at: string
}

export interface WebSocketMessage {
  type: string
  agent_id?: string
  topic?: string
  payload: Record<string, any>
  from?: string
  to?: string
  timestamp?: string
}

export interface ConnectionStatus {
  connected: boolean
  connecting: boolean
  error: string | null
}

export interface Audit {
  id: string
  name: string
  description?: string
  status: 'pending' | 'running' | 'completed' | 'failed' | 'cancelled'
  target: string
  scope: string[]
  config: Record<string, any>
  results?: {
    findings: number
    critical: number
    high: number
    medium: number
    low: number
  }
  started_at?: string
  completed_at?: string
  created_at: string
  updated_at: string
}

export interface AuditFilters {
  status?: string
  search?: string
  page?: number
  limit?: number
}

export interface Vulnerability {
  id: string
  title: string
  description: string
  severity: 'critical' | 'high' | 'medium' | 'low'
  cwe?: string
  cvss?: number
  location?: string
  proof_of_concept?: string
  status: 'open' | 'acknowledged' | 'fixed' | 'false_positive'
  audit_id?: string
  created_at: string
  updated_at: string
}

export interface User {
  id: string
  email: string
  name: string
  role: 'admin' | 'analyst' | 'viewer'
  avatar?: string
  created_at: string
}

// Re-export company types
export * from './company'