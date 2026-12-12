'use client'

import { useState, useMemo } from 'react'
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Badge } from '@/components/ui/Badge'
import { Input } from '@/components/ui/Input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/Select'
import { Avatar, AvatarImage, AvatarFallback } from '@/components/ui/Avatar'
import { DataTable, Column } from '@/components/company/DataTable'
import { Modal, ConfirmDialog } from '@/components/company/Modals'
import { useEmployees, useCreateEmployee, useUpdateEmployee, useDeleteEmployee } from '@/hooks/useCompany'
import { useDepartments } from '@/hooks/useCompany'
import { Employee, EmployeeFilters } from '@/types'
import {
  Search,
  Plus,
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
} from 'lucide-react'
import { cn, formatCurrency } from '@/lib/utils'
import { format } from 'date-fns'

const mockEmployees: Employee[] = [
  {
    id: '1',
    employeeId: 'EMP-001',
    firstName: 'Sarah',
    lastName: 'Chen',
    email: 'sarah.chen@demongroup.com',
    phone: '+1-555-0123',
    avatar: '',
    departmentId: '2',
    departmentName: 'Engineering',
    position: 'VP of Engineering',
    level: 'vp',
    managerId: null,
    hireDate: '2023-03-15',
    status: 'active',
    employmentType: 'full-time',
    location: 'San Francisco',
    timezone: 'America/Los_Angeles',
    skills: [],
    salary: 285000,
    equity: 0.5,
    performanceRating: 4.8,
    lastReviewDate: '2024-03-15',
    nextReviewDate: '2024-09-15',
    createdAt: '2023-03-15',
    updatedAt: '2024-01-15',
  },
  {
    id: '2',
    employeeId: 'EMP-002',
    firstName: 'Michael',
    lastName: 'Rodriguez',
    email: 'michael.rodriguez@demongroup.com',
    phone: '+1-555-0124',
    avatar: '',
    departmentId: '2',
    departmentName: 'Engineering',
    position: 'Senior Backend Engineer',
    level: 'senior',
    managerId: '1',
    hireDate: '2023-06-20',
    status: 'active',
    employmentType: 'full-time',
    location: 'Austin',
    timezone: 'America/Chicago',
    skills: [],
    salary: 165000,
    equity: 0.05,
    performanceRating: 4.5,
    lastReviewDate: '2023-12-20',
    nextReviewDate: '2024-06-20',
    createdAt: '2023-06-20',
    updatedAt: '2024-01-10',
  },
  {
    id: '3',
    employeeId: 'EMP-003',
    firstName: 'Emily',
    lastName: 'Watson',
    email: 'emily.watson@demongroup.com',
    phone: '+1-555-0125',
    avatar: '',
    departmentId: '2',
    departmentName: 'Engineering',
    position: 'Frontend Lead',
    level: 'lead',
    managerId: '1',
    hireDate: '2023-05-10',
    status: 'active',
    employmentType: 'full-time',
    location: 'New York',
    timezone: 'America/New_York',
    skills: [],
    salary: 185000,
    equity: 0.08,
    performanceRating: 4.7,
    lastReviewDate: '2023-11-10',
    nextReviewDate: '2024-05-10',
    createdAt: '2023-05-10',
    updatedAt: '2024-01-05',
  },
  {
    id: '4',
    employeeId: 'EMP-004',
    firstName: 'David',
    lastName: 'Kim',
    email: 'david.kim@demongroup.com',
    phone: '+1-555-0126',
    avatar: '',
    departmentId: '3',
    departmentName: 'Product & Design',
    position: 'VP of Product',
    level: 'vp',
    managerId: null,
    hireDate: '2023-02-28',
    status: 'active',
    employmentType: 'full-time',
    location: 'San Francisco',
    timezone: 'America/Los_Angeles',
    skills: [],
    salary: 275000,
    equity: 0.4,
    performanceRating: 4.9,
    lastReviewDate: '2024-02-28',
    nextReviewDate: '2024-08-28',
    createdAt: '2023-02-28',
    updatedAt: '2024-01-20',
  },
  {
    id: '5',
    employeeId: 'EMP-005',
    firstName: 'Jennifer',
    lastName: 'Martinez',
    email: 'jennifer.martinez@demongroup.com',
    phone: '+1-555-0127',
    avatar: '',
    departmentId: '4',
    departmentName: 'Sales & Marketing',
    position: 'VP of Sales',
    level: 'vp',
    managerId: null,
    hireDate: '2023-04-12',
    status: 'active',
    employmentType: 'full-time',
    location: 'Chicago',
    timezone: 'America/Chicago',
    skills: [],
    salary: 250000,
    equity: 0.3,
    performanceRating: 4.6,
    lastReviewDate: '2024-04-12',
    nextReviewDate: '2024-10-12',
    createdAt: '2023-04-12',
    updatedAt: '2024-01-18',
  },
  {
    id: '6',
    employeeId: 'EMP-006',
    firstName: 'Robert',
    lastName: 'Thompson',
    email: 'robert.thompson@demongroup.com',
    phone: '+1-555-0128',
    avatar: '',
    departmentId: '5',
    departmentName: 'Operations & HR',
    position: 'VP of Operations',
    level: 'vp',
    managerId: null,
    hireDate: '2023-01-15',
    status: 'active',
    employmentType: 'full-time',
    location: 'San Francisco',
    timezone: 'America/Los_Angeles',
    skills: [],
    salary: 240000,
    equity: 0.25,
    performanceRating: 4.7,
    lastReviewDate: '2024-01-15',
    nextReviewDate: '2024-07-15',
    createdAt: '2023-01-15',
    updatedAt: '2024-01-08',
  },
  {
    id: '7',
    employeeId: 'EMP-007',
    firstName: 'Lisa',
    lastName: 'Anderson',
    email: 'lisa.anderson@demongroup.com',
    phone: '+1-555-0129',
    avatar: '',
    departmentId: '3',
    departmentName: 'Product & Design',
    position: 'Senior Product Designer',
    level: 'senior',
    managerId: '4',
    hireDate: '2023-07-22',
    status: 'active',
    employmentType: 'full-time',
    location: 'Seattle',
    timezone: 'America/Los_Angeles',
    skills: [],
    salary: 145000,
    equity: 0.03,
    performanceRating: 4.4,
    lastReviewDate: '2024-01-22',
    nextReviewDate: '2024-07-22',
    createdAt: '2023-07-22',
    updatedAt: '2024-01-12',
  },
  {
    id: '8',
    employeeId: 'EMP-008',
    firstName: 'James',
    lastName: 'Wilson',
    email: 'james.wilson@demongroup.com',
    phone: '+1-555-0130',
    avatar: '',
    departmentId: '4',
    departmentName: 'Sales & Marketing',
    position: 'Account Executive',
    level: 'mid',
    managerId: '5',
    hireDate: '2023-09-05',
    status: 'active',
    employmentType: 'full-time',
    location: 'Denver',
    timezone: 'America/Denver',
    skills: [],
    salary: 120000,
    equity: 0.02,
    performanceRating: 4.2,
    lastReviewDate: '2024-03-05',
    nextReviewDate: '2024-09-05',
    createdAt: '2023-09-05',
    updatedAt: '2024-01-03',
  },
  {
    id: '9',
    employeeId: 'EMP-009',
    firstName: 'Amanda',
    lastName: 'Taylor',
    email: 'amanda.taylor@demongroup.com',
    phone: '+1-555-0131',
    avatar: '',
    departmentId: '5',
    departmentName: 'Operations & HR',
    position: 'HR Business Partner',
    level: 'mid',
    managerId: '6',
    hireDate: '2023-08-14',
    status: 'on-leave',
    employmentType: 'full-time',
    location: 'San Francisco',
    timezone: 'America/Los_Angeles',
    skills: [],
    salary: 110000,
    equity: 0.015,
    performanceRating: 4.3,
    lastReviewDate: '2024-02-14',
    nextReviewDate: '2024-08-14',
    createdAt: '2023-08-14',
    updatedAt: '2024-01-22',
  },
  {
    id: '10',
    employeeId: 'EMP-010',
    firstName: 'Christopher',
    lastName: 'Brown',
    email: 'christopher.brown@demongroup.com',
    phone: '+1-555-0132',
    avatar: '',
    departmentId: '2',
    departmentName: 'Engineering',
    position: 'DevOps Engineer',
    level: 'mid',
    managerId: '1',
    hireDate: '2023-10-30',
    status: 'active',
    employmentType: 'full-time',
    location: 'Remote',
    timezone: 'America/Los_Angeles',
    skills: [],
    salary: 135000,
    equity: 0.025,
    performanceRating: 4.1,
    lastReviewDate: '2024-04-30',
    nextReviewDate: '2024-10-30',
    createdAt: '2023-10-30',
    updatedAt: '2024-01-25',
  },
]

