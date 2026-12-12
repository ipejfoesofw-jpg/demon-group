import axios, { AxiosInstance, AxiosError, InternalAxiosRequestConfig } from 'axios'
import type {
  Agent,
  Job,
  PipelineStats,
  Investigation,
  WebSocketMessage,
  Audit,
  AuditFilters,
  CompanyKPI,
  FinancialSummary,
  ProjectPortfolioHealth,
  Department,
  Employee,
  EmployeeFilters,
  RecruitmentPipeline,
  Candidate,
  Skill,
  SkillRegistryItem,
  VerificationQueueItem,
  VerificationStats,
  Project,
  Task,
  Sprint,
  Budget,
  Expense,
  FinancialReport,
} from '@/types'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
const API_PREFIX = '/api/v1'

class ApiClient {
  private client: AxiosInstance

  constructor() {
    this.client = axios.create({
      baseURL: `${API_URL}${API_PREFIX}`,
      headers: {
        'Content-Type': 'application/json',
      },
      timeout: 30000,
    })

    this.client.interceptors.request.use(
      (config: InternalAxiosRequestConfig) => {
        const token = typeof window !== 'undefined' ? localStorage.getItem('auth_token') : null
        if (token && config.headers) {
          config.headers.Authorization = `Bearer ${token}`
        }
        return config
      },
      (error) => Promise.reject(error)
    )

    this.client.interceptors.response.use(
      (response) => response,
      (error: AxiosError) => {
        if (error.response?.status === 401) {
          if (typeof window !== 'undefined') {
            localStorage.removeItem('auth_token')
            window.location.href = '/login'
          }
        }
        return Promise.reject(error)
      }
    )
  }

  // Runtime Agents
  async getRuntimeAgents(): Promise<Agent[]> {
    const response = await this.client.get<Agent[]>('runtime/agents')
    return response.data
  }

  async getAgent(agentId: string): Promise<Agent> {
    const response = await this.client.get<Agent>(`runtime/agents/${agentId}`)
    return response.data
  }

  async sendAgentCommand(agentId: string, command: string, payload?: Record<string, any>): Promise<void> {
    await this.client.post(`runtime/agents/${agentId}/command`, { command, payload })
  }

  async getAgentMetrics(agentId: string): Promise<Record<string, number | string>> {
    const response = await this.client.get(`runtime/agents/${agentId}/metrics`)
    return response.data
  }

  // Pipeline
  async getPipelineStats(): Promise<PipelineStats> {
    const response = await this.client.get<PipelineStats>('runtime/pipeline/stats')
    return response.data
  }

  async getJobs(status?: string, limit = 50): Promise<Job[]> {
    const params = new URLSearchParams()
    if (status) params.append('status', status)
    params.append('limit', String(limit))
    const response = await this.client.get<Job[]>(`runtime/pipeline/jobs?${params.toString()}`)
    return response.data
  }

  async getJobStatus(jobId: string): Promise<Job> {
    const response = await this.client.get<Job>(`runtime/pipeline/jobs/${jobId}`)
    return response.data
  }

  async submitJob(mediaId: string, mediaType: string, priority = 0): Promise<{ job_id: string }> {
    const response = await this.client.post<{ job_id: string }>('runtime/pipeline/jobs', {
      media_id: mediaId,
      media_type: mediaType,
      priority,
    })
    return response.data
  }

  async cancelJob(jobId: string): Promise<void> {
    await this.client.post(`runtime/pipeline/jobs/${jobId}/cancel`)
  }

  async retryJob(jobId: string): Promise<Job> {
    const response = await this.client.post<Job>(`runtime/pipeline/jobs/${jobId}/retry`)
    return response.data
  }

  // Investigations
  async getInvestigations(status?: string): Promise<Investigation[]> {
    const params = status ? `?status=${status}` : ''
    const response = await this.client.get<Investigation[]>(`investigations${params}`)
    return response.data
  }

  async getInvestigation(id: string): Promise<Investigation> {
    const response = await this.client.get<Investigation>(`investigations/${id}`)
    return response.data
  }

  async createInvestigation(data: Partial<Investigation>): Promise<Investigation> {
    const response = await this.client.post<Investigation>('investigations', data)
    return response.data
  }

