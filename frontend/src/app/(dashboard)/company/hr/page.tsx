'use client'

import { useState } from 'react'
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Badge } from '@/components/ui/Badge'
import { Input } from '@/components/ui/Input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/Select'
import { Tabs, TabsList, Tab, TabsContent } from '@/components/ui/Tabs'
import { Avatar, AvatarImage, AvatarFallback } from '@/components/ui/Avatar'
import { DataTable, Column } from '@/components/company/DataTable'
import { Modal, ConfirmDialog } from '@/components/company/Modals'
import { useRecruitmentPipelines, useCreateRecruitmentPipeline, useUpdateRecruitmentPipeline, useAddCandidate, useMoveCandidateStage } from '@/hooks/useCompany'
import { useDepartments } from '@/hooks/useCompany'
import { RecruitmentPipeline, Candidate } from '@/types'
import {
  Plus,
  Search,
  Filter,
  ChevronDown,
  ChevronUp,
  Download,
  Edit,
  Trash2,
  User,
  Mail,
  Phone,
  MapPin,
  Calendar,
  DollarSign,
  Award,
  MoreVertical,
  X,
  RefreshCw,
  ArrowRight,
  ArrowLeft,
  FileText,
  UserPlus,
  Briefcase,
  Target,
  Clock,
  CheckCircle,
  XCircle,
  AlertCircle,
} from 'lucide-react'
import { cn, formatCurrency } from '@/lib/utils'
import { format } from 'date-fns'

const stages = [
  { id: 'applied', label: 'Applied', color: 'gray', icon: FileText },
  { id: 'screening', label: 'Screening', color: 'blue', icon: User },
  { id: 'phone', label: 'Phone Screen', color: 'indigo', icon: Phone },
  { id: 'technical', label: 'Technical', color: 'purple', icon: Briefcase },
  { id: 'onsite', label: 'Onsite', color: 'orange', icon: Target },
  { id: 'offer', label: 'Offer', color: 'yellow', icon: DollarSign },
  { id: 'hired', label: 'Hired', color: 'green', icon: CheckCircle },
  { id: 'rejected', label: 'Rejected', color: 'red', icon: XCircle },
]

const stageColors = {
  applied: 'text-gray-400 bg-gray-900/50 border-gray-700',
  screening: 'text-blue-400 bg-blue-900/50 border-blue-700',
  phone: 'text-indigo-400 bg-indigo-900/50 border-indigo-700',
  technical: 'text-purple-400 bg-purple-900/50 border-purple-700',
  onsite: 'text-orange-400 bg-orange-900/50 border-orange-700',
  offer: 'text-yellow-400 bg-yellow-900/50 border-yellow-700',
  hired: 'text-green-400 bg-green-900/50 border-green-700',
  rejected: 'text-red-400 bg-red-900/50 border-red-700',
}

