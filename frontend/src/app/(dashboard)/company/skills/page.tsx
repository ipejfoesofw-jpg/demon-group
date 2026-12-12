'use client'

import { useState, useMemo } from 'react'
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Badge } from '@/components/ui/Badge'
import { Input } from '@/components/ui/Input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/Select'
import { Tabs, TabsList, Tab, TabsContent } from '@/components/ui/Tabs'
import { Modal, ConfirmDialog } from '@/components/company/Modals'
import { useSkills, useSkillRegistry, useCreateSkill, useCreateSkillRegistryItem, useUpdateSkillRegistryItem, useApproveSkillRegistryItem, useRejectSkillRegistryItem, useInstallSkillRegistryItem } from '@/hooks/useCompany'
import { Skill, SkillRegistryItem } from '@/types'
import {
  Plus,
  Search,
  Filter,
  ChevronDown,
  ChevronUp,
  Download,
  Edit,
  Trash2,
  BookOpen,
  Award,
  Zap,
  Shield,
  CheckCircle,
  XCircle,
  Clock,
  ArrowRight,
  ArrowLeft,
  Brain,
  Code,
  Globe,
  Languages,
  GraduationCap,
  Star,
  ExternalLink,
} from 'lucide-react'
import { cn, formatCurrency } from '@/lib/utils'
import { format } from 'date-fns'

