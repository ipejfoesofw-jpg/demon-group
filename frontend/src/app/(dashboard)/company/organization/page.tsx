'use client'

import { useState, useCallback } from 'react'
import ReactFlow, {
  Node,
  Edge,
  NodeTypes,
  EdgeTypes,
  Background,
  Controls,
  MiniMap,
  useNodesState,
  useEdgesState,
  addEdge,
  Connection,
  Handle,
  Position,
  NodeProps,
} from 'reactflow'
import 'reactflow/dist/style.css'
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Badge } from '@/components/ui/Badge'
import { Input } from '@/components/ui/Input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/Select'
import { Avatar, AvatarImage, AvatarFallback } from '@/components/ui/Avatar'
import { useDepartments } from '@/hooks/useCompany'
import { useEmployees } from '@/hooks/useCompany'
import {
  Plus,
  Minus,
  Search,
  Users,
  ChevronDown,
  ChevronUp,
  Download,
  Upload,
  RefreshCw,
  Settings,
  Eye,
  EyeOff,
  Expand,
  ZoomIn,
  ZoomOut,
  Layout,
  UserPlus,
  Building2,
} from 'lucide-react'
import { cn } from '@/lib/utils'
import { Department, Employee } from '@/types'

interface OrgNodeData {
  department?: Department
  employee?: Employee
  isDepartment: boolean
  childrenCount: number
  expanded: boolean
}

interface CustomNodeProps extends NodeProps<OrgNodeData> {}