const mockPipelines: RecruitmentPipeline[] = [
  {
    id: '1',
    title: 'Senior Backend Engineer',
    departmentId: '2',
    departmentName: 'Engineering',
    status: 'interviewing',
    priority: 'high',
    openings: 2,
    filled: 0,
    hiringManagerId: '1',
    hiringManagerName: 'Sarah Chen',
    createdAt: '2024-01-15',
    updatedAt: '2024-01-20',
    targetStartDate: '2024-03-01',
    budget: 350000,
    candidates: [
      {
        id: 'c1',
        firstName: 'Alex',
        lastName: 'Johnson',
        email: 'alex.johnson@email.com',
        phone: '+1-555-1001',
        resumeUrl: '',
        linkedinUrl: 'linkedin.com/in/alexjohnson',
        portfolioUrl: '',
        stage: 'technical',
        source: 'linkedin',
        skills: ['Node.js', 'PostgreSQL', 'AWS', 'Docker', 'Kubernetes'],
        experience: 6,
        expectedSalary: 175000,
        currentSalary: 160000,
        noticePeriod: 30,
        rating: 4.5,
        notes: 'Strong backend experience, good system design',
        appliedAt: '2024-01-18',
        updatedAt: '2024-01-22',
      },
      {
        id: 'c2',
        firstName: 'Maria',
        lastName: 'Garcia',
        email: 'maria.garcia@email.com',
        phone: '+1-555-1002',
        resumeUrl: '',
        linkedinUrl: 'linkedin.com/in/mariagarcia',
        portfolioUrl: '',
        stage: 'onsite',
        source: 'referral',
        skills: ['Python', 'Django', 'PostgreSQL', 'Redis', 'GraphQL'],
        experience: 5,
        expectedSalary: 165000,
        currentSalary: 150000,
        noticePeriod: 15,
        rating: 4.7,
        notes: 'Referred by Sarah Chen, excellent cultural fit',
        appliedAt: '2024-01-20',
        updatedAt: '2024-01-23',
      },
    ],
  },
  {
    id: '2',
    title: 'Product Designer',
    departmentId: '3',
    departmentName: 'Product & Design',
    status: 'screening',
    priority: 'medium',
    openings: 1,
    filled: 0,
    hiringManagerId: '4',
    hiringManagerName: 'David Kim',
    createdAt: '2024-01-20',
    updatedAt: '2024-01-22',
    targetStartDate: '2024-03-15',
    budget: 150000,
    candidates: [
      {
        id: 'c3',
        firstName: 'Jordan',
        lastName: 'Lee',
        email: 'jordan.lee@email.com',
        phone: '+1-555-1003',
        resumeUrl: '',
        linkedinUrl: 'linkedin.com/in/jordanlee',
        portfolioUrl: 'jordandlee.design',
        stage: 'screening',
        source: 'career_page',
        skills: ['Figma', 'Prototyping', 'Design Systems', 'User Research', 'Accessibility'],
        experience: 4,
        expectedSalary: 140000,
        currentSalary: 125000,
        noticePeriod: 30,
        rating: 4.2,
        notes: 'Strong portfolio, good design thinking',
        appliedAt: '2024-01-21',
        updatedAt: '2024-01-22',
      },
    ],
  },
  {
    id: '3',
    title: 'Account Executive',
    departmentId: '4',
    departmentName: 'Sales & Marketing',
    status: 'offer',
    priority: 'high',
    openings: 3,
    filled: 1,
    hiringManagerId: '5',
    hiringManagerName: 'Jennifer Martinez',
    createdAt: '2024-01-10',
    updatedAt: '2024-01-25',
    targetStartDate: '2024-02-15',
    budget: 400000,
    candidates: [
      {
        id: 'c4',
        firstName: 'Taylor',
        lastName: 'Smith',
        email: 'taylor.smith@email.com',
        phone: '+1-555-1004',
        resumeUrl: '',
        linkedinUrl: 'linkedin.com/in/taylorsmith',
        portfolioUrl: '',
        stage: 'offer',
        source: 'job_board',
        skills: ['Salesforce', 'Cold Calling', 'Negotiation', 'Enterprise Sales', 'SaaS'],
        experience: 3,
        expectedSalary: 130000,
        currentSalary: 115000,
        noticePeriod: 14,
        rating: 4.3,
        notes: 'Strong track record, ready to close',
        appliedAt: '2024-01-12',
        updatedAt: '2024-01-24',
      },
      {
        id: 'c5',
        firstName: 'Morgan',
        lastName: 'Davis',
        email: 'morgan.davis@email.com',
        phone: '+1-555-1005',
        resumeUrl: '',
        linkedinUrl: 'linkedin.com/in/morgandavis',
        portfolioUrl: '',
        stage: 'hired',
        source: 'recruiter',
        skills: ['HubSpot', 'Outbound', 'Account Management', 'SaaS Sales', 'Lead Generation'],
        experience: 4,
        expectedSalary: 135000,
        currentSalary: 120000,
        noticePeriod: 30,
        rating: 4.6,
        notes: 'Accepted offer, starting Feb 15',
        appliedAt: '2024-01-15',
        updatedAt: '2024-01-25',
      },
    ],
  },
  {
    id: '4',
    title: 'DevOps Engineer',
    departmentId: '2',
    departmentName: 'Engineering',
    status: 'open',
    priority: 'urgent',
    openings: 1,
    filled: 0,
    hiringManagerId: '1',
    hiringManagerName: 'Sarah Chen',
    createdAt: '2024-01-22',
    updatedAt: '2024-01-22',
    targetStartDate: '2024-02-01',
    budget: 180000,
    candidates: [],
  },
  {
    id: '5',
    title: 'HR Business Partner',
    departmentId: '5',
    departmentName: 'Operations & HR',
    status: 'closed',
    priority: 'low',
    openings: 1,
    filled: 1,
    hiringManagerId: '6',
    hiringManagerName: 'Robert Thompson',
    createdAt: '2023-12-01',
    updatedAt: '2024-01-05',
    targetStartDate: '2024-01-15',
    budget: 120000,
    candidates: [
      {
        id: 'c6',
        firstName: 'Casey',
        lastName: 'Wilson',
        email: 'casey.wilson@email.com',
        phone: '+1-555-1006',
        resumeUrl: '',
        linkedinUrl: 'linkedin.com/in/caseywilson',
        portfolioUrl: '',
        stage: 'hired',
        source: 'referral',
        skills: ['Employee Relations', 'HRIS', 'Performance Management', 'Benefits', 'Compliance'],
        experience: 5,
        expectedSalary: 115000,
        currentSalary: 105000,
        noticePeriod: 30,
        rating: 4.4,
        notes: 'Hired, started Jan 15',
        appliedAt: '2023-12-05',
        updatedAt: '2024-01-05',
      },
    ],
  },
]

