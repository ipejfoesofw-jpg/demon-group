'use client'

import { useState, useMemo } from 'react'
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Badge } from '@/components/ui/Badge'
import { Input } from '@/components/ui/Input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/Select'
import { Tabs, TabsList, Tab, TabsContent } from '@/components/ui/Tabs'
import { Modal, ConfirmDialog } from '@/components/company/Modals'
import { useVerificationQueue, useVerificationStats, useAssignVerifier, useUpdateVerificationStatus, useCompleteVerificationChecklist } from '@/hooks/useCompany'
import { VerificationQueueItem, VerificationStats } from '@/types'
import {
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
  Shield,
  Eye,
  Gavel,
  ClipboardList,
  BarChart3,
} from 'lucide-react'
import { cn, formatCurrency } from '@/lib/utils'
import { format } from 'date-fns'

const mockQueue: VerificationQueueItem[] = [
  {
    id: 'v1',
    type: 'employee',
    subjectId: 'emp-11',
    subjectName: 'Alex Johnson',
    subjectType: 'candidate',
    status: 'pending',
    priority: 'high',
    assignedVerifierId: 'ver-1',
    assignedVerifierName: 'Sarah Chen',
    department: 'Engineering',
    requestedBy: 'emp-5',
    requesterName: 'Jennifer Martinez',
    evidence: [
      { id: 'e1', type: 'document', name: 'Resume', url: '', description: 'Candidate resume', verified: false },
      { id: 'e2', type: 'document', name: 'Degree Certificate', url: '', description: 'BS Computer Science', verified: false },
      { id: 'e3', type: 'reference_letter', name: 'Reference Letter', url: '', description: 'From previous employer', verified: false },
    ],
    checklist: [
      { id: 'c1', name: 'Identity Verification', description: 'Verify government-issued ID', required: true, completed: false },
      { id: 'c2', name: 'Education Verification', description: 'Confirm degree with institution', required: true, completed: false },
      { id: 'c3', name: 'Employment History', description: 'Verify past employment', required: true, completed: false },
      { id: 'c4', name: 'Reference Check', description: 'Contact professional references', required: false, completed: false },
      { id: 'c5', name: 'Background Check', description: 'Criminal background check', required: true, completed: false },
    ],
    deadline: '2024-02-15',
    createdAt: '2024-01-20',
    updatedAt: '2024-01-20',
  },
  {
    id: 'v2',
    type: 'document',
    subjectId: 'doc-5',
    subjectName: 'NDA Agreement - Vendor Corp',
    subjectType: 'vendor',
    status: 'in_progress',
    priority: 'medium',
    assignedVerifierId: 'ver-2',
    assignedVerifierName: 'Robert Thompson',
    department: 'Operations & HR',
    requestedBy: 'emp-6',
    requesterName: 'Robert Thompson',
    evidence: [
      { id: 'e4', type: 'document', name: 'Signed NDA', url: '', description: 'Fully executed NDA document', verified: true, verifiedAt: '2024-01-22', verifiedBy: 'ver-2' },
      { id: 'e5', type: 'document', name: 'Vendor W-9', url: '', description: 'Tax form', verified: false },
    ],
    checklist: [
      { id: 'c6', name: 'Document Authenticity', description: 'Verify signatures and notarization', required: true, completed: true, completedAt: '2024-01-22', completedBy: 'ver-2' },
      { id: 'c7', name: 'Legal Review', description: 'Legal team review of terms', required: true, completed: false },
      { id: 'c8', name: 'Compliance Check', description: 'Verify compliance with company policy', required: true, completed: false },
    ],
    deadline: '2024-02-10',
    createdAt: '2024-01-18',
    updatedAt: '2024-01-22',
  },
  {
    id: 'v3',
    type: 'skill',
    subjectId: 'skill-9',
    subjectName: 'GraphQL Certification',
    subjectType: 'employee',
    status: 'approved',
    priority: 'medium',
    assignedVerifierId: 'ver-1',
    assignedVerifierName: 'Sarah Chen',
    department: 'Engineering',
    requestedBy: 'emp-2',
    requesterName: 'Michael Rodriguez',
    evidence: [
      { id: 'e6', type: 'certificate', name: 'GraphQL Certification', url: '', description: 'Official certification from GraphQL Foundation', verified: true, verifiedAt: '2024-01-20', verifiedBy: 'ver-1' },
      { id: 'e7', type: 'test_result', name: 'Practical Assessment', url: '', description: 'Hands-on coding assessment results', verified: true, verifiedAt: '2024-01-21', verifiedBy: 'ver-1' },
    ],
    checklist: [
      { id: 'c9', name: 'Certificate Validation', description: 'Verify certificate authenticity', required: true, completed: true, completedAt: '2024-01-20', completedBy: 'ver-1' },
      { id: 'c10', name: 'Skill Assessment', description: 'Review practical assessment', required: true, completed: true, completedAt: '2024-01-21', completedBy: 'ver-1' },
    ],
    deadline: '2024-02-01',
    completedAt: '2024-01-21',
    createdAt: '2024-01-15',
    updatedAt: '2024-01-21',
  },
  {
    id: 'v4',
    type: 'background',
    subjectId: 'emp-12',
    subjectName: 'Maria Garcia',
    subjectType: 'candidate',
    status: 'flagged',
    priority: 'critical',
    assignedVerifierId: 'ver-3',
    assignedVerifierName: 'David Kim',
    department: 'Product & Design',
    requestedBy: 'emp-4',
    requesterName: 'David Kim',
    evidence: [
      { id: 'e8', type: 'document', name: 'Background Check Report', url: '', description: 'Third-party background check', verified: false },
      { id: 'e9', type: 'document', name: 'Discrepancy Notice', url: '', description: 'Address discrepancy found', verified: false },
    ],
    checklist: [
      { id: 'c11', name: 'Identity Verification', description: 'Verify government-issued ID', required: true, completed: true, completedAt: '2024-01-22', completedBy: 'ver-3' },
      { id: 'c12', name: 'Address Verification', description: 'Verify current and previous addresses', required: true, completed: false },
      { id: 'c13', name: 'Criminal Record Check', description: 'Check for criminal history', required: true, completed: true, completedAt: '2024-01-22', completedBy: 'ver-3' },
      { id: 'c14', name: 'Discrepancy Resolution', description: 'Resolve address discrepancy', required: true, completed: false },
    ],
    deadline: '2024-02-05',
    createdAt: '2024-01-19',
    updatedAt: '2024-01-23',
  },
  {
    id: 'v5',
    type: 'certification',
    subjectId: 'cert-3',
    subjectName: 'AWS Solutions Architect Associate',
    subjectType: 'employee',
    status: 'rejected',
    priority: 'low',
    assignedVerifierId: 'ver-1',
    assignedVerifierName: 'Sarah Chen',
    department: 'Engineering',
    requestedBy: 'emp-10',
    requesterName: 'Christopher Brown',
    evidence: [
      { id: 'e10', type: 'certificate', name: 'AWS Certificate', url: '', description: 'Claimed AWS certification', verified: false },
    ],
    checklist: [
      { id: 'c15', name: 'Certificate Validation', description: 'Verify certificate with AWS', required: true, completed: true, completedAt: '2024-01-20', completedBy: 'ver-1' },
      { id: 'c16', name: 'Expiration Check', description: 'Check if certification is current', required: true, completed: true, completedAt: '2024-01-20', completedBy: 'ver-1' },
    ],
    deadline: '2024-02-01',
    completedAt: '2024-01-20',
    createdAt: '2024-01-17',
    updatedAt: '2024-01-20',
  },
  {
    id: 'v6',
    type: 'reference',
    subjectId: 'emp-13',
    subjectName: 'Taylor Smith',
    subjectType: 'candidate',
    status: 'pending',
    priority: 'medium',
    assignedVerifierId: 'ver-2',
    assignedVerifierName: 'Robert Thompson',
    department: 'Sales & Marketing',
    requestedBy: 'emp-5',
    requesterName: 'Jennifer Martinez',
    evidence: [
      { id: 'e11', type: 'reference_letter', name: 'Reference 1', url: '', description: 'Former manager reference', verified: false },
      { id: 'e12', type: 'reference_letter', name: 'Reference 2', url: '', description: 'Peer reference', verified: false },
    ],
    checklist: [
      { id: 'c17', name: 'Reference 1 Contact', description: 'Contact and verify first reference', required: true, completed: false },
      { id: 'c18', name: 'Reference 2 Contact', description: 'Contact and verify second reference', required: true, completed: false },
      { id: 'c19', name: 'Employment Verification', description: 'Confirm employment dates and role', required: true, completed: false },
    ],
    deadline: '2024-02-20',
    createdAt: '2024-01-22',
    updatedAt: '2024-01-22',
  },
]

