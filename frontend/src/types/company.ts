export interface CompanyKPI {
  id: string
  name: string
  value: number | string
  previousValue: number | string
  change: number
  changeType: 'increase' | 'decrease' | 'neutral'
  unit: string
  format: 'number' | 'currency' | 'percentage' | 'raw'
  trend: 'up' | 'down' | 'stable'
  description: string
}

export interface FinancialSummary {
  revenue: number
  expenses: number
  profit: number
  profitMargin: number
  cashFlow: number
  runway: number
  burnRate: number
  mrr: number
  arr: number
  revenueGrowth: number
  expenseGrowth: number
}

export interface ProjectPortfolioHealth {
  totalProjects: number
  activeProjects: number
  completedProjects: number
  atRiskProjects: number
  onTrackProjects: number
  overdueProjects: number
  totalBudget: number
  spentBudget: number
  budgetUtilization: number
  avgProjectHealth: number
}

export interface Department {
  id: string
  name: string
  code: string
  description: string
  directorId: string | null
  parentId: string | null
  level: number
  employeeCount: number
  budget: number
  color: string
  createdAt: string
  updatedAt: string
}

export interface Employee {
  id: string
  employeeId: string
  firstName: string
  lastName: string
  email: string
  phone?: string
  avatar?: string
  departmentId: string
  departmentName: string
  position: string
  level: 'junior' | 'mid' | 'senior' | 'lead' | 'director' | 'vp' | 'c-level'
  managerId: string | null
  managerName?: string
  hireDate: string
  terminationDate?: string
  status: 'active' | 'on-leave' | 'terminated' | 'pending'
  employmentType: 'full-time' | 'part-time' | 'contractor' | 'intern'
  location: string
  timezone: string
  skills: EmployeeSkill[]
  salary?: number
  equity?: number
  performanceRating?: number
  lastReviewDate?: string
  nextReviewDate?: string
  emergencyContact?: {
    name: string
    relationship: string
    phone: string
    email: string
  }
  address?: {
    street: string
    city: string
    state: string
    country: string
    postalCode: string
  }
  bankDetails?: {
    bankName: string
    accountNumber: string
    routingNumber: string
  }
  documents?: EmployeeDocument[]
  createdAt: string
  updatedAt: string
}

export interface EmployeeSkill {
  id: string
  skillId: string
  skillName: string
  category: string
  proficiency: number
  certified: boolean
  certifiedAt?: string
  expiresAt?: string
}

export interface EmployeeDocument {
  id: string
  name: string
  type: 'contract' | 'id' | 'tax' | 'bank' | 'performance' | 'other'
  url: string
  uploadedAt: string
  expiresAt?: string
}

export interface EmployeeFilters {
  search?: string
  departmentId?: string
  status?: string
  level?: string
  employmentType?: string
  location?: string
  page?: number
  limit?: number
  sortBy?: string
  sortOrder?: 'asc' | 'desc'
}

export interface RecruitmentPipeline {
  id: string
  title: string
  departmentId: string
  departmentName: string
  status: 'open' | 'screening' | 'interviewing' | 'offer' | 'hired' | 'closed'
  priority: 'low' | 'medium' | 'high' | 'urgent'
  openings: number
  filled: number
  candidates: Candidate[]
  hiringManagerId: string
  hiringManagerName: string
  createdAt: string
  updatedAt: string
  targetStartDate?: string
  budget?: number
}

export interface Candidate {
  id: string
  firstName: string
  lastName: string
  email: string
  phone?: string
  avatar?: string
  resumeUrl?: string
  linkedinUrl?: string
  portfolioUrl?: string
  stage: 'applied' | 'screening' | 'phone' | 'technical' | 'onsite' | 'offer' | 'hired' | 'rejected'
  source: 'linkedin' | 'referral' | 'job_board' | 'career_page' | 'recruiter' | 'other'
  skills: string[]
  experience: number
  expectedSalary?: number
  currentSalary?: number
  noticePeriod?: number
  rating?: number
  notes?: string
  appliedAt: string
  updatedAt: string
}

export interface Skill {
  id: string
  name: string
  category: string
  subcategory?: string
  description: string
  type: 'technical' | 'soft' | 'domain' | 'certification' | 'language' | 'tool'
  level: 'beginner' | 'intermediate' | 'advanced' | 'expert'
  tags: string[]
  prerequisites: string[]
  relatedSkills: string[]
  demandLevel: 'low' | 'medium' | 'high' | 'critical'
  avgSalaryImpact: number
  learningResources: LearningResource[]
  certificationAvailable: boolean
  certificationProviders: string[]
  createdAt: string
  updatedAt: string
}