const stages = [
  { id: 'applied', label: 'Applied', color: 'gray', icon: FileText },
  { id: 'screening', label: 'Screening', color: 'blue', icon: User },
  { id: 'phone', label: 'Phone Screen', color: 'indigo', icon: Phone },
  { id: 'technical', label: 'Technical', color: 'purple', icon: Briefcase },
  { id: 'onsite', label: 'Onsite', color: 'orange', icon: Target },
  { id: 'offer', label: 'Offer', color: 'yellow', icon: DollarSign },
  { id: 'hired', label: 'Hired', color: 'green', icon: CheckCircle },
  { id: 'rejected', label: 'Rejected', color: 'red', icon: XCircle },
]

const stageColors = {
  applied: 'text-gray-400 bg-gray-900/50 border-gray-700',
  screening: 'text-blue-400 bg-blue-900/50 border-blue-700',
  phone: 'text-indigo-400 bg-indigo-900/50 border-indigo-700',
  technical: 'text-purple-400 bg-purple-900/50 border-purple-700',
  onsite: 'text-orange-400 bg-orange-900/50 border-orange-700',
  offer: 'text-yellow-400 bg-yellow-900/50 border-yellow-700',
  hired: 'text-green-400 bg-green-900/50 border-green-700',
  rejected: 'text-red-400 bg-red-900/50 border-red-700',
}