function DepartmentNode({ data, ...props }: CustomNodeProps) {
  const { department, childrenCount, expanded, isDepartment } = data

  return (
    <div className="bg-trustguard-surface border border-trustguard-border rounded-xl p-3 min-w-[200px] max-w-[280px] shadow-lg">
      <Handle type="target" position={Position.Top} className="w-8 h-2 bg-trustguard-teal rounded-full mx-auto" />
      <div className="flex items-start gap-3">
        <div className={cn(
          'w-10 h-10 rounded-xl flex items-center justify-center flex-shrink-0',
          'bg-gradient-to-br from-trustguard-teal to-trustguard-yellow'
        )}>
          <Building2 className="w-5 h-5 text-trustguard-bg" />
        </div>
        <div className="flex-1 min-w-0">
          <div className="flex items-center justify-between">
            <h4 className="font-bold text-white truncate">{department?.name}</h4>
            <button className="p-1 text-gray-400 hover:text-white transition-colors">
              {expanded ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
            </button>
          </div>
          <p className="text-trustguard-teal-light text-sm mt-0.5 truncate">{department?.code}</p>
          <p className="text-gray-400 text-xs mt-1 truncate">{department?.description}</p>
          <div className="flex items-center gap-4 mt-2 text-xs text-gray-400">
            <span className="flex items-center gap-1">
              <Users className="h-3 w-3" />
              {childrenCount} members
            </span>
            {department?.budget && (
              <span className="flex items-center gap-1 font-mono text-trustguard-yellow">
                ${(department.budget / 1000).toFixed(0)}K budget
              </span>
            )}
          </div>
        </div>
      </div>
      <Handle type="source" position={Position.Bottom} className="w-8 h-2 bg-trustguard-teal rounded-full mx-auto" />
    </div>
  )
}

function EmployeeNode({ data, ...props }: CustomNodeProps) {
  const { employee, isDepartment } = data

  return (
    <div className="bg-trustguard-surface border border-trustguard-border rounded-xl p-3 min-w-[180px] max-w-[240px] shadow-md">
      <Handle type="target" position={Position.Top} className="w-6 h-1.5 bg-trustguard-purple rounded-full mx-auto" />
      <div className="flex items-center gap-3">
        <Avatar className="w-10 h-10">
          <AvatarImage src={employee?.avatar || ''} alt={employee?.firstName + ' ' + employee?.lastName} />
          <AvatarFallback>
            {(employee?.firstName?.[0] || '') + (employee?.lastName?.[0] || '')}
          </AvatarFallback>
        </Avatar>
        <div className="flex-1 min-w-0">
          <div className="flex items-center justify-between">
            <h4 className="font-medium text-white truncate">
              {employee?.firstName} {employee?.lastName}
            </h4>
            <Badge variant="outline" className="text-xs">
              {employee?.level}
            </Badge>
          </div>
          <p className="text-trustguard-teal-light text-xs truncate">{employee?.position}</p>
          <p className="text-gray-400 text-xs truncate">{employee?.email}</p>
        </div>
      </div>
      <Handle type="source" position={Position.Bottom} className="w-6 h-1.5 bg-trustguard-purple rounded-full mx-auto" />
    </div>
  )
}

const nodeTypes: NodeTypes = {
  department: DepartmentNode,
  employee: EmployeeNode,
}

const edgeTypes: EdgeTypes = {
  default: ({ id, source, target, sourceHandle, targetHandle, data, ...rest }) => (
    <connection
      id={id}
      source={source}
      target={target}
      sourceHandle={sourceHandle}
      targetHandle={targetHandle}
      type="smoothstep"
      style={{ stroke: '#1f2937', strokeWidth: 1.5 }}
      animated={false}
      {...rest}
    />
  ),
}

const initialNodes: Node<OrgNodeData>[] = [
  {
    id: '1',
    type: 'department',
    position: { x: 400, y: 50 },
    data: {
      department: {
        id: '1',
        name: 'Executive Leadership',
        code: 'EXEC',
        description: 'C-suite and executive management',
        directorId: 'emp-1',
        parentId: null,
        level: 0,
        employeeCount: 5,
        budget: 2500000,
        color: '#14b8a6',
        createdAt: '2024-01-01',
        updatedAt: '2024-01-01',
      },
      isDepartment: true,
      childrenCount: 5,
      expanded: true,
    },
  },
  {
    id: '2',
    type: 'department',
    position: { x: 100, y: 250 },
    data: {
      department: {
        id: '2',
        name: 'Engineering',
        code: 'ENG',
        description: 'Software development and architecture',
        directorId: 'emp-2',
        parentId: '1',
        level: 1,
        employeeCount: 45,
        budget: 1800000,
        color: '#8b5cf6',
        createdAt: '2024-01-01',
        updatedAt: '2024-01-01',
      },
      isDepartment: true,
      childrenCount: 45,
      expanded: true,
    },
  },
  {
    id: '3',
    type: 'department',
    position: { x: 400, y: 250 },
    data: {
      department: {
        id: '3',
        name: 'Product & Design',
        code: 'PROD',
        description: 'Product management and UX design',
        directorId: 'emp-3',
        parentId: '1',
        level: 1,
        employeeCount: 18,
        budget: 800000,
        color: '#f97316',
        createdAt: '2024-01-01',
        updatedAt: '2024-01-01',
      },
      isDepartment: true,
      childrenCount: 18,
      expanded: true,
    },
  },
  {
    id: '4',
    type: 'department',
    position: { x: 700, y: 250 },
    data: {
      department: {
        id: '4',
        name: 'Sales & Marketing',
        code: 'SALES',
        description: 'Revenue generation and brand',
        directorId: 'emp-4',
        parentId: '1',
        level: 1,
        employeeCount: 22,
        budget: 1200000,
        color: '#22c55e',
        createdAt: '2024-01-01',
        updatedAt: '2024-01-01',
      },
      isDepartment: true,
      childrenCount: 22,
      expanded: true,
    },
  },
  {
    id: '5',
    type: 'department',
    position: { x: 1000, y: 250 },
    data: {
      department: {
        id: '5',
        name: 'Operations & HR',
        code: 'OPS',
        description: 'Operations, HR, and administration',
        directorId: 'emp-5',
        parentId: '1',
        level: 1,
        employeeCount: 12,
        budget: 600000,
        color: '#ec4899',
        createdAt: '2024-01-01',
        updatedAt: '2024-01-01',
      },
      isDepartment: true,
      childrenCount: 12,
      expanded: true,
    },
  },
  // Engineering employees
  {
    id: 'eng-1',
    type: 'employee',
    position: { x: 50, y: 450 },
    data: {
      employee: {
        id: 'emp-2',
        employeeId: 'ENG-001',
        firstName: 'Sarah',
        lastName: 'Chen',
        email: 'sarah.chen@demongroup.com',
        departmentId: '2',
        departmentName: 'Engineering',
        position: 'VP of Engineering',
        level: 'vp',
        managerId: 'emp-1',
        hireDate: '2023-03-15',
        status: 'active',
        employmentType: 'full-time',
        location: 'San Francisco',
        timezone: 'America/Los_Angeles',
        skills: [],
        createdAt: '2023-03-15',
        updatedAt: '2024-01-01',
      },
      isDepartment: false,
      childrenCount: 0,
      expanded: true,
    },
  },
  {
    id: 'eng-2',
    type: 'employee',
    position: { x: 150, y: 450 },
    data: {
      employee: {
        id: 'emp-6',
        employeeId: 'ENG-002',
        firstName: 'Michael',
        lastName: 'Rodriguez',
        email: 'michael.rodriguez@demongroup.com',
        departmentId: '2',
        departmentName: 'Engineering',
        position: 'Senior Backend Engineer',
        level: 'senior',
        managerId: 'emp-2',
        hireDate: '2023-06-20',
        status: 'active',
        employmentType: 'full-time',
        location: 'Austin',
        timezone: 'America/Chicago',
        skills: [],
        createdAt: '2023-06-20',
        updatedAt: '2024-01-01',
      },
      isDepartment: false,
      childrenCount: 0,
      expanded: true,
    },
  },
  {
    id: 'eng-3',
    type: 'employee',
    position: { x: 250, y: 450 },
    data: {
      employee: {
        id: 'emp-7',
        employeeId: 'ENG-003',
        firstName: 'Emily',
        lastName: 'Watson',
        email: 'emily.watson@demongroup.com',
        departmentId: '2',
        departmentName: 'Engineering',
        position: 'Frontend Lead',
        level: 'lead',
        managerId: 'emp-2',
        hireDate: '2023-05-10',
        status: 'active',
        employmentType: 'full-time',
        location: 'New York',
        timezone: 'America/New_York',
        skills: [],
        createdAt: '2023-05-10',
        updatedAt: '2024-01-01',
      },
      isDepartment: false,
      childrenCount: 0,
      expanded: true,
    },
  },
  // Product employees
  {
    id: 'prod-1',
    type: 'employee',
    position: { x: 350, y: 450 },
    data: {
      employee: {
        id: 'emp-3',
        employeeId: 'PROD-001',
        firstName: 'David',
        lastName: 'Kim',
        email: 'david.kim@demongroup.com',
        departmentId: '3',
        departmentName: 'Product & Design',
        position: 'VP of Product',
        level: 'vp',
        managerId: 'emp-1',
        hireDate: '2023-02-28',
        status: 'active',
        employmentType: 'full-time',
        location: 'San Francisco',
        timezone: 'America/Los_Angeles',
        skills: [],
        createdAt: '2023-02-28',
        updatedAt: '2024-01-01',
      },
      isDepartment: false,
      childrenCount: 0,
      expanded: true,
    },
  },
  // Sales employees
  {
    id: 'sales-1',
    type: 'employee',
    position: { x: 650, y: 450 },
    data: {
      employee: {
        id: 'emp-4',
        employeeId: 'SALES-001',
        firstName: 'Jennifer',
        lastName: 'Martinez',
        email: 'jennifer.martinez@demongroup.com',
        departmentId: '4',
        departmentName: 'Sales & Marketing',
        position: 'VP of Sales',
        level: 'vp',
        managerId: 'emp-1',
        hireDate: '2023-04-12',
        status: 'active',
        employmentType: 'full-time',
        location: 'Chicago',
        timezone: 'America/Chicago',
        skills: [],
        createdAt: '2023-04-12',
        updatedAt: '2024-01-01',
      },
      isDepartment: false,
      childrenCount: 0,
      expanded: true,
    },
  },
  // Operations employees
  {
    id: 'ops-1',
    type: 'employee',
    position: { x: 950, y: 450 },
    data: {
      employee: {
        id: 'emp-5',
        employeeId: 'OPS-001',
        firstName: 'Robert',
        lastName: 'Thompson',
        email: 'robert.thompson@demongroup.com',
        departmentId: '5',
        departmentName: 'Operations & HR',
        position: 'VP of Operations',
        level: 'vp',
        managerId: 'emp-1',
        hireDate: '2023-01-15',
        status: 'active',
        employmentType: 'full-time',
        location: 'San Francisco',
        timezone: 'America/Los_Angeles',
        skills: [],
        createdAt: '2023-01-15',
        updatedAt: '2024-01-01',
      },
      isDepartment: false,
      childrenCount: 0,
      expanded: true,
    },
  },
]

const initialEdges: Edge[] = [
  { id: 'e1-2', source: '1', target: '2', type: 'smoothstep', style: { stroke: '#1f2937', strokeWidth: 1.5 } },
  { id: 'e1-3', source: '1', target: '3', type: 'smoothstep', style: { stroke: '#1f2937', strokeWidth: 1.5 } },
  { id: 'e1-4', source: '1', target: '4', type: 'smoothstep', style: { stroke: '#1f2937', strokeWidth: 1.5 } },
  { id: 'e1-5', source: '1', target: '5', type: 'smoothstep', style: { stroke: '#1f2937', strokeWidth: 1.5 } },
  { id: 'e2-eng1', source: '2', target: 'eng-1', type: 'smoothstep', style: { stroke: '#8b5cf6', strokeWidth: 1.5, strokeDasharray: '5,5' } },
  { id: 'eeng1-eng2', source: 'eng-1', target: 'eng-2', type: 'smoothstep', style: { stroke: '#8b5cf6', strokeWidth: 1.5, strokeDasharray: '5,5' } },
  { id: 'eeng1-eng3', source: 'eng-1', target: 'eng-3', type: 'smoothstep', style: { stroke: '#8b5cf6', strokeWidth: 1.5, strokeDasharray: '5,5' } },
  { id: 'e3-prod1', source: '3', target: 'prod-1', type: 'smoothstep', style: { stroke: '#f97316', strokeWidth: 1.5, strokeDasharray: '5,5' } },
  { id: 'e4-sales1', source: '4', target: 'sales-1', type: 'smoothstep', style: { stroke: '#22c55e', strokeWidth: 1.5, strokeDasharray: '5,5' } },
  { id: 'e5-ops1', source: '5', target: 'ops-1', type: 'smoothstep', style: { stroke: '#ec4899', strokeWidth: 1.5, strokeDasharray: '5,5' } },
]

export default function OrganizationChart() {
  const [nodes, setNodes, onNodesChange] = useNodesState(initialNodes)
  const [edges, setEdges, onEdgesChange] = useEdgesState(initialEdges)
  const [searchQuery, setSearchQuery] = useState('')
  const [viewMode, setViewMode] = useState<'departments' | 'all'>('departments')
  const [zoom, setZoom] = useState(1)
  const [showMiniMap, setShowMiniMap] = useState(true)
  const [showBackground, setShowBackground] = useState(true)

  const { data: departmentsData } = useDepartments()
  const { data: employeesData } = useEmployees()

  const onConnect = useCallback((params: Connection) => setEdges((eds) => addEdge(params, eds)), [setEdges])

  const handleZoomIn = () => setZoom(z => Math.min(z + 0.1, 2))
  const handleZoomOut = () => setZoom(z => Math.max(z - 0.1, 0.3))
  const handleResetView = () => setZoom(1)

  const filteredNodes = nodes.filter(node => {
    if (!searchQuery) return true
    const data = node.data
    if (data.isDepartment) {
      return data.department?.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
             data.department?.code.toLowerCase().includes(searchQuery.toLowerCase())
    }
    return data.employee?.firstName.toLowerCase().includes(searchQuery.toLowerCase()) ||
           data.employee?.lastName.toLowerCase().includes(searchQuery.toLowerCase()) ||
           data.employee?.email.toLowerCase().includes(searchQuery.toLowerCase()) ||
           data.employee?.position.toLowerCase().includes(searchQuery.toLowerCase())
  })

  const departmentNodes = filteredNodes.filter(n => n.data.isDepartment)
  const employeeNodes = filteredNodes.filter(n => !n.data.isDepartment)

  const stats = {
    totalDepartments: departmentNodes.length,
    totalEmployees: employeeNodes.length,
    totalBudget: departmentNodes.reduce((sum, n) => sum + (n.data.department?.budget || 0), 0),
  }

  return (
    <div className="h-[calc(100vh-200px)] min-h-[600px] flex flex-col">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 mb-4 p-4 bg-trustguard-surface border border-trustguard-border rounded-2xl">
        <div className="flex items-center gap-4 flex-wrap">
          <div className="flex items-center gap-2">
            <Layout className="h-5 w-5 text-trustguard-teal" />
            <h2 className="text-xl font-bold text-white">Organization Chart</h2>
          </div>
          <div className="hidden sm:flex items-center gap-2 px-3 py-1 bg-trustguard-bg border border-trustguard-border rounded-xl text-sm text-gray-400">
            <span>{stats.totalDepartments} departments</span>
            <span className="text-trustguard-border">|</span>
            <span>{stats.totalEmployees} employees</span>
            <span className="text-trustguard-border">|</span>
            <span className="font-mono text-trustguard-yellow">${(stats.totalBudget / 1000000).toFixed(1)}M budget</span>
          </div>
        </div>
        <div className="flex items-center gap-2 flex-wrap">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-gray-400" />
            <Input
              placeholder="Search departments, employees..."
              value={searchQuery}
              onChange={e => setSearchQuery(e.target.value)}
              className="w-64 pl-10"
            />
          </div>
          <Select value={viewMode} onValueChange={setViewMode as any} className="w-40">
            <SelectTrigger>
              <SelectValue placeholder="View mode" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="departments">Departments Only</SelectItem>
              <SelectItem value="all">All (with employees)</SelectItem>
            </SelectContent>
          </Select>
          <Button variant="ghost" size="icon" onClick={handleZoomOut} title="Zoom out">
            <ZoomOut className="h-4 w-4" />
          </Button>
          <Button variant="ghost" size="icon" onClick={handleResetView} title="Reset view">
            <RefreshCw className="h-4 w-4" />
          </Button>
          <Button variant="ghost" size="icon" onClick={handleZoomIn} title="Zoom in">
            <ZoomIn className="h-4 w-4" />
          </Button>
          <Button variant="ghost" size="icon" onClick={() => setShowMiniMap(!showMiniMap)} title="Toggle minimap">
            {showMiniMap ? <Eye className="h-4 w-4" /> : <EyeOff className="h-4 w-4" />}
          </Button>
          <Button variant="ghost" size="icon" onClick={() => setShowBackground(!showBackground)} title="Toggle grid">
            <Layout className="h-4 w-4" />
          </Button>
          <Button variant="outline" className="gap-2">
            <Plus className="h-4 w-4" />
            Add Department
          </Button>
        </div>
      </div>

      <div className="flex-1 relative">
        <ReactFlow
          nodes={filteredNodes}
          edges={edges}
          onNodesChange={onNodesChange}
          onEdgesChange={onEdgesChange}
          onConnect={onConnect}
          nodeTypes={nodeTypes}
          edgeTypes={edgeTypes}
          fitView={false}
          defaultViewport={{ x: 0, y: 0, zoom: 0.8 }}
          className="h-full"
        >
          {showBackground && <Background color="#1f2937" gap={20} />}
          <Controls className="bg-trustguard-surface border border-trustguard-border" />
          {showMiniMap && (
            <MiniMap
              className="bg-trustguard-surface border border-trustguard-border"
              nodeColor={() => '#14b8a6'}
              maskColor="rgba(20, 184, 166, 0.3)"
            />
          )}
        </ReactFlow>
      </div>

      <div className="mt-4 p-4 bg-trustguard-surface border border-trustguard-border rounded-2xl">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="flex items-center gap-4 p-3 bg-trustguard-bg rounded-xl border border-trustguard-border">
            <div className="w-12 h-12 rounded-xl bg-trustguard-teal/20 flex items-center justify-center">
              <Building2 className="h-6 w-6 text-trustguard-teal" />
            </div>
            <div>
              <p className="text-gray-400 text-sm">Total Departments</p>
              <p className="font-bold text-2xl text-white">{stats.totalDepartments}</p>
            </div>
          </div>
          <div className="flex items-center gap-4 p-3 bg-trustguard-bg rounded-xl border border-trustguard-border">
            <div className="w-12 h-12 rounded-xl bg-trustguard-purple/20 flex items-center justify-center">
              <Users className="h-6 w-6 text-trustguard-purple" />
            </div>
            <div>
              <p className="text-gray-400 text-sm">Total Employees</p>
              <p className="font-bold text-2xl text-white">{stats.totalEmployees}</p>
            </div>
          </div>
          <div className="flex items-center gap-4 p-3 bg-trustguard-bg rounded-xl border border-trustguard-border">
            <div className="w-12 h-12 rounded-xl bg-trustguard-yellow/20 flex items-center justify-center">
              <DollarSign className="h-6 w-6 text-trustguard-yellow" />
            </div>
            <div>
              <p className="text-gray-400 text-sm">Total Budget</p>
              <p className="font-bold text-2xl text-white font-mono">${(stats.totalBudget / 1000000).toFixed(1)}M</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

import { DollarSign } from 'lucide-react'