const mockDepartments = [
  { id: '1', name: 'Executive Leadership', code: 'EXEC' },
  { id: '2', name: 'Engineering', code: 'ENG' },
  { id: '3', name: 'Product & Design', code: 'PROD' },
  { id: '4', name: 'Sales & Marketing', code: 'SALES' },
  { id: '5', name: 'Operations & HR', code: 'OPS' },
]

const levels = ['junior', 'mid', 'senior', 'lead', 'director', 'vp', 'c-level']
const employmentTypes = ['full-time', 'part-time', 'contractor', 'intern']
const statuses = ['active', 'on-leave', 'terminated', 'pending']

export default function EmployeeDirectory() {
  const [filters, setFilters] = useState<EmployeeFilters>({
    search: '',
    departmentId: '',
    status: '',
    level: '',
    employmentType: '',
    location: '',
    page: 1,
    limit: 10,
    sortBy: 'lastName',
    sortOrder: 'asc',
  })
  const [showModal, setShowModal] = useState(false)
  const [editingEmployee, setEditingEmployee] = useState<Employee | null>(null)
  const [deleteConfirm, setDeleteConfirm] = useState<string | null>(null)
  const [sortConfig, setSortConfig] = useState<{ key: keyof Employee; direction: 'asc' | 'desc' } | null>(null)
  const [showAdvancedFilters, setShowAdvancedFilters] = useState(false)

  const { data: departmentsData } = useDepartments()
  const { mutate: createEmployee, loading: creating } = useCreateEmployee()
  const { mutate: updateEmployee, loading: updating } = useUpdateEmployee()
  const { mutate: deleteEmployee, loading: deleting } = useDeleteEmployee()

  const departments = departmentsData?.data || mockDepartments
  const employees = mockEmployees

  const filteredAndSortedEmployees = useMemo(() => {
    let result = [...employees]

    if (filters.search) {
      const search = filters.search.toLowerCase()
      result = result.filter(emp =>
        emp.firstName.toLowerCase().includes(search) ||
        emp.lastName.toLowerCase().includes(search) ||
        emp.email.toLowerCase().includes(search) ||
        emp.position.toLowerCase().includes(search) ||
        emp.employeeId.toLowerCase().includes(search)
      )
    }
    if (filters.departmentId) {
      result = result.filter(emp => emp.departmentId === filters.departmentId)
    }
    if (filters.status) {
      result = result.filter(emp => emp.status === filters.status)
    }
    if (filters.level) {
      result = result.filter(emp => emp.level === filters.level)
    }
    if (filters.employmentType) {
      result = result.filter(emp => emp.employmentType === filters.employmentType)
    }
    if (filters.location) {
      result = result.filter(emp => emp.location.toLowerCase().includes(filters.location!.toLowerCase()))
    }

    if (sortConfig) {
      result.sort((a, b) => {
        const aVal = a[sortConfig.key]
        const bVal = b[sortConfig.key]
        if (aVal < bVal) return sortConfig.direction === 'asc' ? -1 : 1
        if (aVal > bVal) return sortConfig.direction === 'asc' ? 1 : -1
        return 0
      })
    }

    return result
  }, [employees, filters, sortConfig])

  const paginatedEmployees = filteredAndSortedEmployees.slice(
    (filters.page - 1) * (filters.limit || 10),
    filters.page * (filters.limit || 10)
  )

  const totalPages = Math.ceil(filteredAndSortedEmployees.length / (filters.limit || 10))

  const handleSort = (key: keyof Employee) => {
    setSortConfig(current => {
      if (current?.key === key && current.direction === 'asc') {
        return { key, direction: 'desc' }
      }
      return { key, direction: 'asc' }
    })
  }

  const getSortIcon = (key: keyof Employee) => {
    if (sortConfig?.key === key) {
      return sortConfig.direction === 'asc' ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />
    }
    return <ChevronDown className="h-4 w-4 text-gray-500" />
  }

  const openCreateModal = () => {
    setEditingEmployee(null)
    setShowModal(true)
  }

  const openEditModal = (employee: Employee) => {
    setEditingEmployee(employee)
    setShowModal(true)
  }

  const handleSubmit = async (data: Partial<Employee>) => {
    try {
      if (editingEmployee) {
        await updateEmployee(editingEmployee.id, data)
      } else {
        await createEmployee(data)
      }
      setShowModal(false)
      setEditingEmployee(null)
    } catch (error) {
      console.error('Error saving employee:', error)
    }
  }

  const handleDelete = async (id: string) => {
    try {
      await deleteEmployee(id)
      setDeleteConfirm(null)
    } catch (error) {
      console.error('Error deleting employee:', error)
    }
  }

  const columns: Column<Employee>[] = [
    {
      key: 'employeeId',
      header: 'ID',
      sortable: true,
      width: '100px',
      render: (row) => <span className="font-mono text-sm text-trustguard-teal-light">{row.employeeId}</span>,
    },
    {
      key: 'name',
      header: 'Name',
      sortable: true,
      render: (row) => (
        <div className="flex items-center gap-3">
          <Avatar className="w-8 h-8">
            <AvatarFallback>
              {row.firstName[0]}{row.lastName[0]}
            </AvatarFallback>
          </Avatar>
          <div>
            <p className="font-medium text-white">{row.firstName} {row.lastName}</p>
            <p className="text-xs text-gray-400">{row.position}</p>
          </div>
        </div>
      ),
    },
    {
      key: 'email',
      header: 'Email',
      sortable: true,
      render: (row) => (
        <a href={`mailto:${row.email}`} className="text-trustguard-teal hover:underline flex items-center gap-1">
          <Mail className="h-3 w-3" />
          {row.email}
        </a>
      ),
    },
    {
      key: 'departmentName',
      header: 'Department',
      sortable: true,
      filterable: true,
      filterOptions: departments.map(d => ({ value: d.id, label: d.name })),
      render: (row) => (
        <Badge variant="outline" className="text-trustguard-teal border-trustguard-teal/30">
          {row.departmentName}
        </Badge>
      ),
    },
    {
      key: 'level',
      header: 'Level',
      sortable: true,
      filterable: true,
      filterOptions: levels.map(l => ({ value: l, label: l.charAt(0).toUpperCase() + l.slice(1) })),
      render: (row) => (
        <Badge variant="secondary" className="text-trustguard-purple border-trustguard-purple/30">
          {row.level.charAt(0).toUpperCase() + row.level.slice(1)}
        </Badge>
      ),
    },
    {
      key: 'status',
      header: 'Status',
      sortable: true,
      filterable: true,
      filterOptions: statuses.map(s => ({ value: s, label: s.charAt(0).toUpperCase() + s.slice(1) })),
      render: (row) => {
        const statusColors = {
          active: 'text-trustguard-green bg-trustguard-green/10 border-trustguard-green/30',
          'on-leave': 'text-trustguard-yellow bg-trustguard-yellow/10 border-trustguard-yellow/30',
          terminated: 'text-trustguard-red bg-trustguard-red/10 border-trustguard-red/30',
          pending: 'text-trustguard-purple bg-trustguard-purple/10 border-trustguard-purple/30',
        }
        return (
          <Badge className={cn('variant-outline', statusColors[row.status])}>
            {row.status.charAt(0).toUpperCase() + row.status.slice(1)}
          </Badge>
        )
      },
    },
    {
      key: 'location',
      header: 'Location',
      sortable: true,
      render: (row) => (
        <span className="flex items-center gap-1 text-gray-300">
          <MapPin className="h-3 w-3" />
          {row.location}
        </span>
      ),
    },
    {
      key: 'hireDate',
      header: 'Hire Date',
      sortable: true,
      render: (row) => (
        <span className="flex items-center gap-1 text-gray-300">
          <Calendar className="h-3 w-3" />
          {format(new Date(row.hireDate), 'MMM d, yyyy')}
        </span>
      ),
    },
    {
      key: 'salary',
      header: 'Salary',
      sortable: true,
      align: 'right',
      render: (row) => (
        <span className="font-mono text-trustguard-yellow">{row.salary ? formatCurrency(row.salary) : 'N/A'}</span>
      ),
    },
    {
      key: 'actions',
      header: 'Actions',
      width: '120px',
      align: 'center',
      render: (row) => (
        <div className="flex items-center justify-center gap-1">
          <Button variant="ghost" size="icon" onClick={() => openEditModal(row)} className="text-gray-400 hover:text-white">
            <Edit className="h-4 w-4" />
          </Button>
          <Button variant="ghost" size="icon" onClick={() => setDeleteConfirm(row.id)} className="text-gray-400 hover:text-trustguard-red">
            <Trash2 className="h-4 w-4" />
          </Button>
        </div>
      ),
    },
  ]

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-white">Employee Directory</h1>
          <p className="text-trustguard-teal-light mt-1">Searchable, filterable employee list with profiles</p>
        </div>
        <div className="flex items-center gap-2">
          <Button variant="outline" onClick={() => setShowAdvancedFilters(!showAdvancedFilters)} className="gap-2">
            <Filter className="h-4 w-4" />
            <span className="hidden sm:inline">Filters</span>
          </Button>
          <Button onClick={openCreateModal} className="gap-2">
            <Plus className="h-4 w-4" />
            <span className="hidden sm:inline">Add Employee</span>
          </Button>
        </div>
      </div>

      {showAdvancedFilters && (
        <Card className="animate-slide-down">
          <CardContent className="pt-0">
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4 p-4">
              <Input
                placeholder="Search employees..."
                value={filters.search || ''}
                onChange={e => setFilters({ ...filters, search: e.target.value, page: 1 })}
                leftIcon={<Search className="h-4 w-4" />}
              />
              <Select value={filters.departmentId || ''} onValueChange={value => setFilters({ ...filters, departmentId: value, page: 1 })}>
                <SelectTrigger><SelectValue placeholder="Department" /></SelectTrigger>
                <SelectContent>
                  <SelectItem value="">All Departments</SelectItem>
                  {departments.map(d => <SelectItem key={d.id} value={d.id}>{d.name}</SelectItem>)}
                </SelectContent>
              </Select>
              <Select value={filters.status || ''} onValueChange={value => setFilters({ ...filters, status: value, page: 1 })}>
                <SelectTrigger><SelectValue placeholder="Status" /></SelectTrigger>
                <SelectContent>
                  <SelectItem value="">All Statuses</SelectItem>
                  {statuses.map(s => <SelectItem key={s} value={s}>{s.charAt(0).toUpperCase() + s.slice(1)}</SelectItem>)}
                </SelectContent>
              </Select>
              <Select value={filters.level || ''} onValueChange={value => setFilters({ ...filters, level: value, page: 1 })}>
                <SelectTrigger><SelectValue placeholder="Level" /></SelectTrigger>
                <SelectContent>
                  <SelectItem value="">All Levels</SelectItem>
                  {levels.map(l => <SelectItem key={l} value={l}>{l.charAt(0).toUpperCase() + l.slice(1)}</SelectItem>)}
                </SelectContent>
              </Select>
              <Select value={filters.employmentType || ''} onValueChange={value => setFilters({ ...filters, employmentType: value, page: 1 })}>
                <SelectTrigger><SelectValue placeholder="Type" /></SelectTrigger>
                <SelectContent>
                  <SelectItem value="">All Types</SelectItem>
                  {employmentTypes.map(t => <SelectItem key={t} value={t}>{t.charAt(0).toUpperCase() + t.slice(1)}</SelectItem>)}
                </SelectContent>
              </Select>
            </div>
          </CardContent>
        </Card>
      )}

      <Card>
        <CardHeader className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <CardTitle>Employees ({filteredAndSortedEmployees.length})</CardTitle>
          <div className="flex items-center gap-2">
            <Select value={String(filters.limit || 10)} onValueChange={value => setFilters({ ...filters, limit: parseInt(value), page: 1 })}>
              <SelectTrigger className="w-36"><SelectValue /></SelectTrigger>
              <SelectContent>
                <SelectItem value="10">10 per page</SelectItem>
                <SelectItem value="25">25 per page</SelectItem>
                <SelectItem value="50">50 per page</SelectItem>
                <SelectItem value="100">100 per page</SelectItem>
              </SelectContent>
            </Select>
          </div>
        </CardHeader>
        <CardContent>
          <DataTable
            data={paginatedEmployees}
            columns={columns}
            loading={false}
            emptyMessage="No employees found matching your criteria"
            sortable
            filterable
            pagination
            pageSize={filters.limit || 10}
            rowKey="id"
            onRowClick={(row) => openEditModal(row)}
          />
        </CardContent>
      </Card>

      <Modal
        isOpen={showModal}
        onClose={() => { setShowModal(false); setEditingEmployee(null); }}
        title={editingEmployee ? 'Edit Employee' : 'Add New Employee'}
        size="lg"
        footer={
          <>
            <Button variant="ghost" onClick={() => { setShowModal(false); setEditingEmployee(null); }}>
              Cancel
            </Button>
            <Button onClick={() => {}} loading={creating || updating}>
              {editingEmployee ? 'Save Changes' : 'Create Employee'}
            </Button>
          </>
        }
      >
        <EmployeeForm
          employee={editingEmployee}
          departments={departments}
          onSubmit={handleSubmit}
        />
      </Modal>

      {deleteConfirm && (
        <ConfirmDialog
          isOpen={!!deleteConfirm}
          onClose={() => setDeleteConfirm(null)}
          onConfirm={() => handleDelete(deleteConfirm!)}
          title="Delete Employee"
          message="Are you sure you want to delete this employee? This action cannot be undone."
          confirmText="Delete"
          variant="danger"
          loading={deleting}
        />
      )}
    </div>
  )
}