export default function HRDashboard() {
  const [activeTab, setActiveTab] = useState<'pipelines' | 'candidates' | 'onboarding' | 'analytics'>('pipelines')
  const [showPipelineModal, setShowPipelineModal] = useState(false)
  const [showCandidateModal, setShowCandidateModal] = useState(false)
  const [editingPipeline, setEditingPipeline] = useState<RecruitmentPipeline | null>(null)
  const [selectedPipeline, setSelectedPipeline] = useState<RecruitmentPipeline | null>(null)
  const [deleteConfirm, setDeleteConfirm] = useState<string | null>(null)

  const { data: departmentsData } = useDepartments()
  const { mutate: createPipeline, loading: creatingPipeline } = useCreateRecruitmentPipeline()
  const { mutate: updatePipeline, loading: updatingPipeline } = useUpdateRecruitmentPipeline()
  const { mutate: addCandidate, loading: addingCandidate } = useAddCandidate()
  const { mutate: moveCandidate, loading: movingCandidate } = useMoveCandidateStage()

  const departments = departmentsData?.data || [
    { id: '1', name: 'Executive Leadership', code: 'EXEC' },
    { id: '2', name: 'Engineering', code: 'ENG' },
    { id: '3', name: 'Product & Design', code: 'PROD' },
    { id: '4', name: 'Sales & Marketing', code: 'SALES' },
    { id: '5', name: 'Operations & HR', code: 'OPS' },
  ]

  const pipelines = mockPipelines

  const openCreatePipelineModal = () => {
    setEditingPipeline(null)
    setShowPipelineModal(true)
  }

  const openEditPipelineModal = (pipeline: RecruitmentPipeline) => {
    setEditingPipeline(pipeline)
    setShowPipelineModal(true)
  }

  const handlePipelineSubmit = async (data: Partial<RecruitmentPipeline>) => {
    try {
      if (editingPipeline) {
        await updatePipeline(editingPipeline.id, data)
      } else {
        await createPipeline(data)
      }
      setShowPipelineModal(false)
      setEditingPipeline(null)
    } catch (error) {
      console.error('Error saving pipeline:', error)
    }
  }

  const handleAddCandidate = async (data: Partial<Candidate>) => {
    try {
      if (selectedPipeline) {
        await addCandidate(selectedPipeline.id, data)
        setShowCandidateModal(false)
      }
    } catch (error) {
      console.error('Error adding candidate:', error)
    }
  }

  const handleMoveCandidate = async (candidateId: string, newStage: string) => {
    try {
      if (selectedPipeline) {
        await moveCandidate(selectedPipeline.id, candidateId, newStage)
      }
    } catch (error) {
      console.error('Error moving candidate:', error)
    }
  }

  const stats = {
    totalOpenings: pipelines.reduce((sum, p) => sum + p.openings, 0),
    totalFilled: pipelines.reduce((sum, p) => sum + p.filled, 0),
    activePipelines: pipelines.filter(p => p.status !== 'closed' && p.status !== 'hired').length,
    totalCandidates: pipelines.reduce((sum, p) => sum + p.candidates.length, 0),
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-white">HR Dashboard</h1>
          <p className="text-trustguard-teal-light mt-1">Recruitment pipeline, skill registry, onboarding tracking</p>
        </div>
        <Button onClick={openCreatePipelineModal} className="gap-2">
          <Plus className="h-4 w-4" />
          <span className="hidden sm:inline">New Position</span>
        </Button>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-trustguard-teal-light text-sm font-medium">Open Positions</p>
                <p className="text-3xl font-bold text-white font-mono">{stats.totalOpenings}</p>
              </div>
              <div className="w-12 h-12 rounded-xl bg-trustguard-teal/20 flex items-center justify-center">
                <Briefcase className="h-6 w-6 text-trustguard-teal" />
              </div>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-trustguard-teal-light text-sm font-medium">Positions Filled</p>
                <p className="text-3xl font-bold text-white font-mono">{stats.totalFilled}</p>
              </div>
              <div className="w-12 h-12 rounded-xl bg-trustguard-green/20 flex items-center justify-center">
                <CheckCircle className="h-6 w-6 text-trustguard-green" />
              </div>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-trustguard-teal-light text-sm font-medium">Active Pipelines</p>
                <p className="text-3xl font-bold text-white font-mono">{stats.activePipelines}</p>
              </div>
              <div className="w-12 h-12 rounded-xl bg-trustguard-yellow/20 flex items-center justify-center">
                <Target className="h-6 w-6 text-trustguard-yellow" />
              </div>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-trustguard-teal-light text-sm font-medium">Total Candidates</p>
                <p className="text-3xl font-bold text-white font-mono">{stats.totalCandidates}</p>
              </div>
              <div className="w-12 h-12 rounded-xl bg-trustguard-purple/20 flex items-center justify-center">
                <UserPlus className="h-6 w-6 text-trustguard-purple" />
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      <Tabs value={activeTab} onValueChange={setActiveTab} className="space-y-6">
        <TabsList className="grid w-full grid-cols-4 bg-trustguard-surface border border-trustguard-border rounded-xl p-1">
          <Tab value="pipelines" className="text-sm">Pipelines</Tab>
          <Tab value="candidates" className="text-sm">All Candidates</Tab>
          <Tab value="onboarding" className="text-sm">Onboarding</Tab>
          <Tab value="analytics" className="text-sm">Analytics</Tab>
        </TabsList>

        <TabsContent value="pipelines" className="space-y-6 animate-fade-in">
          <div className="flex gap-4 overflow-x-auto pb-4">
            {stages.map(stage => {
              const stagePipelines = pipelines.flatMap(p =>
                p.candidates.filter(c => c.stage === stage.id).map(c => ({ ...c, pipelineId: p.id, pipelineTitle: p.title }))
              )
              return (
                <div key={stage.id} className="min-w-[320px] max-w-[360px] flex-shrink-0">
                  <div className={cn('bg-trustguard-surface border border-trustguard-border rounded-2xl p-4 flex flex-col h-full', stageColors[stage.id as keyof typeof stageColors])}>
                    <div className="flex items-center justify-between mb-4">
                      <div className="flex items-center gap-2">
                        <stage.icon className="h-5 w-5" />
                        <h3 className="font-bold text-white">{stage.label}</h3>
                      </div>
                      <Badge variant="outline" className="text-xs">{stagePipelines.length}</Badge>
                    </div>
                    <div className="flex-1 overflow-y-auto space-y-3">
                      {stagePipelines.length === 0 ? (
                        <div className="text-center text-gray-500 py-8 text-sm">No candidates</div>
                      ) : (
                        stagePipelines.map((candidate, index) => (
                          <div
                            key={candidate.id}
                            className="bg-trustguard-bg border border-trustguard-border rounded-xl p-3 hover:border-trustguard-teal/30 transition-colors cursor-pointer"
                            onClick={() => { setSelectedPipeline(pipelines.find(p => p.id === candidate.pipelineId)!); setShowCandidateModal(true); }}
                          >
                            <div className="flex items-start justify-between gap-2">
                              <div className="flex-1 min-w-0">
                                <p className="font-medium text-white truncate">{candidate.firstName} {candidate.lastName}</p>
                                <p className="text-xs text-gray-400 truncate">{candidate.email}</p>
                                <p className="text-xs text-trustguard-teal-light truncate mt-1">{candidate.pipelineTitle}</p>
                              </div>
                              {candidate.stage !== 'hired' && candidate.stage !== 'rejected' && (
                                <div className="flex gap-1">
                                  <Button variant="ghost" size="icon" className="h-6 w-6 p-0" onClick={(e) => { e.stopPropagation(); handleMoveCandidate(candidate.id, stages[stages.findIndex(s => s.id === candidate.stage) - 1]?.id || candidate.stage); }}>
                                    <ArrowLeft className="h-3 w-3" />
                                  </Button>
                                  <Button variant="ghost" size="icon" className="h-6 w-6 p-0" onClick={(e) => { e.stopPropagation(); handleMoveCandidate(candidate.id, stages[stages.findIndex(s => s.id === candidate.stage) + 1]?.id || candidate.stage); }}>
                                    <ArrowRight className="h-3 w-3" />
                                  </Button>
                                </div>
                              )}
                            </div>
                            <div className="flex flex-wrap gap-1 mt-2">
                              {candidate.skills.slice(0, 3).map(skill => (
                                <Badge key={skill} variant="outline" className="text-xs text-gray-400 border-gray-600">{skill}</Badge>
                              ))}
                              {candidate.skills.length > 3 && (
                                <Badge variant="outline" className="text-xs text-gray-400 border-gray-600">+{candidate.skills.length - 3}</Badge>
                              )}
                            </div>
                          </div>
                        ))
                      )}
                    </div>
                    <Button variant="outline" size="sm" className="mt-3 justify-center" onClick={() => { setSelectedPipeline(pipelines[0]); setShowCandidateModal(true); }}>
                      <Plus className="h-4 w-4" /> Add Candidate
                    </Button>
                  </div>
                </div>
              )
            })}
          </div>
        </TabsContent>

        <TabsContent value="candidates" className="animate-fade-in">
          <Card>
            <CardHeader>
              <CardTitle>All Candidates</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead>
                    <tr className="border-b border-trustguard-border">
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Candidate</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Position</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Stage</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Source</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Experience</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Expected Salary</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Rating</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Applied</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-trustguard-border">
                    {pipelines.flatMap(p => p.candidates.map(c => ({ ...c, pipeline: p }))).map((item, i) => (
                      <tr key={item.id} className="hover:bg-trustguard-bg/50">
                        <td className="p-3">
                          <div className="flex items-center gap-3">
                            <Avatar className="w-8 h-8">
                              <AvatarFallback>{item.firstName[0]}{item.lastName[0]}</AvatarFallback>
                            </Avatar>
                            <div>
                              <p className="font-medium text-white">{item.firstName} {item.lastName}</p>
                              <p className="text-xs text-gray-400">{item.email}</p>
                            </div>
                          </div>
                        </td>
                        <td className="p-3 text-gray-300">{item.pipeline.title}</td>
                        <td className="p-3">
                          <Badge className={cn('variant-outline', stageColors[item.stage as keyof typeof stageColors])}>
                            {stages.find(s => s.id === item.stage)?.label}
                          </Badge>
                        </td>
                        <td className="p-3 text-gray-300 capitalize">{item.source.replace('_', ' ')}</td>
                        <td className="p-3 text-gray-300">{item.experience} years</td>
                        <td className="p-3 font-mono text-trustguard-yellow">{formatCurrency(item.expectedSalary || 0)}</td>
                        <td className="p-3">
                          <div className="flex items-center gap-1">
                            <Award className="h-3 w-3 text-trustguard-yellow" />
                            <span className="font-mono">{item.rating?.toFixed(1) || 'N/A'}</span>
                          </div>
                        </td>
                        <td className="p-3 text-gray-400">{format(new Date(item.appliedAt), 'MMM d, yyyy')}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="onboarding" className="animate-fade-in">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <Card>
              <CardHeader>
                <CardTitle>New Hires - Onboarding Progress</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {[
                    { name: 'Morgan Davis', role: 'Account Executive', startDate: '2024-02-15', progress: 75, tasks: ['IT Setup', 'HR Orientation', 'Team Intro', 'Product Training', 'First Project'] },
                    { name: 'Casey Wilson', role: 'HR Business Partner', startDate: '2024-01-15', progress: 100, tasks: ['IT Setup', 'HR Orientation', 'Team Intro', 'Policy Review', 'First Week Check-in'] },
                  ].map((hire, i) => (
                    <div key={i} className="p-4 bg-trustguard-bg border border-trustguard-border rounded-xl">
                      <div className="flex items-start justify-between mb-3">
                        <div>
                          <p className="font-bold text-white">{hire.name}</p>
                          <p className="text-trustguard-teal-light text-sm">{hire.role}</p>
                          <p className="text-xs text-gray-400 mt-1">Starts: {format(new Date(hire.startDate), 'MMM d, yyyy')}</p>
                        </div>
                        <Badge variant="outline" className={hire.progress === 100 ? 'text-trustguard-green border-trustguard-green/30' : 'text-trustguard-yellow border-trustguard-yellow/30'}>
                          {hire.progress === 100 ? 'Complete' : 'In Progress'}
                        </Badge>
                      </div>
                      <div className="w-full h-2 bg-trustguard-border rounded-full overflow-hidden">
                        <div className="h-full bg-trustguard-teal rounded-full transition-all" style={{ width: `${hire.progress}%` }} />
                      </div>
                      <p className="text-sm text-gray-400 mt-2">{hire.progress}% complete</p>
                      <div className="grid grid-cols-2 gap-2 mt-3">
                        {hire.tasks.map((task, ti) => (
                          <div key={ti} className="flex items-center gap-2 text-sm">
                            <div className="w-4 h-4 rounded border-2 border-trustguard-teal flex items-center justify-center" />
                            <span className="text-gray-300">{task}</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Onboarding Checklist Template</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {[
                    'IT Equipment Setup (Laptop, Access, Accounts)',
                    'HR Orientation & Paperwork',
                    'Team Introductions & Buddy Assignment',
                    'Product & Architecture Training',
                    'Security & Compliance Training',
                    'First Project Assignment',
                    '30-Day Check-in Meeting',
                    '60-Day Performance Review',
                    '90-Day Full Integration Review',
                  ].map((task, i) => (
                    <div key={i} className="flex items-center gap-3 p-3 bg-trustguard-bg border border-trustguard-border rounded-xl">
                      <input type="checkbox" className="w-4 h-4 rounded border-trustguard-border bg-trustguard-surface text-trustguard-teal" />
                      <span className="text-white">{task}</span>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </div>
        </TabsContent>

        <TabsContent value="analytics" className="animate-fade-in">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <Card>
              <CardHeader>
                <CardTitle>Time to Fill by Department</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {[
                    { dept: 'Engineering', avgDays: 45, positions: 8 },
                    { dept: 'Sales & Marketing', avgDays: 32, positions: 5 },
                    { dept: 'Product & Design', avgDays: 38, positions: 3 },
                    { dept: 'Operations & HR', avgDays: 28, positions: 2 },
                  ].map((item, i) => (
                    <div key={i} className="p-4 bg-trustguard-bg border border-trustguard-border rounded-xl">
                      <div className="flex items-center justify-between mb-2">
                        <span className="font-medium text-white">{item.dept}</span>
                        <span className="font-mono text-trustguard-teal">{item.avgDays} days avg</span>
                      </div>
                      <div className="w-full h-2 bg-trustguard-border rounded-full overflow-hidden">
                        <div className="h-full bg-trustguard-teal rounded-full" style={{ width: `${Math.min(100, (60 - item.avgDays) / 60 * 100)}%` }} />
                      </div>
                      <p className="text-xs text-gray-400 mt-1">{item.positions} positions filled this quarter</p>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Source Effectiveness</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {[
                    { source: 'Referral', hires: 12, conversion: 42, cost: 0 },
                    { source: 'LinkedIn', hires: 8, conversion: 18, cost: 15000 },
                    { source: 'Career Page', hires: 5, conversion: 12, cost: 5000 },
                    { source: 'Job Boards', hires: 3, conversion: 8, cost: 8000 },
                    { source: 'Recruiter', hires: 4, conversion: 25, cost: 25000 },
                  ].map((item, i) => (
                    <div key={i} className="p-4 bg-trustguard-bg border border-trustguard-border rounded-xl">
                      <div className="flex items-center justify-between mb-2">
                        <span className="font-medium text-white">{item.source}</span>
                        <span className="font-mono text-trustguard-green">{item.hires} hires</span>
                      </div>
                      <div className="grid grid-cols-3 gap-4 text-sm">
                        <div>
                          <p className="text-gray-400">Conversion</p>
                          <p className="font-bold text-white">{item.conversion}%</p>
                        </div>
                        <div>
                          <p className="text-gray-400">Cost/Hire</p>
                          <p className="font-bold text-white">{formatCurrency(item.cost / Math.max(1, item.hires))}</p>
                        </div>
                        <div>
                          <p className="text-gray-400">Total Cost</p>
                          <p className="font-bold text-white">{formatCurrency(item.cost)}</p>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </div>
        </TabsContent>
      </Tabs>

      <Modal
        isOpen={showPipelineModal}
        onClose={() => { setShowPipelineModal(false); setEditingPipeline(null); }}
        title={editingPipeline ? 'Edit Position' : 'Create New Position'}
        size="lg"
        footer={
          <>
            <Button variant="ghost" onClick={() => { setShowPipelineModal(false); setEditingPipeline(null); }}>
              Cancel
            </Button>
            <Button onClick={() => {}} loading={creatingPipeline || updatingPipeline}>
              {editingPipeline ? 'Save Changes' : 'Create Position'}
            </Button>
          </>
        }
      >
        <PipelineForm pipeline={editingPipeline} departments={departments} onSubmit={handlePipelineSubmit} />
      </Modal>

      <Modal
        isOpen={showCandidateModal}
        onClose={() => { setShowCandidateModal(false); setSelectedPipeline(null); }}
        title={selectedPipeline ? `Add Candidate to ${selectedPipeline.title}` : 'Add Candidate'}
        size="lg"
        footer={
          <>
            <Button variant="ghost" onClick={() => { setShowCandidateModal(false); setSelectedPipeline(null); }}>
              Cancel
            </Button>
            <Button onClick={() => {}} loading={addingCandidate}>
              Add Candidate
            </Button>
          </>
        }
      >
        <CandidateForm pipeline={selectedPipeline} onSubmit={handleAddCandidate} />
      </Modal>
    </div>
  )
}

function PipelineForm({ pipeline, departments, onSubmit }: { pipeline: RecruitmentPipeline | null; departments: any[]; onSubmit: (data: Partial<RecruitmentPipeline>) => void }) {
  const [formData, setFormData] = useState<Partial<RecruitmentPipeline>>({
    title: '',
    departmentId: '',
    status: 'open',
    priority: 'medium',
    openings: 1,
    hiringManagerId: '',
    targetStartDate: '',
    budget: undefined,
  })

  if (pipeline) {
    setFormData({
      title: pipeline.title,
      departmentId: pipeline.departmentId,
      status: pipeline.status,
      priority: pipeline.priority,
      openings: pipeline.openings,
      hiringManagerId: pipeline.hiringManagerId,
      targetStartDate: pipeline.targetStartDate?.split('T')[0] || '',
      budget: pipeline.budget,
    })
  }

  return (
    <form onSubmit={e => { e.preventDefault(); onSubmit(formData); }} className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-white mb-1">Position Title *</label>
          <Input
            value={formData.title || ''}
            onChange={e => setFormData({ ...formData, title: e.target.value })}
            placeholder="Senior Backend Engineer"
            required
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">Department *</label>
          <Select value={formData.departmentId || ''} onValueChange={value => setFormData({ ...formData, departmentId: value })}>
            <SelectTrigger><SelectValue placeholder="Select department" /></SelectTrigger>
            <SelectContent>
              {departments.map(d => <SelectItem key={d.id} value={d.id}>{d.name}</SelectItem>)}
            </SelectContent>
          </Select>
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">Status *</label>
          <Select value={formData.status || 'open'} onValueChange={value => setFormData({ ...formData, status: value })}>
            <SelectTrigger><SelectValue /></SelectTrigger>
            <SelectContent>
              <SelectItem value="open">Open</SelectItem>
              <SelectItem value="screening">Screening</SelectItem>
              <SelectItem value="interviewing">Interviewing</SelectItem>
              <SelectItem value="offer">Offer</SelectItem>
              <SelectItem value="hired">Hired</SelectItem>
              <SelectItem value="closed">Closed</SelectItem>
            </SelectContent>
          </Select>
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">Priority *</label>
          <Select value={formData.priority || 'medium'} onValueChange={value => setFormData({ ...formData, priority: value })}>
            <SelectTrigger><SelectValue /></SelectTrigger>
            <SelectContent>
              <SelectItem value="low">Low</SelectItem>
              <SelectItem value="medium">Medium</SelectItem>
              <SelectItem value="high">High</SelectItem>
              <SelectItem value="urgent">Urgent</SelectItem>
            </SelectContent>
          </Select>
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">Openings *</label>
          <Input
            type="number"
            value={formData.openings || 1}
            onChange={e => setFormData({ ...formData, openings: parseInt(e.target.value) })}
            min="1"
            required
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">Hiring Manager *</label>
          <Select value={formData.hiringManagerId || ''} onValueChange={value => setFormData({ ...formData, hiringManagerId: value })}>
            <SelectTrigger><SelectValue placeholder="Select hiring manager" /></SelectTrigger>
            <SelectContent>
              <SelectItem value="1">Sarah Chen (VP Engineering)</SelectItem>
              <SelectItem value="4">David Kim (VP Product)</SelectItem>
              <SelectItem value="5">Jennifer Martinez (VP Sales)</SelectItem>
              <SelectItem value="6">Robert Thompson (VP Operations)</SelectItem>
            </SelectContent>
          </Select>
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">Target Start Date</label>
          <Input
            type="date"
            value={formData.targetStartDate || ''}
            onChange={e => setFormData({ ...formData, targetStartDate: e.target.value })}
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">Budget</label>
          <Input
            type="number"
            value={formData.budget || ''}
            onChange={e => setFormData({ ...formData, budget: e.target.value ? parseInt(e.target.value) : undefined })}
            placeholder="150000"
          />
        </div>
      </div>
    </form>
  )
}

function CandidateForm({ pipeline, onSubmit }: { pipeline: RecruitmentPipeline | null; onSubmit: (data: Partial<Candidate>) => void }) {
  const [formData, setFormData] = useState<Partial<Candidate>>({
    firstName: '',
    lastName: '',
    email: '',
    phone: '',
    resumeUrl: '',
    linkedinUrl: '',
    portfolioUrl: '',
    stage: 'applied',
    source: 'linkedin',
    skills: '',
    experience: undefined,
    expectedSalary: undefined,
    currentSalary: undefined,
    noticePeriod: undefined,
    notes: '',
  })

  return (
    <form onSubmit={e => { e.preventDefault(); onSubmit(formData); }} className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-white mb-1">First Name *</label>
          <Input
            value={formData.firstName || ''}
            onChange={e => setFormData({ ...formData, firstName: e.target.value })}
            placeholder="John"
            required
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">Last Name *</label>
          <Input
            value={formData.lastName || ''}
            onChange={e => setFormData({ ...formData, lastName: e.target.value })}
            placeholder="Doe"
            required
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">Email *</label>
          <Input
            type="email"
            value={formData.email || ''}
            onChange={e => setFormData({ ...formData, email: e.target.value })}
            placeholder="john.doe@email.com"
            required
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">Phone</label>
          <Input
            value={formData.phone || ''}
            onChange={e => setFormData({ ...formData, phone: e.target.value })}
            placeholder="+1-555-0000"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">Stage *</label>
          <Select value={formData.stage || 'applied'} onValueChange={value => setFormData({ ...formData, stage: value })}>
            <SelectTrigger><SelectValue /></SelectTrigger>
            <SelectContent>
              {stages.map(s => <SelectItem key={s.id} value={s.id}>{s.label}</SelectItem>)}
            </SelectContent>
          </Select>
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">Source *</label>
          <Select value={formData.source || 'linkedin'} onValueChange={value => setFormData({ ...formData, source: value })}>
            <SelectTrigger><SelectValue /></SelectTrigger>
            <SelectContent>
              <SelectItem value="linkedin">LinkedIn</SelectItem>
              <SelectItem value="referral">Referral</SelectItem>
              <SelectItem value="job_board">Job Board</SelectItem>
              <SelectItem value="career_page">Career Page</SelectItem>
              <SelectItem value="recruiter">Recruiter</SelectItem>
              <SelectItem value="other">Other</SelectItem>
            </SelectContent>
          </Select>
        </div>
        <div className="md:col-span-2">
          <label className="block text-sm font-medium text-white mb-1">Skills (comma separated)</label>
          <Input
            value={formData.skills || ''}
            onChange={e => setFormData({ ...formData, skills: e.target.value })}
            placeholder="Node.js, PostgreSQL, AWS, Docker"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">Years of Experience</label>
          <Input
            type="number"
            value={formData.experience || ''}
            onChange={e => setFormData({ ...formData, experience: e.target.value ? parseInt(e.target.value) : undefined })}
            placeholder="5"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">Expected Salary</label>
          <Input
            type="number"
            value={formData.expectedSalary || ''}
            onChange={e => setFormData({ ...formData, expectedSalary: e.target.value ? parseInt(e.target.value) : undefined })}
            placeholder="150000"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">Current Salary</label>
          <Input
            type="number"
            value={formData.currentSalary || ''}
            onChange={e => setFormData({ ...formData, currentSalary: e.target.value ? parseInt(e.target.value) : undefined })}
            placeholder="130000"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">Notice Period (days)</label>
          <Input
            type="number"
            value={formData.noticePeriod || ''}
            onChange={e => setFormData({ ...formData, noticePeriod: e.target.value ? parseInt(e.target.value) : undefined })}
            placeholder="30"
          />
        </div>
        <div className="md:col-span-2">
          <label className="block text-sm font-medium text-white mb-1">Notes</label>
          <textarea
            value={formData.notes || ''}
            onChange={e => setFormData({ ...formData, notes: e.target.value })}
            placeholder="Additional notes about the candidate..."
            className="w-full bg-trustguard-bg border border-trustguard-border rounded-xl px-4 py-3 text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-trustguard-teal focus:border-transparent h-24 resize-none"
          />
        </div>
      </div>
    </form>
  )
}

import { useState } from 'react'