const mockSkills: Skill[] = [
  {
    id: '1',
    name: 'TypeScript',
    category: 'Programming Languages',
    subcategory: 'Web Development',
    description: 'Strongly typed JavaScript for scalable applications',
    type: 'technical',
    level: 'advanced',
    tags: ['frontend', 'backend', 'type-safety'],
    prerequisites: ['JavaScript'],
    relatedSkills: ['React', 'Node.js', 'Node.js'],
    demandLevel: 'critical',
    avgSalaryImpact: 15000,
    learningResources: [
      { id: 'r1', title: 'TypeScript Handbook', type: 'article', url: 'https://www.typescriptlang.org/docs/', provider: 'Microsoft', duration: 'Self-paced', difficulty: 'beginner', cost: 0, currency: 'USD', rating: 4.8, enrolled: 500000 },
      { id: 'r2', title: 'Advanced TypeScript', type: 'course', url: 'https://frontendmasters.com/courses/advanced-typescript/', provider: 'Frontend Masters', duration: '6 hours', difficulty: 'advanced', cost: 390, currency: 'USD', rating: 4.9, enrolled: 25000 },
    ],
    certificationAvailable: true,
    certificationProviders: ['Microsoft', 'Frontend Masters'],
    createdAt: '2023-01-15',
    updatedAt: '2024-01-10',
  },
  {
    id: '2',
    name: 'React',
    category: 'Frontend Frameworks',
    subcategory: 'Web Development',
    description: 'Component-based UI library for building user interfaces',
    type: 'technical',
    level: 'advanced',
    tags: ['frontend', 'components', 'hooks', 'jsx'],
    prerequisites: ['JavaScript', 'TypeScript'],
    relatedSkills: ['Next.js', 'Redux', 'React Native'],
    demandLevel: 'critical',
    avgSalaryImpact: 20000,
    learningResources: [
      { id: 'r3', title: 'React Official Tutorial', type: 'article', url: 'https://react.dev/learn', provider: 'Meta', duration: 'Self-paced', difficulty: 'beginner', cost: 0, currency: 'USD', rating: 4.7, enrolled: 1000000 },
      { id: 'r4', title: 'Complete React Developer', type: 'course', url: 'https://www.udemy.com/course/react-the-complete-guide-incl-redux/', provider: 'Udemy', duration: '48 hours', difficulty: 'intermediate', cost: 89, currency: 'USD', rating: 4.6, enrolled: 800000 },
    ],
    certificationAvailable: false,
    certificationProviders: [],
    createdAt: '2023-01-15',
    updatedAt: '2024-01-10',
  },
  {
    id: '3',
    name: 'AWS Cloud Architecture',
    category: 'Cloud Platforms',
    subcategory: 'Infrastructure',
    description: 'Designing scalable and resilient systems on Amazon Web Services',
    type: 'technical',
    level: 'expert',
    tags: ['cloud', 'infrastructure', 'devops', 'scalability'],
    prerequisites: ['Linux', 'Networking', 'Docker'],
    relatedSkills: ['Kubernetes', 'Terraform', 'CI/CD'],
    demandLevel: 'high',
    avgSalaryImpact: 30000,
    learningResources: [
      { id: 'r5', title: 'AWS Solutions Architect Associate', type: 'certification', url: 'https://aws.amazon.com/certification/certified-solutions-architect-associate/', provider: 'AWS', duration: '80 hours', difficulty: 'intermediate', cost: 150, currency: 'USD', rating: 4.8, enrolled: 200000 },
    ],
    certificationAvailable: true,
    certificationProviders: ['AWS'],
    createdAt: '2023-02-01',
    updatedAt: '2024-01-15',
  },
  {
    id: '4',
    name: 'Machine Learning',
    category: 'Data Science',
    subcategory: 'AI/ML',
    description: 'Building and deploying machine learning models',
    type: 'technical',
    level: 'expert',
    tags: ['python', 'tensorflow', 'pytorch', 'data-analysis'],
    prerequisites: ['Python', 'Statistics', 'Linear Algebra'],
    relatedSkills: ['Deep Learning', 'MLOps', 'Data Engineering'],
    demandLevel: 'critical',
    avgSalaryImpact: 40000,
    learningResources: [
      { id: 'r6', title: 'Machine Learning Specialization', type: 'course', url: 'https://www.coursera.org/specializations/machine-learning-introduction', provider: 'DeepLearning.AI', duration: '3 months', difficulty: 'intermediate', cost: 49, currency: 'USD', rating: 4.9, enrolled: 500000 },
    ],
    certificationAvailable: true,
    certificationProviders: ['DeepLearning.AI', 'Google', 'AWS'],
    createdAt: '2023-03-01',
    updatedAt: '2024-01-20',
  },
  {
    id: '5',
    name: 'Project Management',
    category: 'Soft Skills',
    subcategory: 'Leadership',
    description: 'Leading teams and delivering projects on time and budget',
    type: 'soft',
    level: 'advanced',
    tags: ['leadership', 'planning', 'agile', 'communication'],
    prerequisites: [],
    relatedSkills: ['Agile/Scrum', 'Product Management', 'Team Leadership'],
    demandLevel: 'high',
    avgSalaryImpact: 10000,
    learningResources: [
      { id: 'r7', title: 'PMP Certification Prep', type: 'course', url: 'https://www.pmi.org/certifications/project-management-pmp', provider: 'PMI', duration: '35 hours', difficulty: 'advanced', cost: 555, currency: 'USD', rating: 4.7, enrolled: 100000 },
    ],
    certificationAvailable: true,
    certificationProviders: ['PMI', 'Scrum.org', 'Scrum Alliance'],
    createdAt: '2023-01-20',
    updatedAt: '2024-01-05',
  },
  {
    id: '6',
    name: 'Spanish',
    category: 'Languages',
    subcategory: 'Communication',
    description: 'Professional fluency in Spanish for global business',
    type: 'language',
    level: 'intermediate',
    tags: ['communication', 'international', 'business'],
    prerequisites: [],
    relatedSkills: ['French', 'Portuguese', 'Cross-cultural Communication'],
    demandLevel: 'medium',
    avgSalaryImpact: 5000,
    learningResources: [
      { id: 'r8', title: 'Business Spanish Course', type: 'course', url: 'https://www.coursera.org/learn/spanish-business', provider: 'Universidad de Palermo', duration: '6 weeks', difficulty: 'intermediate', cost: 49, currency: 'USD', rating: 4.5, enrolled: 25000 },
    ],
    certificationAvailable: true,
    certificationProviders: ['DELE', 'SIELE'],
    createdAt: '2023-04-01',
    updatedAt: '2024-01-10',
  },
  {
    id: '7',
    name: 'Docker & Kubernetes',
    category: 'DevOps Tools',
    subcategory: 'Containerization',
    description: 'Container orchestration and deployment automation',
    type: 'tool',
    level: 'advanced',
    tags: ['devops', 'containers', 'orchestration', 'ci-cd'],
    prerequisites: ['Linux', 'Networking'],
    relatedSkills: ['AWS', 'Terraform', 'CI/CD'],
    demandLevel: 'high',
    avgSalaryImpact: 20000,
    learningResources: [
      { id: 'r9', title: 'Docker & Kubernetes: The Complete Guide', type: 'course', url: 'https://www.udemy.com/course/docker-and-kubernetes-the-complete-guide/', provider: 'Udemy', duration: '23 hours', difficulty: 'intermediate', cost: 89, currency: 'USD', rating: 4.7, enrolled: 300000 },
    ],
    certificationAvailable: true,
    certificationProviders: ['CNCF (CKA/CKAD)', 'Docker'],
    createdAt: '2023-02-15',
    updatedAt: '2024-01-12',
  },
  {
    id: '8',
    name: 'UI/UX Design',
    category: 'Design',
    subcategory: 'Product Design',
    description: 'Creating intuitive and beautiful user experiences',
    type: 'technical',
    level: 'advanced',
    tags: ['figma', 'prototyping', 'user-research', 'design-systems'],
    prerequisites: ['Design Principles'],
    relatedSkills: ['Design Systems', 'Accessibility', 'Frontend Development'],
    demandLevel: 'high',
    avgSalaryImpact: 15000,
    learningResources: [
      { id: 'r10', title: 'Google UX Design Certificate', type: 'certification', url: 'https://www.coursera.org/professional-certificates/google-ux-design', provider: 'Google', duration: '6 months', difficulty: 'beginner', cost: 39, currency: 'USD', rating: 4.8, enrolled: 500000 },
    ],
    certificationAvailable: true,
    certificationProviders: ['Google', 'NN/g', 'Interaction Design Foundation'],
    createdAt: '2023-03-15',
    updatedAt: '2024-01-08',
  },
]

