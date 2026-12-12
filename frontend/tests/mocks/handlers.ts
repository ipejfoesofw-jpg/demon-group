import { http, HttpResponse } from 'msw'

// Mock data
const mockAgents = [
  {
    id: 'agent-1',
    name: 'Strategist',
    role: 'Strategy Lead',
    department: 'Strategy',
    status: 'idle',
    color: 'bg-blue-500',
    emoji: '🎯',
    capabilities: ['planning', 'analysis'],
    metrics: {},
    last_seen: new Date().toISOString(),
  },
  {
    id: 'agent-2',
    name: 'Analyst',
    role: 'Data Analyst',
    department: 'Analytics',
    status: 'working',
    color: 'bg-green-500',
    emoji: '📊',
    capabilities: ['data', 'visualization'],
    metrics: {},
    last_seen: new Date().toISOString(),
  },
]

const mockSessions = [
  {
    id: 'session-1',
    topic: 'Strategic Planning',
    status: 'active',
    created_at: new Date().toISOString(),
    participants: [
      { id: 'user-1', name: 'John Doe', role: 'CEO', is_agent: false },
      { id: 'agent-1', name: 'Strategist', role: 'Strategy', is_agent: true, emoji: '🎯' },
    ],
    messages: [
      { id: 'msg-1', session_id: 'session-1', user_id: 'user-1', user_name: 'John', content: 'Welcome to the boardroom', timestamp: new Date().toISOString(), is_self: false },
    ],
  },
]

const mockBoardroomAgents = [
  { id: 'agent-1', name: 'Strategist', role: 'Strategy Lead', department: 'Strategy', status: 'idle', capabilities: ['planning', 'analysis'], color: 'bg-blue-500', emoji: '🎯' },
  { id: 'agent-2', name: 'Analyst', role: 'Data Analyst', department: 'Analytics', status: 'working', capabilities: ['data', 'visualization'], color: 'bg-green-500', emoji: '📊' },
]