export interface LearningResource {
  id: string
  title: string
  type: 'course' | 'book' | 'video' | 'article' | 'certification' | 'workshop'
  url: string
  provider: string
  duration: string
  difficulty: 'beginner' | 'intermediate' | 'advanced'
  cost: number
  currency: string
  rating: number
  enrolled: number
}

export interface SkillRegistryItem {
  id: string
  skillId: string
  skill: Skill
  requestedBy: string
  requesterName: string
  requesterDepartment: string
  status: 'discovered' | 'pending_approval' | 'approved' | 'rejected' | 'installing' | 'installed' | 'failed'
  priority: 'low' | 'medium' | 'high' | 'critical'
  businessJustification: string
  estimatedImpact: string
  approvedBy?: string
  approvedAt?: string
  installedAt?: string
  installedBy?: string
  installationNotes?: string
  createdAt: string
  updatedAt: string
}

export interface VerificationQueueItem {
  id: string
  type: 'employee' | 'document' | 'skill' | 'certification' | 'background' | 'reference'
  subjectId: string
  subjectName: string
  subjectType: 'employee' | 'candidate' | 'vendor' | 'partner'
  status: 'pending' | 'in_progress' | 'approved' | 'rejected' | 'expired' | 'flagged'
  priority: 'low' | 'medium' | 'high' | 'critical'
  assignedVerifierId?: string
  assignedVerifierName?: string
  department: string
  requestedBy: string
  requesterName: string
  evidence: VerificationEvidence[]
  checklist: VerificationChecklistItem[]
  deadline?: string
  completedAt?: string
  createdAt: string
  updatedAt: string
}

export interface VerificationEvidence {
  id: string
  type: 'document' | 'screenshot' | 'link' | 'test_result' | 'reference_letter' | 'certificate'
  name: string
  url: string
  description: string
  verified: boolean
  verifiedAt?: string
  verifiedBy?: string
}

export interface VerificationChecklistItem {
  id: string
  name: string
  description: string
  required: boolean
  completed: boolean
  completedAt?: string
  completedBy?: string
  notes?: string
}

export interface VerificationStats {
  totalPending: number
  totalInProgress: number
  totalApproved: number
  totalRejected: number
  totalFlagged: number
  avgProcessingTime: number
  verifierWorkload: VerifierWorkload[]
  slaCompliance: number
  byType: Record<string, number>
  byDepartment: Record<string, number>
}

export interface VerifierWorkload {
  verifierId: string
  verifierName: string
  verifierEmail: string
  department: string
  assignedCount: number
  completedCount: number
  avgTimeToComplete: number
  slaBreaches: number
}

export interface Project {
  id: string
  name: string
  code: string
  description: string
  status: 'planning' | 'active' | 'on_hold' | 'completed' | 'cancelled' | 'archived'
  health: 'green' | 'yellow' | 'red'
  priority: 'low' | 'medium' | 'high' | 'critical'
  startDate: string
  endDate: string
  actualStartDate?: string
  actualEndDate?: string
  budget: number
  spent: number
  progress: number
  departmentId: string
  departmentName: string
  projectManagerId: string
  projectManagerName: string
  teamMembers: ProjectTeamMember[]
  milestones: ProjectMilestone[]
  risks: ProjectRisk[]
  dependencies: ProjectDependency[]
  tags: string[]
  createdAt: string
  updatedAt: string
}

export interface ProjectTeamMember {
  id: string
  employeeId: string
  employeeName: string
  role: string
  allocation: number
  startDate: string
  endDate?: string
}

export interface ProjectMilestone {
  id: string
  name: string
  description: string
  dueDate: string
  completedDate?: string
  status: 'pending' | 'in_progress' | 'completed' | 'delayed'
  deliverables: string[]
}

export interface ProjectRisk {
  id: string
  title: string
  description: string
  probability: 'low' | 'medium' | 'high'
  impact: 'low' | 'medium' | 'high' | 'critical'
  mitigation: string
  ownerId: string
  ownerName: string
  status: 'identified' | 'mitigating' | 'resolved' | 'accepted'
  createdAt: string
  updatedAt: string
}