const mockSkillRegistry: SkillRegistryItem[] = [
  {
    id: 'sr-1',
    skillId: '9',
    skill: {
      id: '9',
      name: 'GraphQL',
      category: 'API Technologies',
      description: 'Query language for APIs and runtime for fulfilling queries',
      type: 'technical',
      level: 'advanced',
      tags: ['api', 'query-language', 'frontend', 'backend'],
      prerequisites: ['REST APIs', 'JavaScript'],
      relatedSkills: ['Apollo', 'React Query', 'TypeScript'],
      demandLevel: 'high',
      avgSalaryImpact: 15000,
      learningResources: [],
      certificationAvailable: false,
      certificationProviders: [],
      createdAt: '2024-01-10',
      updatedAt: '2024-01-10',
    },
    requestedBy: 'emp-7',
    requesterName: 'Lisa Anderson',
    requesterDepartment: 'Product & Design',
    status: 'pending_approval',
    priority: 'high',
    businessJustification: 'Needed for new API layer in mobile app rewrite. Will reduce over-fetching and improve performance.',
    estimatedImpact: '30% reduction in API response size, improved developer experience',
    createdAt: '2024-01-15',
    updatedAt: '2024-01-15',
  },
  {
    id: 'sr-2',
    skillId: '10',
    skill: {
      id: '10',
      name: 'Rust',
      category: 'Programming Languages',
      description: 'Systems programming language focused on safety and performance',
      type: 'technical',
      level: 'expert',
      tags: ['systems', 'performance', 'memory-safety', 'webassembly'],
      prerequisites: ['C/C++', 'Systems Programming'],
      relatedSkills: ['WebAssembly', 'Go', 'C++'],
      demandLevel: 'medium',
      avgSalaryImpact: 25000,
      learningResources: [],
      certificationAvailable: false,
      certificationProviders: [],
      createdAt: '2024-01-12',
      updatedAt: '2024-01-12',
    },
    requestedBy: 'emp-2',
    requesterName: 'Michael Rodriguez',
    requesterDepartment: 'Engineering',
    status: 'approved',
    priority: 'medium',
    businessJustification: 'Exploring Rust for high-performance backend services. Potential for WebAssembly modules.',
    estimatedImpact: 'Performance improvements for compute-intensive tasks',
    approvedBy: 'emp-1',
    approvedAt: '2024-01-18',
    createdAt: '2024-01-16',
    updatedAt: '2024-01-18',
  },
  {
    id: 'sr-3',
    skillId: '11',
    skill: {
      id: '11',
      name: 'TensorFlow',
      category: 'ML Frameworks',
      description: 'Open-source machine learning framework by Google',
      type: 'technical',
      level: 'advanced',
      tags: ['ml', 'deep-learning', 'tensorflow', 'python'],
      prerequisites: ['Python', 'Machine Learning'],
      relatedSkills: ['PyTorch', 'Keras', 'MLOps'],
      demandLevel: 'high',
      avgSalaryImpact: 20000,
      learningResources: [],
      certificationAvailable: true,
      certificationProviders: ['Google', 'DeepLearning.AI'],
      createdAt: '2024-01-08',
      updatedAt: '2024-01-08',
    },
    requestedBy: 'emp-3',
    requesterName: 'Emily Watson',
    requesterDepartment: 'Engineering',
    status: 'installed',
    priority: 'high',
    businessJustification: 'Required for new ML model training pipeline. Team needs TensorFlow expertise.',
    estimatedImpact: 'Enable production ML model training and deployment',
    approvedBy: 'emp-1',
    approvedAt: '2024-01-10',
    installedAt: '2024-01-12',
    installedBy: 'emp-1',
    installationNotes: 'Installed via pip, configured GPU support, added to CI/CD pipeline',
    createdAt: '2024-01-09',
    updatedAt: '2024-01-12',
  },
  {
    id: 'sr-4',
    skillId: '12',
    skill: {
      id: '12',
      name: 'Figma Advanced Prototyping',
      category: 'Design Tools',
      description: 'Advanced prototyping and design system features in Figma',
      type: 'tool',
      level: 'advanced',
      tags: ['figma', 'prototyping', 'design-systems', 'collaboration'],
      prerequisites: ['Figma Basics', 'UI/UX Design'],
      relatedSkills: ['Design Systems', 'UI/UX Design', 'Frontend Development'],
      demandLevel: 'medium',
      avgSalaryImpact: 8000,
      learningResources: [],
      certificationAvailable: false,
      certificationProviders: [],
      createdAt: '2024-01-14',
      updatedAt: '2024-01-14',
    },
    requestedBy: 'emp-7',
    requesterName: 'Lisa Anderson',
    requesterDepartment: 'Product & Design',
    status: 'rejected',
    priority: 'low',
    businessJustification: 'Want to learn advanced Figma features for design system work.',
    estimatedImpact: 'Improved design handoff and collaboration',
    approvedBy: 'emp-4',
    approvedAt: '2024-01-16',
    createdAt: '2024-01-15',
    updatedAt: '2024-01-16',
  },
]

const categories = ['Programming Languages', 'Frontend Frameworks', 'Cloud Platforms', 'Data Science', 'DevOps Tools', 'Design', 'Soft Skills', 'Languages', 'API Technologies', 'ML Frameworks', 'Design Tools']
const skillTypes = ['technical', 'soft', 'domain', 'certification', 'language', 'tool']
const demandLevels = ['low', 'medium', 'high', 'critical']
const proficiencyLevels = ['beginner', 'intermediate', 'advanced', 'expert']
const registryStatuses = ['discovered', 'pending_approval', 'approved', 'rejected', 'installing', 'installed', 'failed']