  async updateInvestigation(id: string, data: Partial<Investigation>): Promise<Investigation> {
    const response = await this.client.patch<Investigation>(`investigations/${id}`, data)
    return response.data
  }

  async addEvidence(investigationId: string, evidence: { type: string; url: string; description: string }): Promise<void> {
    await this.client.post(`investigations/${investigationId}/evidence`, evidence)
  }

  async addFinding(investigationId: string, finding: { title: string; description: string; severity: string }): Promise<void> {
    await this.client.post(`investigations/${investigationId}/findings`, finding)
  }

  // Health
  async healthCheck(): Promise<{ status: string; timestamp: string }> {
    const response = await this.client.get('health')
    return response.data
  }

  // Audits
  async getAudits(filters?: AuditFilters): Promise<{ data: Audit[]; total: number }> {
    const params = new URLSearchParams()
    if (filters?.status) params.append('status', filters.status)
    if (filters?.search) params.append('search', filters.search)
    if (filters?.page) params.append('page', String(filters.page))
    if (filters?.limit) params.append('limit', String(filters.limit))
    const response = await this.client.get<{ data: Audit[]; total: number }>(`audits?${params.toString()}`)
    return response.data
  }

  async getAudit(id: string): Promise<Audit> {
    const response = await this.client.get<Audit>(`audits/${id}`)
    return response.data
  }

  async createAudit(data: Partial<Audit>): Promise<Audit> {
    const response = await this.client.post<Audit>('audits', data)
    return response.data
  }

  async startAudit(id: string): Promise<Audit> {
    const response = await this.client.post<Audit>(`audits/${id}/start`)
    return response.data
  }

  async cancelAudit(id: string): Promise<void> {
    await this.client.post(`audits/${id}/cancel`)
  }

  // Company Dashboard - Executive
  async getCompanyKPIs(): Promise<CompanyKPI[]> {
    const response = await this.client.get<CompanyKPI[]>('company/kpis')
    return response.data
  }

  async getFinancialSummary(): Promise<FinancialSummary> {
    const response = await this.client.get<FinancialSummary>('company/financial-summary')
    return response.data
  }

  async getPortfolioHealth(): Promise<ProjectPortfolioHealth> {
    const response = await this.client.get<ProjectPortfolioHealth>('company/portfolio-health')
    return response.data
  }

  // Company Dashboard - Organization
  async getDepartments(): Promise<Department[]> {
    const response = await this.client.get<Department[]>('company/departments')
    return response.data
  }

  async getDepartment(id: string): Promise<Department> {
    const response = await this.client.get<Department>(`company/departments/${id}`)
    return response.data
  }

  async createDepartment(data: Partial<Department>): Promise<Department> {
    const response = await this.client.post<Department>('company/departments', data)
    return response.data
  }

  async updateDepartment(id: string, data: Partial<Department>): Promise<Department> {
    const response = await this.client.patch<Department>(`company/departments/${id}`, data)
    return response.data
  }

  async deleteDepartment(id: string): Promise<void> {
    await this.client.delete(`company/departments/${id}`)
  }

  // Company Dashboard - Employees
  async getEmployees(filters?: EmployeeFilters): Promise<{ data: Employee[]; total: number }> {
    const params = new URLSearchParams()
    if (filters?.search) params.append('search', filters.search)
    if (filters?.departmentId) params.append('departmentId', filters.departmentId)
    if (filters?.status) params.append('status', filters.status)
    if (filters?.level) params.append('level', filters.level)
    if (filters?.employmentType) params.append('employmentType', filters.employmentType)
    if (filters?.location) params.append('location', filters.location)
    if (filters?.page) params.append('page', String(filters.page))
    if (filters?.limit) params.append('limit', String(filters.limit))
    if (filters?.sortBy) params.append('sortBy', filters.sortBy)
    if (filters?.sortOrder) params.append('sortOrder', filters.sortOrder)
    const response = await this.client.get<{ data: Employee[]; total: number }>(`company/employees?${params.toString()}`)
    return response.data
  }

  async getEmployee(id: string): Promise<Employee> {
    const response = await this.client.get<Employee>(`company/employees/${id}`)
    return response.data
  }