export interface ProjectDependency {
  id: string
  projectId: string
  projectName: string
  dependencyType: 'blocks' | 'blocked_by' | 'relates_to'
  description: string
}

export interface Task {
  id: string
  title: string
  description: string
  status: 'backlog' | 'todo' | 'in_progress' | 'in_review' | 'verification' | 'done' | 'blocked'
  priority: 'low' | 'medium' | 'high' | 'critical'
  type: 'feature' | 'bug' | 'task' | 'epic' | 'subtask' | 'verification'
  projectId: string
  projectName: string
  assigneeId?: string
  assigneeName?: string
  reporterId: string
  reporterName: string
  estimatedHours?: number
  actualHours?: number
  storyPoints?: number
  sprintId?: string
  sprintName?: string
  dueDate?: string
  startDate?: string
  completedAt?: string
  tags: string[]
  dependencies: TaskDependency[]
  attachments: TaskAttachment[]
  comments: TaskComment[]
  verification?: TaskVerification
  createdAt: string
  updatedAt: string
}

export interface TaskDependency {
  id: string
  taskId: string
  taskTitle: string
  dependencyType: 'blocks' | 'blocked_by' | 'relates_to' | 'duplicates'
}

export interface TaskAttachment {
  id: string
  name: string
  url: string
  type: string
  size: number
  uploadedBy: string
  uploadedAt: string
}

export interface TaskComment {
  id: string
  content: string
  authorId: string
  authorName: string
  authorAvatar?: string
  createdAt: string
  updatedAt: string
}

export interface TaskVerification {
  id: string
  status: 'pending' | 'in_progress' | 'approved' | 'rejected' | 'changes_requested'
  verifierId?: string
  verifierName?: string
  criteria: string[]
  evidence: VerificationEvidence[]
  startedAt?: string
  completedAt?: string
  notes?: string
}

export interface Sprint {
  id: string
  name: string
  goal: string
  startDate: string
  endDate: string
  status: 'planning' | 'active' | 'completed' | 'cancelled'
  projectId: string
  projectName: string
  capacity: number
  committed: number
  completed: number
}

export interface Budget {
  id: string
  name: string
  fiscalYear: string
  period: 'monthly' | 'quarterly' | 'yearly'
  departmentId: string
  departmentName: string
  allocated: number
  spent: number
  committed: number
  available: number
  categories: BudgetCategory[]
  status: 'draft' | 'approved' | 'active' | 'closed'
  approvedBy?: string
  approvedAt?: string
  createdAt: string
  updatedAt: string
}

export interface BudgetCategory {
  id: string
  name: string
  code: string
  allocated: number
  spent: number
  committed: number
  subcategories: BudgetSubcategory[]
}

export interface BudgetSubcategory {
  id: string
  name: string
  allocated: number
  spent: number
  committed: number
}

export interface Expense {
  id: string
  budgetId: string
  categoryId: string
  subcategoryId?: string
  amount: number
  currency: string
  description: string
  vendor?: string
  invoiceNumber?: string
  invoiceDate?: string
  paymentDate?: string
  status: 'draft' | 'submitted' | 'approved' | 'paid' | 'rejected' | 'cancelled'
  approvedBy?: string
  approvedAt?: string
  receiptUrl?: string
  tags: string[]
  createdAt: string
  updatedAt: string
}

export interface FinancialReport {
  id: string
  name: string
  type: 'p&l' | 'balance_sheet' | 'cash_flow' | 'budget_vs_actual' | 'department_spending' | 'project_profitability'
  period: string
  data: Record<string, any>
  generatedAt: string
  generatedBy: string
}

export interface WebSocketCompanyMessage {
  type: 'employee_update' | 'project_update' | 'task_update' | 'verification_update' | 'skill_update' | 'budget_update' | 'kpi_update'
  payload: any
  timestamp: string
  userId: string
}

export interface CompanyDashboardState {
  kpis: CompanyKPI[]
  financialSummary: FinancialSummary | null
  portfolioHealth: ProjectPortfolioHealth | null
  departments: Department[]
  employees: Employee[]
  recruitmentPipelines: RecruitmentPipeline[]
  skills: Skill[]
  skillRegistry: SkillRegistryItem[]
  verificationQueue: VerificationQueueItem[]
  verificationStats: VerificationStats | null
  projects: Project[]
  tasks: Task[]
  sprints: Sprint[]
  budgets: Budget[]
  expenses: Expense[]
  financialReports: FinancialReport[]
  loading: boolean
  error: string | null
}