export default function SkillRegistry() {
  const [activeTab, setActiveTab] = useState<'discover' | 'registry' | 'academy' | 'analytics'>('discover')
  const [searchQuery, setSearchQuery] = useState('')
  const [categoryFilter, setCategoryFilter] = useState('')
  const [typeFilter, setTypeFilter] = useState('')
  const [levelFilter, setLevelFilter] = useState('')
  const [demandFilter, setDemandFilter] = useState('')
  const [showSkillModal, setShowSkillModal] = useState(false)
  const [showRegistryModal, setShowRegistryModal] = useState(false)
  const [editingSkill, setEditingSkill] = useState<Skill | null>(null)
  const [selectedRegistryItem, setSelectedRegistryItem] = useState<SkillRegistryItem | null>(null)
  const [deleteConfirm, setDeleteConfirm] = useState<string | null>(null)

  const { mutate: createSkill, loading: creatingSkill } = useCreateSkill()
  const { mutate: createRegistryItem, loading: creatingRegistry } = useCreateSkillRegistryItem()
  const { mutate: updateRegistryItem, loading: updatingRegistry } = useUpdateSkillRegistryItem()
  const { mutate: approveRegistryItem, loading: approving } = useApproveSkillRegistryItem()
  const { mutate: rejectRegistryItem, loading: rejecting } = useRejectSkillRegistryItem()
  const { mutate: installRegistryItem, loading: installing } = useInstallSkillRegistryItem()

  const skills = mockSkills
  const registry = mockSkillRegistry

  const filteredSkills = useMemo(() => {
    let result = [...skills]
    if (searchQuery) {
      const q = searchQuery.toLowerCase()
      result = result.filter(s => s.name.toLowerCase().includes(q) || s.description.toLowerCase().includes(q) || s.category.toLowerCase().includes(q))
    }
    if (categoryFilter) result = result.filter(s => s.category === categoryFilter)
    if (typeFilter) result = result.filter(s => s.type === typeFilter)
    if (levelFilter) result = result.filter(s => s.level === levelFilter)
    if (demandFilter) result = result.filter(s => s.demandLevel === demandFilter)
    return result
  }, [skills, searchQuery, categoryFilter, typeFilter, levelFilter, demandFilter])

  const registryStats = {
    total: registry.length,
    pending: registry.filter(r => r.status === 'pending_approval').length,
    approved: registry.filter(r => r.status === 'approved').length,
    installed: registry.filter(r => r.status === 'installed').length,
    rejected: registry.filter(r => r.status === 'rejected').length,
  }

  const handleSkillSubmit = async (data: Partial<Skill>) => {
    try {
      await createSkill(data)
      setShowSkillModal(false)
      setEditingSkill(null)
    } catch (error) {
      console.error('Error saving skill:', error)
    }
  }

  const handleRegistrySubmit = async (data: Partial<SkillRegistryItem>) => {
    try {
      await createRegistryItem(data)
      setShowRegistryModal(false)
      setSelectedRegistryItem(null)
    } catch (error) {
      console.error('Error creating registry item:', error)
    }
  }

  const handleApprove = async (id: string) => {
    try {
      await approveRegistryItem(id, 'current-user')
      setSelectedRegistryItem(null)
    } catch (error) {
      console.error('Error approving:', error)
    }
  }

  const handleReject = async (id: string, reason: string) => {
    try {
      await rejectRegistryItem(id, reason)
      setSelectedRegistryItem(null)
    } catch (error) {
      console.error('Error rejecting:', error)
    }
  }

  const handleInstall = async (id: string) => {
    try {
      await installRegistryItem(id, 'current-user', 'Installed via skill registry')
      setSelectedRegistryItem(null)
    } catch (error) {
      console.error('Error installing:', error)
    }
  }

  const getDemandColor = (level: string) => {
    switch (level) {
      case 'critical': return 'text-trustguard-red border-trustguard-red/30'
      case 'high': return 'text-trustguard-orange border-trustguard-orange/30'
      case 'medium': return 'text-trustguard-yellow border-trustguard-yellow/30'
      case 'low': return 'text-gray-400 border-gray-600'
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'pending_approval': return 'text-trustguard-yellow border-trustguard-yellow/30'
      case 'approved': return 'text-trustguard-green border-trustguard-green/30'
      case 'installed': return 'text-trustguard-teal border-trustguard-teal/30'
      case 'rejected': return 'text-trustguard-red border-trustguard-red/30'
      case 'installing': return 'text-trustguard-blue border-trustguard-blue/30'
      case 'discovered': return 'text-gray-400 border-gray-600'
      case 'failed': return 'text-trustguard-red border-trustguard-red/30'
    }
  }

  const getTypeIcon = (type: string) => {
    switch (type) {
      case 'technical': return <Code className="h-3 w-3" />
      case 'soft': return <Brain className="h-3 w-3" />
      case 'domain': return <Shield className="h-3 w-3" />
      case 'certification': return <Award className="h-3 w-3" />
      case 'language': return <Languages className="h-3 w-3" />
      case 'tool': return <Zap className="h-3 w-3" />
      default: return <BookOpen className="h-3 w-3" />
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-white">Skill Registry</h1>
          <p className="text-trustguard-teal-light mt-1">HR Skill Academy with skill discovery, approval, installation workflow</p>
        </div>
        <div className="flex items-center gap-2">
          <Button variant="outline" onClick={() => { setEditingSkill(null); setShowSkillModal(true); }} className="gap-2">
            <Plus className="h-4 w-4" />
            <span className="hidden sm:inline">Add Skill</span>
          </Button>
          <Button onClick={() => { setSelectedRegistryItem(null); setShowRegistryModal(true); }} className="gap-2">
            <Plus className="h-4 w-4" />
            <span className="hidden sm:inline">Request Skill</span>
          </Button>
        </div>
      </div>

      <Tabs value={activeTab} onValueChange={setActiveTab} className="space-y-6">
        <TabsList className="grid w-full grid-cols-4 bg-trustguard-surface border border-trustguard-border rounded-xl p-1">
          <Tab value="discover" className="text-sm flex items-center gap-2">
            <BookOpen className="h-4 w-4" /> Discover
          </Tab>
          <Tab value="registry" className="text-sm flex items-center gap-2">
            <ClipboardList className="h-4 w-4" /> Registry
          </Tab>
          <Tab value="academy" className="text-sm flex items-center gap-2">
            <GraduationCap className="h-4 w-4" /> Academy
          </Tab>
          <Tab value="analytics" className="text-sm flex items-center gap-2">
            <BarChart3 className="h-4 w-4" /> Analytics
          </Tab>
        </TabsList>

        <TabsContent value="discover" className="animate-fade-in">
          <Card>
            <CardHeader className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
              <CardTitle>Skill Library ({filteredSkills.length} skills)</CardTitle>
              <div className="flex items-center gap-2 flex-wrap">
                <Input
                  placeholder="Search skills..."
                  value={searchQuery}
                  onChange={e => setSearchQuery(e.target.value)}
                  leftIcon={<Search className="h-4 w-4" />}
                  className="w-64"
                />
                <Select value={categoryFilter} onValueChange={setCategoryFilter} className="w-40">
                  <SelectTrigger><SelectValue placeholder="Category" /></SelectTrigger>
                  <SelectContent>
                    <SelectItem value="">All Categories</SelectItem>
                    {categories.map(c => <SelectItem key={c} value={c}>{c}</SelectItem>)}
                  </SelectContent>
                </Select>
                <Select value={typeFilter} onValueChange={setTypeFilter} className="w-36">
                  <SelectTrigger><SelectValue placeholder="Type" /></SelectTrigger>
                  <SelectContent>
                    <SelectItem value="">All Types</SelectItem>
                    {skillTypes.map(t => <SelectItem key={t} value={t}>{t.charAt(0).toUpperCase() + t.slice(1)}</SelectItem>)}
                  </SelectContent>
                </Select>
                <Select value={levelFilter} onValueChange={setLevelFilter} className="w-36">
                  <SelectTrigger><SelectValue placeholder="Level" /></SelectTrigger>
                  <SelectContent>
                    <SelectItem value="">All Levels</SelectItem>
                    {proficiencyLevels.map(l => <SelectItem key={l} value={l}>{l.charAt(0).toUpperCase() + l.slice(1)}</SelectItem>)}
                  </SelectContent>
                </Select>
                <Select value={demandFilter} onValueChange={setDemandFilter} className="w-36">
                  <SelectTrigger><SelectValue placeholder="Demand" /></SelectTrigger>
                  <SelectContent>
                    <SelectItem value="">All Demand</SelectItem>
                    {demandLevels.map(d => <SelectItem key={d} value={d}>{d.charAt(0).toUpperCase() + d.slice(1)}</SelectItem>)}
                  </SelectContent>
                </Select>
              </div>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {filteredSkills.map(skill => (
                  <Card key={skill.id} variant="outlined" className="h-full hover:border-trustguard-teal/50 transition-colors">
                    <CardContent className="p-6">
                      <div className="flex items-start justify-between mb-4">
                        <div className="flex items-center gap-3">
                          <div className="w-12 h-12 rounded-xl bg-trustguard-teal/20 flex items-center justify-center">
                            {getTypeIcon(skill.type)}
                          </div>
                          <div>
                            <h4 className="font-bold text-white">{skill.name}</h4>
                            <p className="text-xs text-gray-400">{skill.category}</p>
                          </div>
                        </div>
                        <Badge variant="outline" className={cn(getDemandColor(skill.demandLevel))}>
                          {skill.demandLevel.charAt(0).toUpperCase() + skill.demandLevel.slice(1)} Demand
                        </Badge>
                      </div>
                      <p className="text-gray-300 text-sm mb-4 line-clamp-2">{skill.description}</p>
                      <div className="flex flex-wrap gap-2 mb-4">
                        {skill.tags.slice(0, 4).map(tag => (
                          <Badge key={tag} variant="outline" className="text-xs text-gray-400 border-gray-600">{tag}</Badge>
                        ))}
                        {skill.tags.length > 4 && <Badge variant="outline" className="text-xs text-gray-400 border-gray-600">+{skill.tags.length - 4}</Badge>}
                      </div>
                      <div className="flex items-center justify-between text-xs text-gray-400 border-t border-trustguard-border pt-3">
                        <span className="flex items-center gap-1">
                          <Star className="h-3 w-3 text-trustguard-yellow" />
                          {formatCurrency(skill.avgSalaryImpact)} salary impact
                        </span>
                        <span className="flex items-center gap-1">
                          <Award className="h-3 w-3" />
                          {skill.certificationAvailable ? 'Certifiable' : 'No cert'}
                        </span>
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
              {filteredSkills.length === 0 && (
                <div className="text-center py-12 text-gray-400">
                  <BookOpen className="h-12 w-12 mx-auto mb-4 text-gray-600" />
                  <p>No skills found matching your criteria</p>
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="registry" className="animate-fade-in">
          <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
            <Card>
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-trustguard-teal-light text-sm font-medium">Total Requests</p>
                    <p className="text-3xl font-bold text-white font-mono">{registryStats.total}</p>
                  </div>
                  <div className="w-12 h-12 rounded-xl bg-trustguard-teal/20 flex items-center justify-center">
                    <ClipboardList className="h-6 w-6 text-trustguard-teal" />
                  </div>
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-trustguard-teal-light text-sm font-medium">Pending Approval</p>
                    <p className="text-3xl font-bold text-white font-mono">{registryStats.pending}</p>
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
                    <p className="text-trustguard-teal-light text-sm font-medium">Approved</p>
                    <p className="text-3xl font-bold text-white font-mono">{registryStats.approved}</p>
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
                    <p className="text-trustguard-teal-light text-sm font-medium">Installed</p>
                    <p className="text-3xl font-bold text-white font-mono">{registryStats.installed}</p>
                  </div>
                  <div className="w-12 h-12 rounded-xl bg-trustguard-purple/20 flex items-center justify-center">
                    <Shield className="h-6 w-6 text-trustguard-purple" />
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>

          <Card>
            <CardHeader>
              <CardTitle>Skill Requests ({registry.length})</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead>
                    <tr className="border-b border-trustguard-border">
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Skill</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Requested By</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Department</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Priority</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Status</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Justification</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-trustguard-border">
                    {registry.map(item => (
                      <tr key={item.id} className="hover:bg-trustguard-bg/50">
                        <td className="p-3">
                          <div className="flex items-center gap-3">
                            <div className="w-10 h-10 rounded-xl bg-trustguard-teal/20 flex items-center justify-center">
                              {getTypeIcon(item.skill.type)}
                            </div>
                            <div>
                              <p className="font-medium text-white">{item.skill.name}</p>
                              <p className="text-xs text-gray-400">{item.skill.category}</p>
                            </div>
                          </div>
                        </td>
                        <td className="p-3 text-gray-300">{item.requesterName}</td>
                        <td className="p-3">
                          <Badge variant="outline" className="text-trustguard-teal border-trustguard-teal/30">
                            {item.requesterDepartment}
                          </Badge>
                        </td>
                        <td className="p-3">
                          <Badge variant="outline" className={cn(
                            item.priority === 'critical' && 'text-trustguard-red border-trustguard-red/30',
                            item.priority === 'high' && 'text-trustguard-orange border-trustguard-orange/30',
                            item.priority === 'medium' && 'text-trustguard-yellow border-trustguard-yellow/30',
                            item.priority === 'low' && 'text-gray-400 border-gray-600'
                          )}>
                            {item.priority.charAt(0).toUpperCase() + item.priority.slice(1)}
                          </Badge>
                        </td>
                        <td className="p-3">
                          <Badge variant="outline" className={cn(getStatusColor(item.status))}>
                            {item.status.replace('_', ' ').split(' ').map(w => w.charAt(0).toUpperCase() + w.slice(1)).join(' ')}
                          </Badge>
                        </td>
                        <td className="p-3 text-gray-300 max-w-xs truncate">{item.businessJustification}</td>
                        <td className="p-3">
                          <div className="flex items-center gap-1">
                            {item.status === 'pending_approval' && (
                              <>
                                <Button variant="ghost" size="icon" onClick={() => handleApprove(item.id)} className="text-trustguard-green hover:bg-trustguard-green/10" title="Approve">
                                  <CheckCircle className="h-4 w-4" />
                                </Button>
                                <Button variant="ghost" size="icon" onClick={() => { setSelectedRegistryItem(item); }} className="text-trustguard-red hover:bg-trustguard-red/10" title="Reject">
                                  <XCircle className="h-4 w-4" />
                                </Button>
                              </>
                            )}
                            {item.status === 'approved' && (
                              <Button variant="ghost" size="icon" onClick={() => handleInstall(item.id)} className="text-trustguard-teal hover:bg-trustguard-teal/10" title="Install">
                                <ArrowRight className="h-4 w-4" />
                              </Button>
                            )}
                            {item.status === 'installed' && (
                              <Badge variant="outline" className="text-trustguard-teal border-trustguard-teal/30 text-xs">
                                Installed
                              </Badge>
                            )}
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="academy" className="animate-fade-in">
          <Card>
            <CardHeader>
              <CardTitle>Learning Resources</CardTitle>
              <CardDescription>Curated courses, certifications, and learning paths</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {skills.flatMap(s => s.learningResources).slice(0, 9).map((resource, i) => (
                  <Card key={i} variant="outlined" className="h-full hover:border-trustguard-teal/50 transition-colors">
                    <CardContent className="p-6">
                      <div className="flex items-start justify-between mb-3">
                        <Badge variant="outline" className="text-trustguard-purple border-trustguard-purple/30">
                          {resource.type.charAt(0).toUpperCase() + resource.type.slice(1)}
                        </Badge>
                        <Badge variant="outline" className={cn(
                          resource.difficulty === 'beginner' && 'text-trustguard-green border-trustguard-green/30',
                          resource.difficulty === 'intermediate' && 'text-trustguard-yellow border-trustguard-yellow/30',
                          resource.difficulty === 'advanced' && 'text-trustguard-red border-trustguard-red/30'
                        )}>
                          {resource.difficulty}
                        </Badge>
                      </div>
                      <h4 className="font-bold text-white mb-2">{resource.title}</h4>
                      <p className="text-gray-400 text-sm mb-3">{resource.provider}</p>
                      <div className="flex flex-wrap gap-2 text-xs text-gray-400 mb-3">
                        <span className="flex items-center gap-1"><Clock className="h-3 w-3" /> {resource.duration}</span>
                        <span className="flex items-center gap-1"><Star className="h-3 w-3 text-trustguard-yellow" /> {resource.rating}</span>
                        <span className="flex items-center gap-1"><Users className="h-3 w-3" /> {resource.enrolled.toLocaleString()}</span>
                      </div>
                      <div className="flex items-center justify-between">
                        <span className="font-mono text-trustguard-yellow">{resource.cost === 0 ? 'Free' : formatCurrency(resource.cost)}</span>
                        <Button variant="outline" size="sm" asChild>
                          <a href={resource.url} target="_blank" rel="noopener noreferrer" className="flex items-center gap-1">
                            <ExternalLink className="h-3 w-3" />
                            View
                          </a>
                        </Button>
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="analytics" className="animate-fade-in">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <Card>
              <CardHeader>
                <CardTitle>Skills by Category</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {categories.map(cat => {
                    const count = skills.filter(s => s.category === cat).length
                    return (
                      <div key={cat} className="p-3 bg-trustguard-bg border border-trustguard-border rounded-xl">
                        <div className="flex items-center justify-between mb-2">
                          <span className="font-medium text-white">{cat}</span>
                          <span className="font-mono text-trustguard-teal">{count} skills</span>
                        </div>
                        <div className="w-full h-2 bg-trustguard-border rounded-full overflow-hidden">
                          <div className="h-full bg-trustguard-teal rounded-full" style={{ width: `${Math.min(100, count / skills.length * 100 * 3)}%` }} />
                        </div>
                      </div>
                    )
                  })}
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Demand Distribution</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {demandLevels.map(level => {
                    const count = skills.filter(s => s.demandLevel === level).length
                    return (
                      <div key={level} className="p-3 bg-trustguard-bg border border-trustguard-border rounded-xl">
                        <div className="flex items-center justify-between mb-2">
                          <Badge variant="outline" className={cn(getDemandColor(level))}>
                            {level.charAt(0).toUpperCase() + level.slice(1)}
                          </Badge>
                          <span className="font-mono text-trustguard-teal">{count} skills</span>
                        </div>
                        <div className="w-full h-2 bg-trustguard-border rounded-full overflow-hidden">
                          <div className="h-full rounded-full" style={{
                            width: `${Math.min(100, count / skills.length * 100 * 4)}%`,
                            backgroundColor: level === 'critical' ? '#ef4444' : level === 'high' ? '#f97316' : level === 'medium' ? '#fae67a' : '#64748b'
                          }} />
                        </div>
                      </div>
                    )
                  })}
                </div>
              </CardContent>
            </Card>
          </div>
        </TabsContent>
      </Tabs>

      <Modal
        isOpen={showSkillModal}
        onClose={() => { setShowSkillModal(false); setEditingSkill(null); }}
        title={editingSkill ? 'Edit Skill' : 'Add New Skill'}
        size="lg"
        footer={
          <>
            <Button variant="ghost" onClick={() => { setShowSkillModal(false); setEditingSkill(null); }}>
              Cancel
            </Button>
            <Button onClick={() => {}} loading={creatingSkill}>
              {editingSkill ? 'Save Changes' : 'Create Skill'}
            </Button>
          </>
        }
      >
        <SkillForm skill={editingSkill} onSubmit={handleSkillSubmit} />
      </Modal>

      <Modal
        isOpen={showRegistryModal}
        onClose={() => { setShowRegistryModal(false); setSelectedRegistryItem(null); }}
        title="Request New Skill"
        size="lg"
        footer={
          <>
            <Button variant="ghost" onClick={() => { setShowRegistryModal(false); setSelectedRegistryItem(null); }}>
              Cancel
            </Button>
            <Button onClick={() => {}} loading={creatingRegistry}>
              Submit Request
            </Button>
          </>
        }
      >
        <RegistryItemForm onSubmit={handleRegistrySubmit} skills={skills} />
      </Modal>

      {selectedRegistryItem && selectedRegistryItem.status === 'pending_approval' && (
        <ConfirmDialog
          isOpen={!!selectedRegistryItem}
          onClose={() => setSelectedRegistryItem(null)}
          onConfirm={() => handleReject(selectedRegistryItem!.id, 'Not aligned with current roadmap')}
          title="Reject Skill Request"
          message={`Are you sure you want to reject "${selectedRegistryItem.skill.name}"? This will notify the requester.`}
          confirmText="Reject"
          variant="danger"
          loading={rejecting}
        />
      )}
    </div>
  )
}

function SkillForm({ skill, onSubmit }: { skill: Skill | null; onSubmit: (data: Partial<Skill>) => void }) {
  const [formData, setFormData] = useState<Partial<Skill>>({
    name: '',
    category: '',
    subcategory: '',
    description: '',
    type: 'technical',
    level: 'intermediate',
    tags: '',
    prerequisites: '',
    relatedSkills: '',
    demandLevel: 'medium',
    avgSalaryImpact: 0,
    certificationAvailable: false,
    certificationProviders: '',
  })

  if (skill) {
    setFormData({
      name: skill.name,
      category: skill.category,
      subcategory: skill.subcategory || '',
      description: skill.description,
      type: skill.type,
      level: skill.level,
      tags: skill.tags.join(', '),
      prerequisites: skill.prerequisites.join(', '),
      relatedSkills: skill.relatedSkills.join(', '),
      demandLevel: skill.demandLevel,
      avgSalaryImpact: skill.avgSalaryImpact,
      certificationAvailable: skill.certificationAvailable,
      certificationProviders: skill.certificationProviders.join(', '),
    })
  }

  return (
    <form onSubmit={e => { e.preventDefault(); onSubmit(formData); }} className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-white mb-1">Skill Name *</label>
          <Input
            value={formData.name || ''}
            onChange={e => setFormData({ ...formData, name: e.target.value })}
            placeholder="TypeScript"
            required
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">Category *</label>
          <Select value={formData.category || ''} onValueChange={value => setFormData({ ...formData, category: value })}>
            <SelectTrigger><SelectValue placeholder="Select category" /></SelectTrigger>
            <SelectContent>
              {categories.map(c => <SelectItem key={c} value={c}>{c}</SelectItem>)}
            </SelectContent>
          </Select>
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">Subcategory</label>
          <Input
            value={formData.subcategory || ''}
            onChange={e => setFormData({ ...formData, subcategory: e.target.value })}
            placeholder="Web Development"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">Type *</label>
          <Select value={formData.type || 'technical'} onValueChange={value => setFormData({ ...formData, type: value })}>
            <SelectTrigger><SelectValue /></SelectTrigger>
            <SelectContent>
              {skillTypes.map(t => <SelectItem key={t} value={t}>{t.charAt(0).toUpperCase() + t.slice(1)}</SelectItem>)}
            </SelectContent>
          </Select>
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">Level *</label>
          <Select value={formData.level || 'intermediate'} onValueChange={value => setFormData({ ...formData, level: value })}>
            <SelectTrigger><SelectValue /></SelectTrigger>
            <SelectContent>
              {proficiencyLevels.map(l => <SelectItem key={l} value={l}>{l.charAt(0).toUpperCase() + l.slice(1)}</SelectItem>)}
            </SelectContent>
          </Select>
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">Demand Level *</label>
          <Select value={formData.demandLevel || 'medium'} onValueChange={value => setFormData({ ...formData, demandLevel: value })}>
            <SelectTrigger><SelectValue /></SelectTrigger>
            <SelectContent>
              {demandLevels.map(d => <SelectItem key={d} value={d}>{d.charAt(0).toUpperCase() + d.slice(1)}</SelectItem>)}
            </SelectContent>
          </Select>
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">Avg Salary Impact</label>
          <Input
            type="number"
            value={formData.avgSalaryImpact || 0}
            onChange={e => setFormData({ ...formData, avgSalaryImpact: parseInt(e.target.value) || 0 })}
            placeholder="15000"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">Certification Available</label>
          <Select value={String(formData.certificationAvailable || false)} onValueChange={value => setFormData({ ...formData, certificationAvailable: value === 'true' })}>
            <SelectTrigger><SelectValue /></SelectTrigger>
            <SelectContent>
              <SelectItem value="true">Yes</SelectItem>
              <SelectItem value="false">No</SelectItem>
            </SelectContent>
          </Select>
        </div>
        <div className="md:col-span-2">
          <label className="block text-sm font-medium text-white mb-1">Description *</label>
          <textarea
            value={formData.description || ''}
            onChange={e => setFormData({ ...formData, description: e.target.value })}
            placeholder="Description of the skill..."
            className="w-full bg-trustguard-bg border border-trustguard-border rounded-xl px-4 py-3 text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-trustguard-teal focus:border-transparent h-24 resize-none"
            required
          />
        </div>
        <div className="md:col-span-2">
          <label className="block text-sm font-medium text-white mb-1">Tags (comma separated)</label>
          <Input
            value={formData.tags || ''}
            onChange={e => setFormData({ ...formData, tags: e.target.value })}
            placeholder="frontend, backend, type-safety"
          />
        </div>
        <div className="md:col-span-2">
          <label className="block text-sm font-medium text-white mb-1">Prerequisites (comma separated)</label>
          <Input
            value={formData.prerequisites || ''}
            onChange={e => setFormData({ ...formData, prerequisites: e.target.value })}
            placeholder="JavaScript, React"
          />
        </div>
        <div className="md:col-span-2">
          <label className="block text-sm font-medium text-white mb-1">Related Skills (comma separated)</label>
          <Input
            value={formData.relatedSkills || ''}
            onChange={e => setFormData({ ...formData, relatedSkills: e.target.value })}
            placeholder="Next.js, Node.js, React Native"
          />
        </div>
        <div className="md:col-span-2">
          <label className="block text-sm font-medium text-white mb-1">Certification Providers (comma separated)</label>
          <Input
            value={formData.certificationProviders || ''}
            onChange={e => setFormData({ ...formData, certificationProviders: e.target.value })}
            placeholder="Microsoft, Frontend Masters"
          />
        </div>
      </div>
    </form>
  )
}

function RegistryItemForm({ onSubmit, skills }: { onSubmit: (data: Partial<SkillRegistryItem>) => void; skills: Skill[] }) {
  const [formData, setFormData] = useState<Partial<SkillRegistryItem>>({
    skillId: '',
    priority: 'medium',
    businessJustification: '',
    estimatedImpact: '',
  })

  return (
    <form onSubmit={e => { e.preventDefault(); onSubmit(formData); }} className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-white mb-1">Skill *</label>
          <Select value={formData.skillId || ''} onValueChange={value => setFormData({ ...formData, skillId: value })}>
            <SelectTrigger><SelectValue placeholder="Select or search skill" /></SelectTrigger>
            <SelectContent>
              {skills.map(s => <SelectItem key={s.id} value={s.id}>{s.name} ({s.category})</SelectItem>)}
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
              <SelectItem value="critical">Critical</SelectItem>
            </SelectContent>
          </Select>
        </div>
        <div className="md:col-span-2">
          <label className="block text-sm font-medium text-white mb-1">Business Justification *</label>
          <textarea
            value={formData.businessJustification || ''}
            onChange={e => setFormData({ ...formData, businessJustification: e.target.value })}
            placeholder="Why is this skill needed? What business problem does it solve?"
            className="w-full bg-trustguard-bg border border-trustguard-border rounded-xl px-4 py-3 text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-trustguard-teal focus:border-transparent h-24 resize-none"
            required
          />
        </div>
        <div className="md:col-span-2">
          <label className="block text-sm font-medium text-white mb-1">Estimated Impact *</label>
          <textarea
            value={formData.estimatedImpact || ''}
            onChange={e => setFormData({ ...formData, estimatedImpact: e.target.value })}
            placeholder="What impact will this skill have? (e.g., performance improvement, cost reduction, new capabilities)"
            className="w-full bg-trustguard-bg border border-trustguard-border rounded-xl px-4 py-3 text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-trustguard-teal focus:border-transparent h-24 resize-none"
            required
          />
        </div>
      </div>
    </form>
  )
}

import { useState } from 'react'
import { ClipboardList, BarChart3, Users } from 'lucide-react'