function EmployeeForm({ employee, departments, onSubmit }: { employee: Employee | null; departments: any[]; onSubmit: (data: Partial<Employee>) => void }) {
  const [formData, setFormData] = useState<Partial<Employee>>({
    firstName: '',
    lastName: '',
    email: '',
    phone: '',
    departmentId: '',
    position: '',
    level: 'mid',
    employmentType: 'full-time',
    location: '',
    salary: undefined,
    hireDate: new Date().toISOString().split('T')[0],
  })

  if (employee) {
    setFormData({
      firstName: employee.firstName,
      lastName: employee.lastName,
      email: employee.email,
      phone: employee.phone || '',
      departmentId: employee.departmentId,
      position: employee.position,
      level: employee.level,
      employmentType: employee.employmentType,
      location: employee.location,
      salary: employee.salary,
      hireDate: employee.hireDate.split('T')[0],
    })
  }

  const handleChange = (field: string, value: any) => {
    setFormData(prev => ({ ...prev, [field]: value }))
  }

  return (
    <form onSubmit={e => { e.preventDefault(); onSubmit(formData); }} className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="md:col-span-2">
          <label className="block text-sm font-medium text-white mb-1">Personal Information</label>
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">First Name *</label>
          <Input
            value={formData.firstName || ''}
            onChange={e => handleChange('firstName', e.target.value)}
            placeholder="John"
            required
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">Last Name *</label>
          <Input
            value={formData.lastName || ''}
            onChange={e => handleChange('lastName', e.target.value)}
            placeholder="Doe"
            required
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">Email *</label>
          <Input
            type="email"
            value={formData.email || ''}
            onChange={e => handleChange('email', e.target.value)}
            placeholder="john.doe@demongroup.com"
            required
            leftIcon={<Mail className="h-4 w-4" />}
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">Phone</label>
          <Input
            value={formData.phone || ''}
            onChange={e => handleChange('phone', e.target.value)}
            placeholder="+1-555-0000"
            leftIcon={<Phone className="h-4 w-4" />}
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">Department *</label>
          <Select value={formData.departmentId || ''} onValueChange={value => handleChange('departmentId', value)}>
            <SelectTrigger><SelectValue placeholder="Select department" /></SelectTrigger>
            <SelectContent>
              {departments.map(d => <SelectItem key={d.id} value={d.id}>{d.name}</SelectItem>)}
            </SelectContent>
          </Select>
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">Position *</label>
          <Input
            value={formData.position || ''}
            onChange={e => handleChange('position', e.target.value)}
            placeholder="Software Engineer"
            required
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">Level *</label>
          <Select value={formData.level || 'mid'} onValueChange={value => handleChange('level', value)}>
            <SelectTrigger><SelectValue /></SelectTrigger>
            <SelectContent>
              {levels.map(l => <SelectItem key={l} value={l}>{l.charAt(0).toUpperCase() + l.slice(1)}</SelectItem>)}
            </SelectContent>
          </Select>
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">Employment Type *</label>
          <Select value={formData.employmentType || 'full-time'} onValueChange={value => handleChange('employmentType', value)}>
            <SelectTrigger><SelectValue /></SelectTrigger>
            <SelectContent>
              {employmentTypes.map(t => <SelectItem key={t} value={t}>{t.charAt(0).toUpperCase() + t.slice(1)}</SelectItem>)}
            </SelectContent>
          </Select>
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">Location *</label>
          <Input
            value={formData.location || ''}
            onChange={e => handleChange('location', e.target.value)}
            placeholder="San Francisco"
            required
            leftIcon={<MapPin className="h-4 w-4" />}
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">Salary</label>
          <Input
            type="number"
            value={formData.salary || ''}
            onChange={e => handleChange('salary', e.target.value ? parseInt(e.target.value) : undefined)}
            placeholder="120000"
            leftIcon={<DollarSign className="h-4 w-4" />}
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-white mb-1">Hire Date *</label>
          <Input
            type="date"
            value={formData.hireDate || ''}
            onChange={e => handleChange('hireDate', e.target.value)}
            required
            leftIcon={<Calendar className="h-4 w-4" />}
          />
        </div>
      </div>
    </form>
  )
}

import { useState } from 'react'