export const handlers = [
  // Auth endpoints
  http.post('/api/v1/auth/login', async ({ request }) => {
    const body = await request.formData()
    const username = body.get('username')
    const password = body.get('password')

    if (username === 'admin@trustguard.ai' && password === 'password123456') {
      return HttpResponse.json({
        access_token: 'mock-jwt-token',
        token_type: 'bearer',
      })
    }

    return HttpResponse.json(
      { detail: 'Invalid credentials' },
      { status: 401 }
    )
  }),

  http.post('/api/v1/auth/refresh', () => {
    return HttpResponse.json({
      access_token: 'refreshed-jwt-token',
      token_type: 'bearer',
    })
  }),

  http.post('/api/v1/auth/logout', () => {
    return HttpResponse.json({ message: 'Logged out' })
  }),

  // Runtime Agents
  http.get('/api/v1/runtime/agents', () => {
    return HttpResponse.json(mockAgents)
  }),

  http.get('/api/v1/runtime/agents/:id', ({ params }) => {
    const agent = mockAgents.find(a => a.id === params.id)
    if (!agent) {
      return HttpResponse.json({ detail: 'Agent not found' }, { status: 404 })
    }
    return HttpResponse.json(agent)
  }),

  http.post('/api/v1/runtime/agents/:id/command', async ({ params, request }) => {
    const body = await request.json()
    return HttpResponse.json({ success: true, command: body.command })
  }),

  http.get('/api/v1/runtime/agents/:id/metrics', ({ params }) => {
    const agent = mockAgents.find(a => a.id === params.id)
    if (!agent) {
      return HttpResponse.json({ detail: 'Agent not found' }, { status: 404 })
    }
    return HttpResponse.json(agent.metrics)
  }),

  // Pipeline
  http.get('/api/v1/runtime/pipeline/stats', () => {
    return HttpResponse.json({
      total_jobs: 150,
      queued_jobs: 5,
      active_jobs: 3,
      completed_jobs: 140,
      failed_jobs: 2,
      avg_processing_time: 45000,
      throughput_per_minute: 12.5,
      workers_online: 8,
      workers_total: 10,
    })
  }),

  http.get('/api/v1/runtime/pipeline/jobs', ({ request }) => {
    const url = new URL(request.url)
    const status = url.searchParams.get('status')
    const limit = parseInt(url.searchParams.get('limit') || '50')

    let jobs = Array.from({ length: 20 }, (_, i) => ({
      id: `job-${i}`,
      job_id: `job-${i}`,
      media_id: `media-${i}`,
      media_type: ['audio', 'video', 'image', 'document'][i % 4],
      status: ['queued', 'active', 'completed', 'failed'][i % 4] as any,
      priority: i,
      created_at: new Date(Date.now() - i * 3600000).toISOString(),
      started_at: i % 4 !== 0 ? new Date(Date.now() - i * 3600000 + 10000).toISOString() : undefined,
      completed_at: i % 4 === 2 ? new Date(Date.now() - i * 3600000 + 50000).toISOString() : undefined,
      duration_ms: i % 4 === 2 ? 40000 : undefined,
      progress: i % 4 === 1 ? 50 : (i % 4 === 2 ? 100 : 0),
      current_stage: i % 4 === 1 ? 'processing' : undefined,
      stage: i % 4 === 1 ? 'processing' : (i % 4 === 2 ? 'completed' : 'pending'),
    }))

    if (status) {
      jobs = jobs.filter(j => j.status === status)
    }

    return HttpResponse.json(jobs.slice(0, limit))
  }),

  http.get('/api/v1/runtime/pipeline/jobs/:id', ({ params }) => {
    const job = {
      id: params.id,
      job_id: params.id,
      media_id: 'media-1',
      media_type: 'video',
      status: 'completed',
      priority: 0,
      created_at: new Date().toISOString(),
      started_at: new Date().toISOString(),
      completed_at: new Date().toISOString(),
      duration_ms: 45000,
      progress: 100,
      current_stage: 'completed',
      stage: 'completed',
      result: {
        detection_score: 0.95,
        confidence: 0.92,
        label: 'deepfake',
        model_versions: ['model-v1', 'model-v2'],
        artifacts: ['artifact-1', 'artifact-2'],
      },
    }
    return HttpResponse.json(job)
  }),

  http.post('/api/v1/runtime/pipeline/jobs', async ({ request }) => {
    const body = await request.json()
    return HttpResponse.json({ job_id: `job-${Date.now()}` })
  }),

  http.post('/api/v1/runtime/pipeline/jobs/:id/cancel', () => {
    return HttpResponse.json({ success: true })
  }),

  http.post('/api/v1/runtime/pipeline/jobs/:id/retry', ({ params }) => {
    return HttpResponse.json({
      id: params.id,
      job_id: params.id,
      media_id: 'media-1',
      media_type: 'video',
      status: 'queued',
      priority: 0,
      created_at: new Date().toISOString(),
      progress: 0,
    })
  }),

  // Investigations
  http.get('/api/v1/investigations', ({ request }) => {
    const url = new URL(request.url)
    const status = url.searchParams.get('status')
    let investigations = [
      {
        id: 'inv-1',
        title: 'Deepfake Campaign Investigation',
        description: 'Investigating coordinated deepfake campaign',
        status: 'in_progress',
        severity: 'high',
        assignee: 'John Doe',
        tags: ['deepfake', 'campaign'],
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
        evidence: [],
        findings: [],
      },
      {
        id: 'inv-2',
        title: 'Audio Forgery Analysis',
        description: 'Analyzing suspicious audio recordings',
        status: 'completed',
        severity: 'medium',
        assignee: 'Jane Smith',
        tags: ['audio', 'forgery'],
        created_at: new Date(Date.now() - 86400000).toISOString(),
        updated_at: new Date().toISOString(),
        evidence: [],
        findings: [],
      },
    ]

    if (status) {
      investigations = investigations.filter(i => i.status === status)
    }

    return HttpResponse.json(investigations)
  }),

  http.get('/api/v1/investigations/:id', ({ params }) => {
    const inv = {
      id: params.id,
      title: 'Deepfake Campaign Investigation',
      description: 'Investigating coordinated deepfake campaign',
      status: 'in_progress',
      severity: 'high',
      assignee: 'John Doe',
      tags: ['deepfake', 'campaign'],
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
      evidence: [],
      findings: [],
    }
    return HttpResponse.json(inv)
  }),

  http.post('/api/v1/investigations', async ({ request }) => {
    const body = await request.json()
    return HttpResponse.json({ id: `inv-${Date.now()}`, ...body, created_at: new Date().toISOString(), updated_at: new Date().toISOString() })
  }),

  http.patch('/api/v1/investigations/:id', async ({ params, request }) => {
    const body = await request.json()
    return HttpResponse.json({ id: params.id, ...body, updated_at: new Date().toISOString() })
  }),

  http.post('/api/v1/investigations/:id/evidence', async ({ request }) => {
    return HttpResponse.json({ success: true })
  }),

  http.post('/api/v1/investigations/:id/findings', async ({ request }) => {
    return HttpResponse.json({ success: true })
  }),

  // Health
  http.get('/api/v1/health', () => {
    return HttpResponse.json({ status: 'healthy', timestamp: new Date().toISOString() })
  }),

  // Audits
  http.get('/api/v1/audits', ({ request }) => {
    const url = new URL(request.url)
    const page = parseInt(url.searchParams.get('page') || '1')
    const limit = parseInt(url.searchParams.get('limit') || '20')

    const audits = Array.from({ length: 5 }, (_, i) => ({
      id: `audit-${i}`,
      name: `Security Audit ${i + 1}`,
      description: `Audit description ${i + 1}`,
      status: ['pending', 'running', 'completed', 'failed', 'cancelled'][i % 5] as any,
      target: `target-${i}`,
      scope: ['network', 'application', 'infrastructure'],
      config: {},
      results: i % 5 === 2 ? { findings: 10, critical: 1, high: 3, medium: 4, low: 2 } : undefined,
      started_at: i % 5 !== 0 ? new Date().toISOString() : undefined,
      completed_at: i % 5 === 2 ? new Date().toISOString() : undefined,
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    }))

    return HttpResponse.json({ data: audits.slice((page - 1) * limit, page * limit), total: audits.length })
  }),

  http.get('/api/v1/audits/:id', ({ params }) => {
    return HttpResponse.json({
      id: params.id,
      name: 'Security Audit 1',
      description: 'Audit description',
      status: 'completed',
      target: 'target-1',
      scope: ['network', 'application'],
      config: {},
      results: { findings: 10, critical: 1, high: 3, medium: 4, low: 2 },
      started_at: new Date().toISOString(),
      completed_at: new Date().toISOString(),
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    })
  }),

  http.post('/api/v1/audits', async ({ request }) => {
    const body = await request.json()
    return HttpResponse.json({ id: `audit-${Date.now()}`, ...body, created_at: new Date().toISOString(), updated_at: new Date().toISOString() })
  }),

  http.post('/api/v1/audits/:id/start', ({ params }) => {
    return HttpResponse.json({ id: params.id, status: 'running', started_at: new Date().toISOString() })
  }),

  http.post('/api/v1/audits/:id/cancel', () => {
    return HttpResponse.json({ success: true })
  }),
]

// WebSocket message handlers for testing
export const wsHandlers = {
  boardroom: {
    list_sessions: { type: 'session_created', session: mockSessions[0] },
    create_session: { type: 'session_created', session: { id: 'session-new', topic: 'New Session', status: 'active', created_at: new Date().toISOString(), participants: [], messages: [] } },
    join_session: { type: 'joined_session', session: mockSessions[0] },
    leave_session: { type: 'left_session' },
    send_message: { type: 'message_received', message: { id: 'msg-new', session_id: 'session-1', user_id: 'user-1', user_name: 'User', content: 'Test message', timestamp: new Date().toISOString(), is_self: true } },
    start_deliberation: { type: 'deliberation_started', session_id: 'session-1', topic: 'Test' },
    end_deliberation: { type: 'deliberation_ended', session_id: 'session-1' },
    vote: { type: 'vote_recorded', session_id: 'session-1', proposal_id: 'prop-1', vote: 'yes' },
    get_session: { type: 'session_data', session: mockSessions[0] },
  },
  agents: {
    list_agents: { type: 'agents_list', agents: mockBoardroomAgents },
    subscribe_agent: { type: 'agent_status', agent_id: 'agent-1', status: 'working' },
  },
}