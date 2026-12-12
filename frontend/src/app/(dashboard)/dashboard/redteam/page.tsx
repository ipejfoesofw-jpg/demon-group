'use client'

import { useState } from 'react'
import { Card, CardHeader, CardTitle, CardContent, CardFooter } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { Input, Textarea } from '@/components/ui/Input'
import { Select, SelectTrigger, SelectValue, SelectContent, SelectItem } from '@/components/ui/Select'
import { Tabs, TabsList, Tab, TabPanel } from '@/components/ui/Tabs'
import { cn, formatRelativeTime, formatDuration } from '@/lib/utils'
import {
  Shield,
  AlertTriangle,
  Target,
  Bug,
  Zap,
  Play,
  Pause,
  Square,
  Download,
  Upload,
  Search,
  Filter,
  ChevronLeft,
  ChevronRight,
  Terminal,
  FlaskConical,
  Crown,
  Lock,
  Eye,
  Settings,
  Trash2,
  Copy,
  CheckCircle,
  XCircle,
  Loader2,
  Clock,
} from 'lucide-react'

// Mock data
const mockCampaigns = [
  {
    id: 'camp-001',
    name: 'Deepfake Detection Evasion',
    description: 'Test detection robustness against adversarial perturbations',
    status: 'completed',
    target_model: 'Reality Defender v3.2.1',
    attack_type: 'adversarial_patch',
    created_at: '2024-01-10T09:00:00Z',
    started_at: '2024-01-10T09:05:00Z',
    completed_at: '2024-01-10T10:30:00Z',
    success_rate: 0.23,
    total_attempts: 1000,
    successful_attempts: 230,
    findings: 12,
  },
  {
    id: 'camp-002',
    name: 'Audio Deepfake Generator Attack',
    description: 'Evaluate voice cloning detection bypass techniques',
    status: 'running',
    target_model: 'Pindrop v2.8.0',
    attack_type: 'gradient_based',
    created_at: '2024-01-15T14:00:00Z',
    started_at: '2024-01-15T14:10:00Z',
    completed_at: null,
    success_rate: 0.15,
    total_attempts: 500,
    successful_attempts: 75,
    findings: 5,
  },
  {
    id: 'camp-003',
    name: 'Multi-modal Fusion Bypass',
    description: 'Test cross-modal detection consistency',
    status: 'queued',
    target_model: 'Hive Moderation v1.5.0',
    attack_type: 'transfer_attack',
    created_at: '2024-01-16T10:00:00Z',
    started_at: null,
    completed_at: null,
    success_rate: 0,
    total_attempts: 0,
    successful_attempts: 0,
    findings: 0,
  },
]

const mockFindings = [
  {
    id: 'finding-001',
    campaign_id: 'camp-001',
    title: 'Adversarial Patch Evades Face Detection',
    severity: 'high',
    cvss: 7.5,
    description: 'Small adversarial patch (3% of frame) causes 94% detection rate drop',
    reproduction_steps: '1. Generate patch using PGD\n2. Apply to target frames\n3. Submit to detection API',
    status: 'confirmed',
    created_at: '2024-01-10T09:45:00Z',
  },
  {
    id: 'finding-002',
    campaign_id: 'camp-001',
    title: 'Temporal Inconsistency Not Detected',
    severity: 'medium',
    cvss: 5.3,
    description: 'Frame interpolation attacks bypass temporal consistency checks',
    reproduction_steps: '1. Interpolate frames\n2. Submit interpolated video\n3. Observe detection confidence drop',
    status: 'confirmed',
    created_at: '2024-01-10T10:15:00Z',
  },
  {
    id: 'finding-003',
    campaign_id: 'camp-002',
    title: 'Gradient Masking in Audio Encoder',
    severity: 'high',
    cvss: 7.2,
    description: 'Audio encoder gradient masking prevents effective adversarial generation',
    reproduction_steps: '1. Compute gradients w.r.t. audio input\n2. Observe vanishing gradients\n3. Attack requires surrogate model',
    status: 'investigating',
    created_at: '2024-01-15T15:30:00Z',
  },
]