const mockStats: VerificationStats = {
  totalPending: 12,
  totalInProgress: 8,
  totalApproved: 45,
  totalRejected: 3,
  totalFlagged: 2,
  avgProcessingTime: 2.3,
  verifierWorkload: [
    { verifierId: 'ver-1', verifierName: 'Sarah Chen', verifierEmail: 'sarah.chen@demongroup.com', department: 'Engineering', assignedCount: 15, completedCount: 12, avgTimeToComplete: 1.8, slaBreaches: 0 },
    { verifierId: 'ver-2', verifierName: 'Robert Thompson', verifierEmail: 'robert.thompson@demongroup.com', department: 'Operations & HR', assignedCount: 10, completedCount: 8, avgTimeToComplete: 2.5, slaBreaches: 1 },
    { verifierId: 'ver-3', verifierName: 'David Kim', verifierEmail: 'david.kim@demongroup.com', department: 'Product & Design', assignedCount: 8, completedCount: 5, avgTimeToComplete: 3.2, slaBreaches: 2 },
    { verifierId: 'ver-4', verifierName: 'Jennifer Martinez', verifierEmail: 'jennifer.martinez@demongroup.com', department: 'Sales & Marketing', assignedCount: 12, completedCount: 10, avgTimeToComplete: 2.1, slaBreaches: 0 },
  ],
  slaCompliance: 92.5,
  byType: {
    employee: 25,
    document: 18,
    skill: 12,
    certification: 8,
    background: 6,
    reference: 10,
  },
  byDepartment: {
    Engineering: 28,
    'Sales & Marketing': 15,
    'Product & Design': 12,
    'Operations & HR': 10,
  },
}