  async createEmployee(data: Partial<Employee>): Promise<Employee> {
    const response = await this.client.post<Employee>('company/employees', data)
    return response.data
  }

  async updateEmployee(id: string, data: Partial<Employee>): Promise<Employee> {
    const response = await this.client.patch<Employee>(`company/employees/${id}`, data)
    return response.data
  }

  async deleteEmployee(id: string): Promise<void> {
    await this.client.delete(`company/employees/${id}`)
  }

  async getEmployeeDocuments(employeeId: string): Promise<any[]> {
    const response = await this.client.get(`company/employees/${employeeId}/documents`)
    return response.data
  }

  async uploadEmployeeDocument(employeeId: string, data: FormData): Promise<any> {
    const response = await this.client.post(`company/employees/${employeeId}/documents`, data, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    return response.data
  }

  // Company Dashboard - HR / Recruitment
  async getRecruitmentPipelines(): Promise<RecruitmentPipeline[]> {
    const response = await this.client.get<RecruitmentPipeline[]>('company/recruitment/pipelines')
    return response.data
  }

  async getRecruitmentPipeline(id: string): Promise<RecruitmentPipeline> {
    const response = await this.client.get<RecruitmentPipeline>(`company/recruitment/pipelines/${id}`)
    return response.data
  }

  async createRecruitmentPipeline(data: Partial<RecruitmentPipeline>): Promise<RecruitmentPipeline> {
    const response = await this.client.post<RecruitmentPipeline>('company/recruitment/pipelines', data)
    return response.data
  }

  async updateRecruitmentPipeline(id: string, data: Partial<RecruitmentPipeline>): Promise<RecruitmentPipeline> {
    const response = await this.client.patch<RecruitmentPipeline>(`company/recruitment/pipelines/${id}`, data)
    return response.data
  }

  async addCandidate(pipelineId: string, data: Partial<Candidate>): Promise<Candidate> {
    const response = await this.client.post<Candidate>(`company/recruitment/pipelines/${pipelineId}/candidates`, data)
    return response.data
  }

  async updateCandidate(pipelineId: string, candidateId: string, data: Partial<Candidate>): Promise<Candidate> {
    const response = await this.client.patch<Candidate>(`company/recruitment/pipelines/${pipelineId}/candidates/${candidateId}`, data)
    return response.data
  }

  async moveCandidateStage(pipelineId: string, candidateId: string, stage: string): Promise<Candidate> {
    const response = await this.client.post<Candidate>(`company/recruitment/pipelines/${pipelineId}/candidates/${candidateId}/stage`, { stage })
    return response.data
  }

  // Company Dashboard - Skill Registry
  async getSkills(): Promise<Skill[]> {
    const response = await this.client.get<Skill[]>('company/skills')
    return response.data
  }

  async getSkill(id: string): Promise<Skill> {
    const response = await this.client.get<Skill>(`company/skills/${id}`)
    return response.data
  }

  async createSkill(data: Partial<Skill>): Promise<Skill> {
    const response = await this.client.post<Skill>('company/skills', data)
    return response.data
  }

  async updateSkill(id: string, data: Partial<Skill>): Promise<Skill> {
    const response = await this.client.patch<Skill>(`company/skills/${id}`, data)
    return response.data
  }

  async deleteSkill(id: string): Promise<void> {
    await this.client.delete(`company/skills/${id}`)
  }

  async getSkillRegistry(): Promise<SkillRegistryItem[]> {
    const response = await this.client.get<SkillRegistryItem[]>('company/skill-registry')
    return response.data
  }

  async createSkillRegistryItem(data: Partial<SkillRegistryItem>): Promise<SkillRegistryItem> {
    const response = await this.client.post<SkillRegistryItem>('company/skill-registry', data)
    return response.data
  }

  async updateSkillRegistryItem(id: string, data: Partial<SkillRegistryItem>): Promise<SkillRegistryItem> {
    const response = await this.client.patch<SkillRegistryItem>(`company/skill-registry/${id}`, data)
    return response.data
  }

  async approveSkillRegistryItem(id: string, approvedBy: string): Promise<SkillRegistryItem> {
    const response = await this.client.post<SkillRegistryItem>(`company/skill-registry/${id}/approve`, { approvedBy })
    return response.data
  }

  async rejectSkillRegistryItem(id: string, reason: string): Promise<SkillRegistryItem> {
    const response = await this.client.post<SkillRegistryItem>(`company/skill-registry/${id}/reject`, { reason })
    return response.data
  }

  async installSkillRegistryItem(id: string, installedBy: string, notes?: string): Promise<SkillRegistryItem> {
    const response = await this.client.post<SkillRegistryItem>(`company/skill-registry/${id}/install`, { installedBy, notes })
    return response.data
  }

  // Company Dashboard - Verification Center
  async getVerificationQueue(filters?: { status?: string; type?: string; department?: string }): Promise<VerificationQueueItem[]> {
    const params = new URLSearchParams()
    if (filters?.status) params.append('status', filters.status)
    if (filters?.type) params.append('type', filters.type)
    if (filters?.department) params.append('department', filters.department)
    const response = await this.client.get<VerificationQueueItem[]>(`company/verification/queue?${params.toString()}`)
    return response.data
  }

  async getVerificationItem(id: string): Promise<VerificationQueueItem> {
    const response = await this.client.get<VerificationQueueItem>(`company/verification/queue/${id}`)
    return response.data
  }

  async assignVerifier(itemId: string, verifierId: string): Promise<VerificationQueueItem> {
    const response = await this.client.post<VerificationQueueItem>(`company/verification/queue/${itemId}/assign`, { verifierId })
    return response.data
  }

  async updateVerificationStatus(itemId: string, status: string, notes?: string): Promise<VerificationQueueItem> {
    const response = await this.client.patch<VerificationQueueItem>(`company/verification/queue/${itemId}/status`, { status, notes })
    return response.data
  }

  async completeVerificationChecklist(itemId: string, checklistItemId: string, completed: boolean, notes?: string): Promise<VerificationQueueItem> {
    const response = await this.client.post<VerificationQueueItem>(`company/verification/queue/${itemId}/checklist/${checklistItemId}`, { completed, notes })
    return response.data
  }

  async getVerificationStats(): Promise<VerificationStats> {
    const response = await this.client.get<VerificationStats>('company/verification/stats')
    return response.data
  }

  // Company Dashboard - Project Portfolio
  async getProjects(filters?: { status?: string; departmentId?: string }): Promise<Project[]> {
    const params = new URLSearchParams()
    if (filters?.status) params.append('status', filters.status)
    if (filters?.departmentId) params.append('departmentId', filters.departmentId)
    const response = await this.client.get<Project[]>(`company/projects?${params.toString()}`)
    return response.data
  }

  async getProject(id: string): Promise<Project> {
    const response = await this.client.get<Project>(`company/projects/${id}`)
    return response.data
  }

  async createProject(data: Partial<Project>): Promise<Project> {
    const response = await this.client.post<Project>('company/projects', data)
    return response.data
  }

  async updateProject(id: string, data: Partial<Project>): Promise<Project> {
    const response = await this.client.patch<Project>(`company/projects/${id}`, data)
    return response.data
  }

  async deleteProject(id: string): Promise<void> {
    await this.client.delete(`company/projects/${id}`)
  }

  async addProjectTeamMember(projectId: string, data: Partial<ProjectTeamMember>): Promise<ProjectTeamMember> {
    const response = await this.client.post<ProjectTeamMember>(`company/projects/${projectId}/team`, data)
    return response.data
  }

  async updateProjectTeamMember(projectId: string, memberId: string, data: Partial<ProjectTeamMember>): Promise<ProjectTeamMember> {
    const response = await this.client.patch<ProjectTeamMember>(`company/projects/${projectId}/team/${memberId}`, data)
    return response.data
  }

  async removeProjectTeamMember(projectId: string, memberId: string): Promise<void> {
    await this.client.delete(`company/projects/${projectId}/team/${memberId}`)
  }

  // Company Dashboard - Task Management
  async getTasks(filters?: { projectId?: string; status?: string; assigneeId?: string; sprintId?: string }): Promise<Task[]> {
    const params = new URLSearchParams()
    if (filters?.projectId) params.append('projectId', filters.projectId)
    if (filters?.status) params.append('status', filters.status)
    if (filters?.assigneeId) params.append('assigneeId', filters.assigneeId)
    if (filters?.sprintId) params.append('sprintId', filters.sprintId)
    const response = await this.client.get<Task[]>(`company/tasks?${params.toString()}`)
    return response.data
  }

  async getTask(id: string): Promise<Task> {
    const response = await this.client.get<Task>(`company/tasks/${id}`)
    return response.data
  }

  async createTask(data: Partial<Task>): Promise<Task> {
    const response = await this.client.post<Task>('company/tasks', data)
    return response.data
  }

  async updateTask(id: string, data: Partial<Task>): Promise<Task> {
    const response = await this.client.patch<Task>(`company/tasks/${id}`, data)
    return response.data
  }

  async deleteTask(id: string): Promise<void> {
    await this.client.delete(`company/tasks/${id}`)
  }

  async moveTaskStatus(taskId: string, status: string): Promise<Task> {
    const response = await this.client.post<Task>(`company/tasks/${taskId}/status`, { status })
    return response.data
  }

  async addTaskComment(taskId: string, content: string): Promise<TaskComment> {
    const response = await this.client.post<TaskComment>(`company/tasks/${taskId}/comments`, { content })
    return response.data
  }

  async getSprints(projectId?: string): Promise<Sprint[]> {
    const params = projectId ? `?projectId=${projectId}` : ''
    const response = await this.client.get<Sprint[]>(`company/sprints${params}`)
    return response.data
  }

  async createSprint(data: Partial<Sprint>): Promise<Sprint> {
    const response = await this.client.post<Sprint>('company/sprints', data)
    return response.data
  }

  async updateSprint(id: string, data: Partial<Sprint>): Promise<Sprint> {
    const response = await this.client.patch<Sprint>(`company/sprints/${id}`, data)
    return response.data
  }

  // Company Dashboard - Finance
  async getBudgets(filters?: { departmentId?: string; fiscalYear?: string }): Promise<Budget[]> {
    const params = new URLSearchParams()
    if (filters?.departmentId) params.append('departmentId', filters.departmentId)
    if (filters?.fiscalYear) params.append('fiscalYear', filters.fiscalYear)
    const response = await this.client.get<Budget[]>(`company/budgets?${params.toString()}`)
    return response.data
  }

  async getBudget(id: string): Promise<Budget> {
    const response = await this.client.get<Budget>(`company/budgets/${id}`)
    return response.data
  }

  async createBudget(data: Partial<Budget>): Promise<Budget> {
    const response = await this.client.post<Budget>('company/budgets', data)
    return response.data
  }

  async updateBudget(id: string, data: Partial<Budget>): Promise<Budget> {
    const response = await this.client.patch<Budget>(`company/budgets/${id}`, data)
    return response.data
  }

  async getExpenses(filters?: { budgetId?: string; categoryId?: string; status?: string }): Promise<Expense[]> {
    const params = new URLSearchParams()
    if (filters?.budgetId) params.append('budgetId', filters.budgetId)
    if (filters?.categoryId) params.append('categoryId', filters.categoryId)
    if (filters?.status) params.append('status', filters.status)
    const response = await this.client.get<Expense[]>(`company/expenses?${params.toString()}`)
    return response.data
  }

  async createExpense(data: Partial<Expense>): Promise<Expense> {
    const response = await this.client.post<Expense>('company/expenses', data)
    return response.data
  }

  async updateExpense(id: string, data: Partial<Expense>): Promise<Expense> {
    const response = await this.client.patch<Expense>(`company/expenses/${id}`, data)
    return response.data
  }

  async approveExpense(id: string): Promise<Expense> {
    const response = await this.client.post<Expense>(`company/expenses/${id}/approve`)
    return response.data
  }

  async getFinancialReports(): Promise<FinancialReport[]> {
    const response = await this.client.get<FinancialReport[]>('company/financial-reports')
    return response.data
  }

  async generateFinancialReport(type: string, period: string): Promise<FinancialReport> {
    const response = await this.client.post<FinancialReport>('company/financial-reports/generate', { type, period })
    return response.data
  }
}

export const api = new ApiClient()