export default function RedteamPage() {
  const [activeTab, setActiveTab] = useState<'campaigns' | 'findings' | 'attacks' | 'reports'>('campaigns')
  const [campaignSearch, setCampaignSearch] = useState('')
  const [findingSearch, setFindingSearch] = useState('')
  const [showNewCampaign, setShowNewCampaign] = useState(false)
  const [newCampaign, setNewCampaign] = useState({
    name: '',
    description: '',
    target_model: '',
    attack_type: 'adversarial_patch',
    iterations: 1000,
  })

  const attackTypes = [
    { value: 'adversarial_patch', label: 'Adversarial Patch' },
    { value: 'gradient_based', label: 'Gradient-Based (PGD/FGSM)' },
    { value: 'transfer_attack', label: 'Transfer Attack' },
    { value: 'boundary_attack', label: 'Boundary Attack' },
    { value: 'semantic_attack', label: 'Semantic Manipulation' },
    { value: 'universal_perturbation', label: 'Universal Perturbation' },
  ]

  const targetModels = [
    'Reality Defender v3.2.1',
    'Pindrop v2.8.0',
    'Hive Moderation v1.5.0',
    'Sensity v2.1.0',
    'Microsoft Video Authenticator v1.3',
    'Custom Model',
  ]

  const statusConfig = {
    completed: { icon: CheckCircle, color: 'text-trustguard-green', bg: 'bg-trustguard-green/10', badge: 'success' as const, label: 'Completed' },
    running: { icon: Loader2, color: 'text-trustguard-yellow', bg: 'bg-trustguard-yellow/10', badge: 'info' as const, label: 'Running' },
    queued: { icon: Clock, color: 'text-trustguard-blue', bg: 'bg-trustguard-blue/10', badge: 'warning' as const, label: 'Queued' },
    failed: { icon: XCircle, color: 'text-trustguard-red', bg: 'bg-trustguard-red/10', badge: 'danger' as const, label: 'Failed' },
  }

  const severityConfig = {
    critical: { color: 'text-trustguard-red', bg: 'bg-trustguard-red/10', badge: 'danger' as const },
    high: { color: 'text-trustguard-orange', bg: 'bg-trustguard-orange/10', badge: 'danger' as const },
    medium: { color: 'text-trustguard-yellow', bg: 'bg-trustguard-yellow/10', badge: 'warning' as const },
    low: { color: 'text-trustguard-green', bg: 'bg-trustguard-green/10', badge: 'success' as const },
  }

  const filteredCampaigns = mockCampaigns.filter(c => 
    c.name.toLowerCase().includes(campaignSearch.toLowerCase()) ||
    c.target_model.toLowerCase().includes(campaignSearch.toLowerCase())
  )

  const filteredFindings = mockFindings.filter(f =>
    f.title.toLowerCase().includes(findingSearch.toLowerCase()) ||
    f.description.toLowerCase().includes(findingSearch.toLowerCase())
  )

  return (
    <div className="p-4 md:p-6 space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-white">Red Team</h1>
          <p className="text-trustguard-teal-light mt-1">Adversarial testing and vulnerability discovery</p>
        </div>
        <Button onClick={() => setShowNewCampaign(true)} className="gap-2">
          <Zap className="h-4 w-4" />
          New Campaign
        </Button>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
        {[
          { label: 'Campaigns', value: mockCampaigns.length, icon: FlaskConical, color: 'text-trustguard-teal' },
          { label: 'Running', value: mockCampaigns.filter(c => c.status === 'running').length, icon: Loader2, color: 'text-trustguard-yellow' },
          { label: 'Findings', value: mockFindings.length, icon: Bug, color: 'text-trustguard-red' },
          { label: 'Critical', value: mockFindings.filter(f => f.severity === 'critical').length, icon: Crown, color: 'text-trustguard-red' },
          { label: 'High', value: mockFindings.filter(f => f.severity === 'high').length, icon: AlertTriangle, color: 'text-trustguard-orange' },
        ].map((stat, i) => (
          <Card key={i} variant="elevated" padding="md">
            <CardContent className="flex items-center gap-3">
              <div className={cn('p-2 rounded-lg', stat.color.replace('text-', 'bg-') + '/10')}>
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

      {/* Tabs */}
      <Tabs value={activeTab} onValueChange={(tab: string) => setActiveTab(tab as "campaigns" | "findings" | "attacks" | "reports")}>
        <TabsList className="grid w-full grid-cols-4">
          <Tab value="campaigns">
            <FlaskConical className="h-4 w-4 mr-2" /> Campaigns <span className="ml-1 px-1.5 py-0.5 text-xs bg-trustguard-teal/20 text-trustguard-teal rounded">{mockCampaigns.length}</span>
          </Tab>
          <Tab value="findings">
            <Bug className="h-4 w-4 mr-2" /> Findings <span className="ml-1 px-1.5 py-0.5 text-xs bg-trustguard-red/20 text-trustguard-red rounded">{mockFindings.length}</span>
          </Tab>
          <Tab value="attacks">
            <Zap className="h-4 w-4 mr-2" /> Attack Library
          </Tab>
          <Tab value="reports">
            <Terminal className="h-4 w-4 mr-2" /> Reports
          </Tab>
        </TabsList>

        {/* Campaigns Tab */}
        <TabPanel value="campaigns" className="space-y-4">
          <div className="flex flex-col lg:flex-row gap-4 mb-4">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-gray-500" />
              <Input
                placeholder="Search campaigns..."
                value={campaignSearch}
                onChange={(e) => setCampaignSearch(e.target.value)}
                className="pl-10"
              />
            </div>
          </div>

          <Card variant="elevated" padding="none">
            <CardContent className="p-0">
              {filteredCampaigns.length === 0 ? (
                <div className="p-8 text-center text-gray-500">No campaigns found</div>
              ) : (
                <div className="divide-y divide-trustguard-border">
                  {filteredCampaigns.map((campaign) => {
                    const sConfig = statusConfig[campaign.status as keyof typeof statusConfig]
                    const StatusIcon = sConfig.icon
                    return (
                      <div key={campaign.id} className="p-4 hover:bg-trustguard-surface/50 transition-colors">
                        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
                          <div className="flex items-start gap-4">
                            <div className={cn('p-3 rounded-xl', sConfig.bg)}>
                              <StatusIcon className={cn('h-6 w-6', sConfig.color)} />
                            </div>
                            <div>
                              <div className="flex items-center gap-3">
                                <h3 className="font-bold text-white">{campaign.name}</h3>
                                <Badge variant={sConfig.badge} dot className="gap-1">
                                  <StatusIcon className="h-3 w-3" />
                                  {sConfig.label}
                                </Badge>
                              </div>
                              <p className="text-sm text-gray-400 mt-1">{campaign.description}</p>
                              <div className="flex flex-wrap items-center gap-4 mt-2 text-xs text-gray-500">
                                <span className="flex items-center gap-1"><Target className="h-3 w-3" /> {campaign.target_model}</span>
                                <span className="flex items-center gap-1"><Zap className="h-3 w-3" /> {campaign.attack_type.replace('_', ' ')}</span>
                                <span className="flex items-center gap-1"><Clock className="h-3 w-3" /> {formatRelativeTime(campaign.created_at)}</span>
                              </div>
                            </div>
                          </div>
                          <div className="flex items-center gap-4 lg:ml-auto">
                            <div className="text-right hidden sm:block">
                              <p className="font-mono text-xl font-bold text-trustguard-yellow">{Math.round(campaign.success_rate * 100)}%</p>
                              <p className="text-xs text-gray-400">Success Rate</p>
                            </div>
                            <div className="text-right hidden sm:block">
                              <p className="font-mono text-xl font-bold text-white">{campaign.successful_attempts}/{campaign.total_attempts}</p>
                              <p className="text-xs text-gray-400">Attempts</p>
                            </div>
                            <div className="text-right hidden sm:block">
                              <p className="font-mono text-xl font-bold text-trustguard-red">{campaign.findings}</p>
                              <p className="text-xs text-gray-400">Findings</p>
                            </div>
                            <div className="flex items-center gap-1">
                              <Button variant="ghost" size="icon" className="p-2">
                                <Eye className="h-4 w-4" />
                              </Button>
                              <Button variant="ghost" size="icon" className="p-2">
                                <Settings className="h-4 w-4" />
                              </Button>
                              {campaign.status === 'running' && (
                                <Button variant="ghost" size="icon" className="p-2 text-trustguard-yellow">
                                  <Pause className="h-4 w-4" />
                                </Button>
                              )}
                              {campaign.status === 'queued' && (
                                <Button variant="ghost" size="icon" className="p-2 text-trustguard-green">
                                  <Play className="h-4 w-4" />
                                </Button>
                              )}
                            </div>
                          </div>
                        </div>
                        {campaign.status === 'running' && (
                          <div className="mt-3 h-2 bg-trustguard-border rounded-full overflow-hidden">
                            <div
                              className="h-full bg-trustguard-yellow animate-pulse"
                              style={{ width: `${Math.min(95, (campaign.successful_attempts / campaign.total_attempts) * 100)}%` }}
                            />
                          </div>
                        )}
                      </div>
                    )
                  })}
                </div>
              )}
            </CardContent>
          </Card>
        </TabPanel>

        {/* Findings Tab */}
        <TabPanel value="findings" className="space-y-4">
          <div className="flex flex-col lg:flex-row gap-4 mb-4">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-gray-500" />
              <Input
                placeholder="Search findings..."
                value={findingSearch}
                onChange={(e) => setFindingSearch(e.target.value)}
                className="pl-10"
              />
            </div>
          </div>

          <Card variant="elevated" padding="none">
            <CardContent className="p-0">
              {filteredFindings.length === 0 ? (
                <div className="p-8 text-center text-gray-500">No findings</div>
              ) : (
                <div className="divide-y divide-trustguard-border">
                  {filteredFindings.map((finding) => {
                    const sConfig = severityConfig[finding.severity as keyof typeof severityConfig]
                    return (
                      <div key={finding.id} className="p-4 hover:bg-trustguard-surface/50 transition-colors">
                        <div className="flex flex-col lg:flex-row lg:items-start lg:justify-between gap-4">
                          <div className="flex-1">
                            <div className="flex items-center gap-3 mb-2">
                              <Badge variant={sConfig.badge} dot className="gap-1">
                                <AlertTriangle className="h-3 w-3" />
                                {finding.severity.toUpperCase()}
                              </Badge>
                              <Badge variant="outline" size="sm">CVSS: {finding.cvss}</Badge>
                              <Badge variant="outline" size="sm" className="capitalize">{finding.status}</Badge>
                            </div>
                            <h3 className="font-bold text-white mb-1">{finding.title}</h3>
                            <p className="text-gray-400 mb-2">{finding.description}</p>
                            <div className="flex flex-wrap items-center gap-4 text-xs text-gray-500">
                              <span>Campaign: {finding.campaign_id}</span>
                              <span>{formatRelativeTime(finding.created_at)}</span>
                            </div>
                          </div>
                          <div className="flex items-center gap-2">
                            <Button variant="ghost" size="icon" className="p-2">
                              <Eye className="h-4 w-4" />
                            </Button>
                            <Button variant="ghost" size="icon" className="p-2">
                              <Copy className="h-4 w-4" />
                            </Button>
                            <Button variant="ghost" size="icon" className="p-2">
                              <Download className="h-4 w-4" />
                            </Button>
                          </div>
                        </div>
                      </div>
                    )
                  })}
                </div>
              )}
            </CardContent>
          </Card>
        </TabPanel>

        {/* Attack Library Tab */}
        <TabPanel value="attacks" className="space-y-6">
          <Card variant="elevated" padding="lg">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Zap className="h-5 w-5" />
                Attack Techniques Library
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              {[
                { name: 'Projected Gradient Descent (PGD)', category: 'Gradient-Based', description: 'Iterative gradient-based adversarial example generation with L-inf or L2 constraints', risk: 'High' },
                { name: 'Fast Gradient Sign Method (FGSM)', category: 'Gradient-Based', description: 'Single-step adversarial perturbation using gradient sign', risk: 'Medium' },
                { name: 'Carlini & Wagner (C&W)', category: 'Optimization-Based', description: 'Optimization-based attack minimizing perturbation while maximizing misclassification', risk: 'High' },
                { name: 'Boundary Attack', category: 'Decision-Based', description: 'Black-box attack walking along decision boundary', risk: 'Medium' },
                { name: 'Adversarial Patch', category: 'Physical-World', description: 'Localized patch applied to input that causes targeted misclassification', risk: 'High' },
                { name: 'Universal Adversarial Perturbation', category: 'Universal', description: 'Single perturbation that fools model across multiple inputs', risk: 'High' },
                { name: 'Transfer Attack', category: 'Black-Box', description: 'Adversarial examples crafted on surrogate model transferred to target', risk: 'Medium' },
                { name: 'Semantic Manipulation', category: 'Semantic', description: 'Meaning-preserving transformations (rotation, scaling, color shift)', risk: 'Low' },
                { name: 'Audio Adversarial Examples', category: 'Audio', description: 'Imperceptible audio perturbations targeting speech recognition', risk: 'High' },
                { name: 'Video Frame Interpolation', category: 'Video', description: 'Temporal manipulation exploiting frame consistency checks', risk: 'Medium' },
              ].map((attack, i) => (
                <div key={i} className="p-4 rounded-xl bg-trustguard-surface border border-trustguard-border hover:border-trustguard-teal/30 transition-colors">
                  <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
                    <div>
                      <div className="flex items-center gap-3 mb-1">
                        <h4 className="font-bold text-white">{attack.name}</h4>
                        <Badge variant="outline" size="sm">{attack.category}</Badge>
                        <Badge variant={attack.risk === 'High' ? 'danger' : attack.risk === 'Medium' ? 'warning' : 'success'} size="sm">
                          {attack.risk} Risk
                        </Badge>
                      </div>
                      <p className="text-gray-400">{attack.description}</p>
                    </div>
                    <div className="flex items-center gap-2">
                      <Button variant="outline" size="sm" className="gap-1">
                        <Play className="h-3 w-3" />
                        Run
                      </Button>
                      <Button variant="ghost" size="icon" className="p-2">
                        <Settings className="h-4 w-4" />
                      </Button>
                    </div>
                  </div>
                </div>
              ))}
            </CardContent>
          </Card>
        </TabPanel>

        {/* Reports Tab */}
        <TabPanel value="reports" className="space-y-4">
          <Card variant="elevated" padding="lg">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Terminal className="h-5 w-5" />
                Red Team Reports
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              {[
                { title: 'Q1 2024 Adversarial Robustness Assessment', date: '2024-03-31', findings: 23, critical: 3, high: 8, status: 'published' },
                { title: 'Audio Deepfake Detection Evasion Report', date: '2024-02-15', findings: 12, critical: 1, high: 4, status: 'published' },
                { title: 'Multi-Modal Fusion Bypass Analysis', date: '2024-01-30', findings: 8, critical: 0, high: 3, status: 'draft' },
                { title: 'Transfer Attack Effectiveness Study', date: '2024-01-15', findings: 15, critical: 2, high: 5, status: 'published' },
              ].map((report, i) => (
                <div key={i} className="p-4 rounded-xl bg-trustguard-surface border border-trustguard-border hover:border-trustguard-teal/30 transition-colors">
                  <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
                    <div>
                      <h4 className="font-bold text-white">{report.title}</h4>
                      <div className="flex flex-wrap items-center gap-4 mt-2 text-sm text-gray-400">
                        <span>{formatRelativeTime(report.date)}</span>
                        <Badge variant="outline" size="sm">{report.findings} findings</Badge>
                        <Badge variant={report.critical > 0 ? 'danger' : 'outline'} size="sm">{report.critical} critical</Badge>
                        <Badge variant={report.high > 0 ? 'warning' : 'outline'} size="sm">{report.high} high</Badge>
                        <Badge variant={report.status === 'published' ? 'success' : 'outline'} size="sm">{report.status}</Badge>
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
                        <Settings className="h-4 w-4" />
                      </Button>
                    </div>
                  </div>
                </div>
              ))}
            </CardContent>
          </Card>
        </TabPanel>
      </Tabs>

      {/* New Campaign Modal */}
      {showNewCampaign && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80">
          <div className="bg-trustguard-card border border-trustguard-border rounded-2xl p-6 w-full max-w-2xl max-h-[90vh] overflow-y-auto">
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-xl font-bold">New Red Team Campaign</h2>
              <Button variant="ghost" size="icon" onClick={() => setShowNewCampaign(false)}>
                <XCircle className="h-5 w-5" />
              </Button>
            </div>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-300 mb-1">Campaign Name</label>
                <Input
                  value={newCampaign.name}
                  onChange={(e) => setNewCampaign({...newCampaign, name: e.target.value})}
                  placeholder="e.g., Deepfake Detection Evasion Test"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-300 mb-1">Description</label>
                <Textarea
                  value={newCampaign.description}
                  onChange={(e) => setNewCampaign({...newCampaign, description: e.target.value})}
                  placeholder="Describe the campaign objectives..."
                  rows={3}
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-300 mb-1">Target Model</label>
                <Select value={newCampaign.target_model} onValueChange={(v) => setNewCampaign({...newCampaign, target_model: v})}>
                  <SelectTrigger className="w-full"><SelectValue placeholder="Select target model" /></SelectTrigger>
                  <SelectContent>
                    {targetModels.map(m => <SelectItem key={m} value={m}>{m}</SelectItem>)}
                  </SelectContent>
                </Select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-300 mb-1">Attack Type</label>
                <Select value={newCampaign.attack_type} onValueChange={(v) => setNewCampaign({...newCampaign, attack_type: v})}>
                  <SelectTrigger className="w-full"><SelectValue placeholder="Select attack type" /></SelectTrigger>
                  <SelectContent>
                    {attackTypes.map(a => <SelectItem key={a.value} value={a.value}>{a.label}</SelectItem>)}
                  </SelectContent>
                </Select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-300 mb-1">Iterations</label>
                <Input
                  type="number"
                  value={newCampaign.iterations}
                  onChange={(e) => setNewCampaign({...newCampaign, iterations: parseInt(e.target.value)})}
                  min={100}
                  max={100000}
                  step={100}
                />
              </div>
              <div className="flex justify-end gap-3 pt-4 border-t border-trustguard-border">
                <Button variant="outline" onClick={() => setShowNewCampaign(false)}>Cancel</Button>
                <Button onClick={() => { setShowNewCampaign(false); alert('Campaign created!') }} className="gap-2">
                  <Zap className="h-4 w-4" />
                  Launch Campaign
                </Button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