const verifiers = [
  { id: 'ver-1', name: 'Sarah Chen', email: 'sarah.chen@demongroup.com', department: 'Engineering' },
  { id: 'ver-2', name: 'Robert Thompson', email: 'robert.thompson@demongroup.com', department: 'Operations & HR' },
  { id: 'ver-3', name: 'David Kim', email: 'david.kim@demongroup.com', department: 'Product & Design' },
  { id: 'ver-4', name: 'Jennifer Martinez', email: 'jennifer.martinez@demongroup.com', department: 'Sales & Marketing' },
]

const verificationTypes = ['employee', 'document', 'skill', 'certification', 'background', 'reference']
const priorities = ['low', 'medium', 'high', 'critical']
const statuses = ['pending', 'in_progress', 'approved', 'rejected', 'expired', 'flagged']

export default function VerificationCenter() {
  const [activeTab, setActiveTab] = useState<'queue' | 'stats' | 'workload' | 'evidence'>('queue')
  const [filters, setFilters] = useState({ status: '', type: '', department: '', priority: '' })
  const [searchQuery, setSearchQuery] = useState('')
  const [selectedItem, setSelectedItem] = useState<VerificationQueueItem | null>(null)
  const [showAssignModal, setShowAssignModal] = useState(false)
  const [assignVerifierId, setAssignVerifierId] = useState('')

  const { mutate: assignVerifier, loading: assigning } = useAssignVerifier()
  const { mutate: updateStatus, loading: updatingStatus } = useUpdateVerificationStatus()
  const { mutate: completeChecklist, loading: completingChecklist } = useCompleteVerificationChecklist()

  const queue = mockQueue
  const stats = mockStats

  const filteredQueue = useMemo(() => {
    let result = [...queue]
    if (searchQuery) {
      const q = searchQuery.toLowerCase()
      result = result.filter(item =>
        item.subjectName.toLowerCase().includes(q) ||
        item.subjectType.toLowerCase().includes(q) ||
        item.type.toLowerCase().includes(q) ||
        item.department.toLowerCase().includes(q) ||
        item.requesterName.toLowerCase().includes(q)
      )
    }
    if (filters.status) result = result.filter(item => item.status === filters.status)
    if (filters.type) result = result.filter(item => item.type === filters.type)
    if (filters.department) result = result.filter(item => item.department === filters.department)
    if (filters.priority) result = result.filter(item => item.priority === filters.priority)
    return result
  }, [queue, searchQuery, filters])

  const handleAssign = async () => {
    if (selectedItem && assignVerifierId) {
      try {
        await assignVerifier(selectedItem.id, assignVerifierId)
        setShowAssignModal(false)
        setSelectedItem(null)
        setAssignVerifierId('')
      } catch (error) {
        console.error('Error assigning verifier:', error)
      }
    }
  }

  const handleStatusChange = async (itemId: string, status: string) => {
    try {
      await updateStatus(itemId, status)
    } catch (error) {
      console.error('Error updating status:', error)
    }
  }

  const handleChecklistComplete = async (itemId: string, checklistItemId: string, completed: boolean) => {
    try {
      await completeChecklist(itemId, checklistItemId, completed)
    } catch (error) {
      console.error('Error completing checklist:', error)
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'pending': return 'text-trustguard-yellow border-trustguard-yellow/30'
      case 'in_progress': return 'text-trustguard-blue border-trustguard-blue/30'
      case 'approved': return 'text-trustguard-green border-trustguard-green/30'
      case 'rejected': return 'text-trustguard-red border-trustguard-red/30'
      case 'expired': return 'text-gray-400 border-gray-600'
      case 'flagged': return 'text-trustguard-red border-trustguard-red/30 bg-trustguard-red/10'
    }
  }

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'critical': return 'text-trustguard-red border-trustguard-red/30 bg-trustguard-red/10'
      case 'high': return 'text-trustguard-orange border-trustguard-orange/30'
      case 'medium': return 'text-trustguard-yellow border-trustguard-yellow/30'
      case 'low': return 'text-gray-400 border-gray-600'
    }
  }

  const getTypeIcon = (type: string) => {
    switch (type) {
      case 'employee': return <User className="h-3 w-3" />
      case 'document': return <FileText className="h-3 w-3" />
      case 'skill': return <Award className="h-3 w-3" />
      case 'certification': return <Shield className="h-3 w-3" />
      case 'background': return <ClipboardList className="h-3 w-3" />
      case 'reference': return <UserPlus className="h-3 w-3" />
      default: return <Shield className="h-3 w-3" />
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-white">Verification Center</h1>
          <p className="text-trustguard-teal-light mt-1">Verification queue, statistics, verifier workload, evidence review</p>
        </div>
        <div className="flex items-center gap-2">
          <Button variant="outline" onClick={() => setFilters({ status: '', type: '', department: '', priority: '' })} className="gap-2">
            <RefreshCw className="h-4 w-4" />
            <span className="hidden sm:inline">Clear Filters</span>
          </Button>
        </div>
      </div>

      <Tabs value={activeTab} onValueChange={setActiveTab} className="space-y-6">
        <TabsList className="grid w-full grid-cols-4 bg-trustguard-surface border border-trustguard-border rounded-xl p-1">
          <Tab value="queue" className="text-sm flex items-center gap-2">
            <ClipboardList className="h-4 w-4" /> Queue ({filteredQueue.length})
          </Tab>
          <Tab value="stats" className="text-sm flex items-center gap-2">
            <BarChart3 className="h-4 w-4" /> Statistics
          </Tab>
          <Tab value="workload" className="text-sm flex items-center gap-2">
            <Users className="h-4 w-4" /> Verifier Workload
          </Tab>
          <Tab value="evidence" className="text-sm flex items-center gap-2">
            <Eye className="h-4 w-4" /> Evidence Review
          </Tab>
        </TabsList>

        <TabsContent value="queue" className="animate-fade-in">
          <Card>
            <CardHeader className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
              <CardTitle>Verification Queue</CardTitle>
              <div className="flex items-center gap-2 flex-wrap">
                <Input
                  placeholder="Search verifications..."
                  value={searchQuery}
                  onChange={e => setSearchQuery(e.target.value)}
                  leftIcon={<Search className="h-4 w-4" />}
                  className="w-64"
                />
                <Select value={filters.status} onValueChange={value => setFilters({ ...filters, status: value })} className="w-36">
                  <SelectTrigger><SelectValue placeholder="Status" /></SelectTrigger>
                  <SelectContent>
                    <SelectItem value="">All Statuses</SelectItem>
                    {statuses.map(s => <SelectItem key={s} value={s}>{s.replace('_', ' ').split(' ').map(w => w.charAt(0).toUpperCase() + w.slice(1)).join(' ')}</SelectItem>)}
                  </SelectContent>
                </Select>
                <Select value={filters.type} onValueChange={value => setFilters({ ...filters, type: value })} className="w-36">
                  <SelectTrigger><SelectValue placeholder="Type" /></SelectTrigger>
                  <SelectContent>
                    <SelectItem value="">All Types</SelectItem>
                    {verificationTypes.map(t => <SelectItem key={t} value={t}>{t.charAt(0).toUpperCase() + t.slice(1)}</SelectItem>)}
                  </SelectContent>
                </Select>
                <Select value={filters.department} onValueChange={value => setFilters({ ...filters, department: value })} className="w-40">
                  <SelectTrigger><SelectValue placeholder="Department" /></SelectTrigger>
                  <SelectContent>
                    <SelectItem value="">All Departments</SelectItem>
                    <SelectItem value="Engineering">Engineering</SelectItem>
                    <SelectItem value="Sales & Marketing">Sales & Marketing</SelectItem>
                    <SelectItem value="Product & Design">Product & Design</SelectItem>
                    <SelectItem value="Operations & HR">Operations & HR</SelectItem>
                  </SelectContent>
                </Select>
                <Select value={filters.priority} onValueChange={value => setFilters({ ...filters, priority: value })} className="w-32">
                  <SelectTrigger><SelectValue placeholder="Priority" /></SelectTrigger>
                  <SelectContent>
                    <SelectItem value="">All</SelectItem>
                    {priorities.map(p => <SelectItem key={p} value={p}>{p.charAt(0).toUpperCase() + p.slice(1)}</SelectItem>)}
                  </SelectContent>
                </Select>
              </div>
            </CardHeader>
            <CardContent>
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead>
                    <tr className="border-b border-trustguard-border">
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Subject</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Type</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Department</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Priority</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Status</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Assigned To</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Deadline</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Progress</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-trustguard-border">
                    {filteredQueue.map(item => {
                      const completedChecklist = item.checklist.filter(c => c.completed).length
                      const totalChecklist = item.checklist.length
                      const progress = totalChecklist > 0 ? Math.round((completedChecklist / totalChecklist) * 100) : 0
                      const isOverdue = item.deadline && new Date(item.deadline) < new Date() && item.status !== 'approved' && item.status !== 'rejected'
                      return (
                        <tr key={item.id} className={cn('hover:bg-trustguard-bg/50', isOverdue && 'bg-trustguard-red/5')}>
                          <td className="p-3">
                            <div className="flex items-center gap-3">
                              <div className="w-10 h-10 rounded-xl bg-trustguard-teal/20 flex items-center justify-center">
                                {getTypeIcon(item.type)}
                              </div>
                              <div>
                                <p className="font-medium text-white">{item.subjectName}</p>
                                <p className="text-xs text-gray-400">{item.subjectType} • {item.type}</p>
                              </div>
                            </div>
                          </td>
                          <td className="p-3">
                            <Badge variant="outline" className="text-trustguard-purple border-trustguard-purple/30">
                              {item.type.charAt(0).toUpperCase() + item.type.slice(1)}
                            </Badge>
                          </td>
                          <td className="p-3 text-gray-300">{item.department}</td>
                          <td className="p-3">
                            <Badge variant="outline" className={cn(getPriorityColor(item.priority))}>
                              {item.priority.charAt(0).toUpperCase() + item.priority.slice(1)}
                            </Badge>
                          </td>
                          <td className="p-3">
                            <Badge variant="outline" className={cn(getStatusColor(item.status))}>
                              {item.status.replace('_', ' ').split(' ').map(w => w.charAt(0).toUpperCase() + w.slice(1)).join(' ')}
                            </Badge>
                          </td>
                          <td className="p-3">
                            {item.assignedVerifierName ? (
                              <div className="flex items-center gap-2">
                                <div className="w-6 h-6 rounded-full bg-trustguard-teal/20 flex items-center justify-center text-trustguard-teal text-xs font-medium">
                                  {item.assignedVerifierName.split(' ').map(n => n[0]).join('')}
                                </div>
                                <span className="text-sm text-gray-300">{item.assignedVerifierName}</span>
                              </div>
                            ) : (
                              <Button variant="ghost" size="sm" onClick={() => { setSelectedItem(item); setShowAssignModal(true); }} className="text-trustguard-teal">
                                <Plus className="h-3 w-3 mr-1" /> Assign
                              </Button>
                            )}
                          </td>
                          <td className="p-3">
                            {item.deadline ? (
                              <span className={cn('text-sm', isOverdue ? 'text-trustguard-red font-medium' : 'text-gray-300')}>
                                {format(new Date(item.deadline), 'MMM d, yyyy')}
                              </span>
                            ) : (
                              <span className="text-gray-400 text-sm">No deadline</span>
                            )}
                          </td>
                          <td className="p-3">
                            <div className="w-32 h-2 bg-trustguard-border rounded-full overflow-hidden">
                              <div className="h-full bg-trustguard-teal rounded-full transition-all" style={{ width: `${progress}%` }} />
                            </div>
                            <p className="text-xs text-gray-400 mt-1">{completedChecklist}/{totalChecklist} checks</p>
                          </td>
                          <td className="p-3">
                            <div className="flex items-center gap-1">
                              <Button variant="ghost" size="icon" onClick={() => { setSelectedItem(item); }} className="text-gray-400 hover:text-white" title="View Details">
                                <Eye className="h-4 w-4" />
                              </Button>
                              {item.status === 'pending' && !item.assignedVerifierId && (
                                <Button variant="ghost" size="icon" onClick={() => { setSelectedItem(item); setShowAssignModal(true); }} className="text-trustguard-teal hover:bg-trustguard-teal/10" title="Assign Verifier">
                                  <UserPlus className="h-4 w-4" />
                                </Button>
                              )}
                              {item.status === 'in_progress' && (
                                <Select value={item.status} onValueChange={value => handleStatusChange(item.id, value)} className="w-24">
                                  <SelectTrigger className="py-1 px-2 text-xs"><SelectValue /></SelectTrigger>
                                  <SelectContent>
                                    <SelectItem value="approved">Approve</SelectItem>
                                    <SelectItem value="rejected">Reject</SelectItem>
                                    <SelectItem value="flagged">Flag</SelectItem>
                                  </SelectContent>
                                </Select>
                              )}
                              {item.status === 'pending' && item.assignedVerifierId && (
                                <Select value={item.status} onValueChange={value => handleStatusChange(item.id, value)} className="w-24">
                                  <SelectTrigger className="py-1 px-2 text-xs"><SelectValue /></SelectTrigger>
                                  <SelectContent>
                                    <SelectItem value="in_progress">Start Review</SelectItem>
                                    <SelectItem value="approved">Approve</SelectItem>
                                    <SelectItem value="rejected">Reject</SelectItem>
                                  </SelectContent>
                                </Select>
                              )}
                            </div>
                          </td>
                        </tr>
                      )
                    })}
                  </tbody>
                </table              </div>
              {filteredQueue.length === 0 && (
                <div className="text-center py-12 text-gray-400">
                  <ClipboardList className="h-12 w-12 mx-auto mb-4 text-gray-600" />
                  <p>No verification items found</p>
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="stats" className="animate-fade-in">
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <Card>
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-trustguard-teal-light text-sm font-medium">Pending</p>
                    <p className="text-3xl font-bold text-white font-mono">{stats.totalPending}</p>
                  </div>
                  <div className="w-12 h-12 rounded-xl bg-trustguard-yellow/20 flex items-center justify-center">
                    <Clock className="h-6 w-6 text-trustguard-yellow" />
                  </div>
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-trustguard-teal-light text-sm font-medium">In Progress</p>
                    <p className="text-3xl font-bold text-white font-mono">{stats.totalInProgress}</p>
                  </div>
                  <div className="w-12 h-12 rounded-xl bg-trustguard-blue/20 flex items-center justify-center">
                    <ArrowRight className="h-6 w-6 text-trustguard-blue" />
                  </div>
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-trustguard-teal-light text-sm font-medium">Approved</p>
                    <p className="text-3xl font-bold text-white font-mono">{stats.totalApproved}</p>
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
                    <p className="text-trustguard-teal-light text-sm font-medium">Rejected</p>
                    <p className="text-3xl font-bold text-white font-mono">{stats.totalRejected}</p>
                  </div>
                  <div className="w-12 h-12 rounded-xl bg-trustguard-red/20 flex items-center justify-center">
                    <XCircle className="h-6 w-6 text-trustguard-red" />
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <Card>
              <CardHeader>
                <CardTitle>SLA Compliance</CardTitle>
                <CardDescription>Overall verification SLA compliance rate</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="flex items-center justify-between">
                  <div className="w-32 h-32 relative">
                    <svg className="w-32 h-32 transform -rotate-90">
                      <circle cx="64" cy="64" r="56" stroke="#1f2937" strokeWidth="8" fill="none" />
                      <circle
                        cx="64"
                        cy="64"
                        r="56"
                        stroke="#14b8a6"
                        strokeWidth="8"
                        fill="none"
                        strokeDasharray={352}
                        strokeDashoffset={352 * (1 - stats.slaCompliance / 100)}
                        strokeLinecap="round"
                        className="transition-all duration-1000"
                      />
                    </svg>
                    <div className="absolute inset-0 flex items-center justify-center">
                      <span className="text-4xl font-bold text-white">{stats.slaCompliance.toFixed(1)}%</span>
                    </div>
                  </div>
                  <div>
                    <p className="text-gray-300">Average Processing Time: {stats.avgProcessingTime} days</p>
                    <p className="text-gray-400 text-sm mt-1">Target: < 3 days</p>
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>By Type</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {Object.entries(stats.byType).map(([type, count]) => (
                    <div key={type} className="flex items-center justify-between p-3 bg-trustguard-bg border border-trustguard-border rounded-xl">
                      <div className="flex items-center gap-3">
                        <div className="w-8 h-8 rounded-lg bg-trustguard-teal/20 flex items-center justify-center">
                          {getTypeIcon(type)}
                        </div>
                        <span className="font-medium text-white capitalize">{type}</span>
                      </div>
                      <Badge variant="outline" className="text-trustguard-teal border-trustguard-teal/30">{count}</Badge>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <Card>
              <CardHeader>
                <CardTitle>By Department</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {Object.entries(stats.byDepartment).map(([dept, count]) => (
                    <div key={dept} className="flex items-center justify-between p-3 bg-trustguard-bg border border-trustguard-border rounded-xl">
                      <span className="font-medium text-white">{dept}</span>
                      <Badge variant="outline" className="text-trustguard-teal border-trustguard-teal/30">{count}</Badge>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Flagged Items</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {filteredQueue.filter(i => i.status === 'flagged').map(item => (
                    <div key={item.id} className="p-3 bg-trustguard-red/10 border border-trustguard-red/30 rounded-xl">
                      <div className="flex items-center justify-between">
                        <div className="flex items-center gap-3">
                          <AlertCircle className="h-5 w-5 text-trustguard-red" />
                          <div>
                            <p className="font-medium text-white">{item.subjectName}</p>
                            <p className="text-xs text-gray-400">{item.type} • {item.department}</p>
                          </div>
                        </div>
                        <Badge variant="outline" className="text-trustguard-red border-trustguard-red/30">FLAGGED</Badge>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </div>
        </TabsContent>

        <TabsContent value="workload" className="animate-fade-in">
          <Card>
            <CardHeader>
              <CardTitle>Verifier Workload</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead>
                    <tr className="border-b border-trustguard-border">
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Verifier</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Department</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Assigned</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Completed</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Completion Rate</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Avg Time (days)</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">SLA Breaches</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Status</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-trustguard-border">
                    {stats.verifierWorkload.map(verifier => {
                      const completionRate = verifier.assignedCount > 0 ? Math.round((verifier.completedCount / verifier.assignedCount) * 100) : 0
                      return (
                        <tr key={verifier.verifierId} className="hover:bg-trustguard-bg/50">
                          <td className="p-3">
                            <div className="flex items-center gap-3">
                              <div className="w-8 h-8 rounded-full bg-trustguard-teal/20 flex items-center justify-center text-trustguard-teal text-sm font-medium">
                                {verifier.verifierName.split(' ').map(n => n[0]).join('')}
                              </div>
                              <div>
                                <p className="font-medium text-white">{verifier.verifierName}</p>
                                <p className="text-xs text-gray-400">{verifier.verifierEmail}</p>
                              </div>
                            </div>
                          </td>
                          <td className="p-3 text-gray-300">{verifier.department}</td>
                          <td className="p-3 font-mono text-white">{verifier.assignedCount}</td>
                          <td className="p-3 font-mono text-trustguard-green">{verifier.completedCount}</td>
                          <td className="p-3">
                            <div className="w-24 h-2 bg-trustguard-border rounded-full overflow-hidden">
                              <div className="h-full bg-trustguard-teal rounded-full" style={{ width: `${completionRate}%` }} />
                            </div>
                            <p className="text-xs text-gray-400 mt-1">{completionRate}%</p>
                          </td>
                          <td className="p-3 font-mono text-white">{verifier.avgTimeToComplete.toFixed(1)}</td>
                          <td className="p-3">
                            <Badge variant={verifier.slaBreaches > 0 ? 'destructive' : 'default'}>
                              {verifier.slaBreaches}
                            </Badge>
                          </td>
                          <td className="p-3">
                            <Badge variant="outline" className={cn(
                              verifier.slaBreaches > 1 && 'text-trustguard-red border-trustguard-red/30',
                              verifier.slaBreaches === 1 && 'text-trustguard-yellow border-trustguard-yellow/30',
                              verifier.slaBreaches === 0 && 'text-trustguard-green border-trustguard-green/30'
                            )}>
                              {verifier.slaBreaches > 1 ? 'At Risk' : verifier.slaBreaches === 1 ? 'Warning' : 'Healthy'}
                            </Badge>
                          </td>
                        </tr>
                      )
                    })}
                  </tbody>
                </table>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="evidence" className="animate-fade-in">
          {selectedItem ? (
            <Card>
              <CardHeader className="flex flex-row sm:items-center sm:justify-between gap-4">
                <div>
                  <CardTitle>Evidence Review: {selectedItem.subjectName}</CardTitle>
                  <CardDescription>{selectedItem.type} verification • {selectedItem.department}</CardDescription>
                </div>
                <Button variant="ghost" size="icon" onClick={() => setSelectedItem(null)}>
                  <X className="h-5 w-5" />
                </Button>
              </CardHeader>
              <CardContent className="space-y-6">
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                  <div>
                    <h4 className="font-bold text-white mb-4">Evidence ({selectedItem.evidence.length})</h4>
                    <div className="space-y-3">
                      {selectedItem.evidence.map(evidence => (
                        <div key={evidence.id} className="p-4 bg-trustguard-bg border border-trustguard-border rounded-xl">
                          <div className="flex items-start justify-between">
                            <div className="flex items-center gap-3">
                              <div className="w-10 h-10 rounded-lg bg-trustguard-teal/20 flex items-center justify-center">
                                {evidence.type === 'document' && <FileText className="h-5 w-5 text-trustguard-teal" />}
                                {evidence.type === 'certificate' && <Award className="h-5 w-5 text-trustguard-teal" />}
                                {evidence.type === 'reference_letter' && <Mail className="h-5 w-5 text-trustguard-teal" />}
                                {evidence.type === 'test_result' && <ClipboardList className="h-5 w-5 text-trustguard-teal" />}
                                {evidence.type === 'screenshot' && <Eye className="h-5 w-5 text-trustguard-teal" />}
                                {evidence.type === 'link' && <ExternalLink className="h-5 w-5 text-trustguard-teal" />}
                              </div>
                              <div>
                                <p className="font-medium text-white">{evidence.name}</p>
                                <p className="text-xs text-gray-400">{evidence.description}</p>
                              </div>
                            </div>
                            <Badge variant={evidence.verified ? 'default' : 'outline'} className={cn(
                              evidence.verified && 'text-trustguard-green border-trustguard-green/30',
                              !evidence.verified && 'text-trustguard-yellow border-trustguard-yellow/30'
                            )}>
                              {evidence.verified ? 'Verified' : 'Pending'}
                            </Badge>
                          </div>
                          {evidence.verified && (
                            <p className="text-xs text-gray-400 mt-2">
                              Verified by {evidence.verifiedBy} on {evidence.verifiedAt ? format(new Date(evidence.verifiedAt), 'MMM d, yyyy') : 'N/A'}
                            </p>
                          )}
                          {!evidence.verified && (
                            <Button variant="outline" size="sm" className="mt-2" onClick={() => {}}>
                              <Eye className="h-3 w-3 mr-1" /> Review Evidence
                            </Button>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>

                  <div>
                    <h4 className="font-bold text-white mb-4">Checklist ({selectedItem.checklist.filter(c => c.completed).length}/{selectedItem.checklist.length})</h4>
                    <div className="space-y-3">
                      {selectedItem.checklist.map(check => (
                        <div key={check.id} className="p-4 bg-trustguard-bg border border-trustguard-border rounded-xl">
                          <div className="flex items-start justify-between">
                            <div className="flex items-center gap-3">
                              <input
                                type="checkbox"
                                checked={check.completed}
                                onChange={e => handleChecklistComplete(selectedItem!.id, check.id, e.target.checked)}
                                disabled={check.completed}
                                className="w-4 h-4 rounded border-trustguard-border bg-trustguard-surface text-trustguard-teal"
                              />
                              <div>
                                <p className={cn('font-medium', check.completed ? 'text-white line-through' : 'text-white')}>{check.name}</p>
                                <p className="text-xs text-gray-400">{check.description}</p>
                              </div>
                            </div>
                            {check.required && (
                              <Badge variant="outline" className="text-trustguard-red border-trustguard-red/30 text-xs">Required</Badge>
                            )}
                          </div>
                          {check.completed && (
                            <p className="text-xs text-gray-400 mt-2 ml-7">
                              Completed by {check.completedBy} on {check.completedAt ? format(new Date(check.completedAt), 'MMM d, yyyy') : 'N/A'}
                            </p>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                </div>

                <div className="flex items-center justify-end gap-3 pt-4 border-t border-trustguard-border">
                  {selectedItem.status === 'in_progress' && (
                    <>
                      <Button variant="outline" onClick={() => handleStatusChange(selectedItem.id, 'approved')}>
                        <CheckCircle className="h-4 w-4 mr-1" /> Approve
                      </Button>
                      <Button variant="outline" onClick={() => handleStatusChange(selectedItem.id, 'rejected')}>
                        <XCircle className="h-4 w-4 mr-1" /> Reject
                      </Button>
                      <Button variant="outline" onClick={() => handleStatusChange(selectedItem.id, 'flagged')}>
                        <AlertCircle className="h-4 w-4 mr-1" /> Flag
                      </Button>
                    </>
                  )}
                  {selectedItem.status === 'pending' && selectedItem.assignedVerifierId && (
                    <Button onClick={() => handleStatusChange(selectedItem.id, 'in_progress')}>
                      <Gavel className="h-4 w-4 mr-1" /> Start Review
                    </Button>
                  )}
                </div>
              </CardContent>
            </Card>
          ) : (
            <Card>
              <CardContent className="p-12 text-center">
                <Eye className="h-16 w-16 mx-auto mb-4 text-gray-600" />
                <h3 className="text-xl font-bold text-white mb-2">Select a verification item</h3>
                <p className="text-gray-400">Click on any item in the Queue tab to review evidence and checklist</p>
              </CardContent>
            </Card>
          )}
        </TabsContent>
      </Tabs>

      <Modal
        isOpen={showAssignModal}
        onClose={() => { setShowAssignModal(false); setSelectedItem(null); setAssignVerifierId(''); }}
        title="Assign Verifier"
        size="md"
        footer={
          <>
            <Button variant="ghost" onClick={() => { setShowAssignModal(false); setSelectedItem(null); setAssignVerifierId(''); }}>
              Cancel
            </Button>
            <Button onClick={handleAssign} loading={assigning}>
              Assign
            </Button>
          </>
        }
      >
        {selectedItem && (
          <div className="space-y-4">
            <p className="text-gray-300">Assign a verifier for <strong className="text-white">{selectedItem.subjectName}</strong> ({selectedItem.type})</p>
            <Select value={assignVerifierId} onValueChange={setAssignVerifierId}>
              <SelectTrigger><SelectValue placeholder="Select verifier" /></SelectTrigger>
              <SelectContent>
                {verifiers.map(v => (
                  <SelectItem key={v.id} value={v.id}>
                    {v.name} ({v.department})
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
        )}
      </Modal>
    </div>
  )
}

import { useState } from 'react'
import { CheckCircle, XCircle, AlertCircle, Gavel, ExternalLink } from 'lucide-react'