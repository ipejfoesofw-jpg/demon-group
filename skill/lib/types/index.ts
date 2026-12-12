/**
 * DEMON GROUP - Core Type Definitions
 *
 * All interfaces for the AI company operating system.
 * Used by both Claude Code and Codex platform adapters.
 */

// ============================================
// License & Entitlement Types
// ============================================

export type PlanTier = 'starter' | 'pro' | 'ultra' | 'max' | 'free';

export interface LicenseFeatures {
  maxEmployees: number;
  maxDepartments: number;
  maxProjects: number;
  maxAgentUsagePerMonth: number;
  hrEnabled: boolean;
  verificationEnabled: boolean;
  integrations: string[];
  apiAccess: boolean;
}

export interface License {
  key: string;                    // Format: dg_[a-zA-Z0-9]{32}
  plan: PlanTier;
  deviceId: string;               // UUID v4
  expiresAt: string;              // ISO 8601
  features: LicenseFeatures;
  status: 'active' | 'expired' | 'revoked' | 'suspended';
  activatedAt?: string;
  lastValidatedAt?: string;
}

export interface DeviceActivation {
  deviceId: string;
  licenseKey: string;
  activatedAt: string;
  lastSeenAt: string;
  platform: 'claude-code' | 'codex';
  platformVersion: string;
  hostname: string;
  os: string;
}

// ============================================
// Company Types
// ============================================

export type CompanySize = 'solo' | 'small' | 'medium' | 'large' | 'enterprise';

export interface CompanyConfig {
  name: string;
  industry: string;
  size: CompanySize;
  description?: string;
  website?: string;
  timezone: string;
  language: string;
}

// ============================================
// Employee Types
// ============================================

export type EmployeeRole =
  | 'ceo' | 'coo' | 'cto' | 'cfo'           // Executive
  | 'vp-engineering' | 'vp-product' | 'vp-marketing' | 'vp-sales' | 'vp-operations'  // VPs
  | 'engineering-manager' | 'product-manager' | 'marketing-manager' | 'sales-manager' | 'operations-manager'  // Managers
  | 'senior-engineer' | 'engineer' | 'junior-engineer'  // Engineering
  | 'senior-designer' | 'designer' | 'junior-designer'  // Design
  | 'senior-marketer' | 'marketer' | 'junior-marketer'  // Marketing
  | 'senior-sales' | 'sales-rep' | 'junior-sales'       // Sales
  | 'hr-director' | 'hr-manager' | 'recruiter'          // HR
  | 'finance-director' | 'accountant' | 'analyst'       // Finance
  | 'legal-counsel' | 'compliance-officer'              // Legal
  | 'security-officer' | 'security-analyst'             // Security
  | 'verification-lead' | 'verification-engineer'       // Verification
  | 'project-manager' | 'scrum-master'                  // PMO
  | 'intern';

export type DepartmentName =
  | 'engineering' | 'product' | 'design' | 'marketing' | 'sales'
  | 'operations' | 'hr' | 'finance' | 'legal' | 'security'
  | 'verification' | 'pmo' | 'executive';

export interface EmployeeSkill {
  name: string;
  category: 'technical' | 'domain' | 'soft' | 'tool' | 'language';
  proficiency: 1 | 2 | 3 | 4 | 5;  // 1=Novice, 5=Expert
  verified: boolean;
  verifiedAt?: string;
  source: 'self-reported' | 'tested' | 'certified' | 'peer-reviewed' | 'github';
}

export interface WorkHistoryEntry {
  id: string;
  projectId: string;
  projectName: string;
  role: string;
  department: DepartmentName;
  startDate: string;
  endDate?: string;
  description: string;
  achievements: string[];
  technologies: string[];
  verified: boolean;
  verificationId?: string;
}

export interface Employee {
  id: string;                     // UUID v4
  name: string;                   // Stable identity
  email: string;                  // Internal company email
  role: EmployeeRole;
  department: DepartmentName;
  title: string;                  // Human-readable title
  skills: EmployeeSkill[];
  workHistory: WorkHistoryEntry[];
  hiredAt: string;
  status: 'active' | 'on-leave' | 'terminated' | 'probation';
  managerId?: string;             // Reports to
  directReports: string[];        // Employee IDs
  permissions: Permission[];
  performanceScore?: number;      // 0-100
  lastReviewAt?: string;
  metadata: Record<string, unknown>;
}

export interface EmployeeTemplate {
  role: EmployeeRole;
  department: DepartmentName;
  title: string;
  requiredSkills: Omit<EmployeeSkill, 'verified' | 'verifiedAt' | 'source'>[];
  preferredSkills: Omit<EmployeeSkill, 'verified' | 'verifiedAt' | 'source'>[];
  responsibilities: string[];
  reportsTo?: EmployeeRole;
  salaryBand?: { min: number; max: number; currency: string };
}

// ============================================
// Department Types
// ============================================

export interface Department {
  id: string;
  name: DepartmentName;
  displayName: string;
  description: string;
  headId?: string;                // Employee ID of department head
  members: string[];              // Employee IDs
  budget?: { allocated: number; spent: number; currency: string };
  kpis: DepartmentKPI[];
  createdAt: string;
  parentDepartmentId?: string;
  subDepartments: string[];
}

export interface DepartmentKPI {
  name: string;
  target: number;
  current: number;
  unit: string;
  frequency: 'daily' | 'weekly' | 'monthly' | 'quarterly';
}

// ============================================
// Project Types
// ============================================

export type ProjectStatus = 'planning' | 'active' | 'on-hold' | 'completed' | 'cancelled' | 'archived';
export type ProjectVisibility = 'private' | 'department' | 'company' | 'public';

export interface Project {
  id: string;
  name: string;
  description: string;
  status: ProjectStatus;
  visibility: ProjectVisibility;
  ownerId: string;                // Employee ID (project lead)
  departmentId: string;
  teamMembers: ProjectMember[];
  startDate: string;
  targetEndDate?: string;
  actualEndDate?: string;
  budget?: { allocated: number; spent: number; currency: string };
  tags: string[];
  repository?: string;
  documentation?: string;
  metadata: Record<string, unknown>;
}

export interface ProjectMember {
  employeeId: string;
  role: 'lead' | 'contributor' | 'reviewer' | 'stakeholder';
  joinedAt: string;
  allocationPercent: number;      // 0-100
}

export interface ProjectTemplate {
  id: string;
  name: string;
  description: string;
  department: DepartmentName;
  defaultTeam: Omit<ProjectMember, 'employeeId' | 'joinedAt'>[];
  milestones: ProjectMilestone[];
  requiredSkills: string[];
  estimatedDurationDays: number;
}

export interface ProjectMilestone {
  name: string;
  description: string;
  targetDate: string;
  deliverables: string[];
  dependencies: string[];         // Milestone names
}

// ============================================
// Verification Types
// ============================================

export type VerificationStatus = 'pending' | 'in-progress' | 'passed' | 'failed' | 'requires-changes' | 'escalated';
export type VerificationType = 'code-review' | 'security-audit' | 'adversarial-review' | 'architecture-review' | 'performance-review' | 'compliance-review' | 'performance-test' | 'integration-test' | 'acceptance-test';

export interface Verification {
  id: string;
  projectId: string;
  taskId?: string;
  type: VerificationType;
  status: VerificationStatus;
  assignedTo: string[];           // Verification engineer IDs
  requestedBy: string;            // Employee ID
  requestedAt: string;
  startedAt?: string;
  completedAt?: string;
  deadline: string;
  criteria: VerificationCriterion[];
  findings: VerificationFinding[];
  verdict?: 'approve' | 'reject' | 'conditional';
  notes: string;
}

export interface VerificationCriterion {
  id: string;
  description: string;
  severity: 'critical' | 'high' | 'medium' | 'low' | 'info';
  automated: boolean;
  passed?: boolean;
  evidence?: string;
}

export interface VerificationFinding {
  id: string;
  criterionId: string;
  severity: 'critical' | 'high' | 'medium' | 'low' | 'info';
  title: string;
  description: string;
  file?: string;
  line?: number;
  suggestion?: string;
  status: 'open' | 'fixed' | 'wont-fix' | 'false-positive';
  verifiedBy?: string;
  verifiedAt?: string;
}

// ============================================
// Permission Types
// ============================================

export type PermissionAction = 'read' | 'write' | 'execute' | 'delete' | 'admin' | 'verify' | 'hire' | 'fire' | 'budget' | 'configure';
export type PermissionResource = 'employee' | 'department' | 'project' | 'verification' | 'license' | 'billing' | 'config' | 'memory' | 'integration' | 'audit';

export interface Permission {
  resource: PermissionResource;
  actions: PermissionAction[];
  scope: 'own' | 'department' | 'company' | 'global';
  conditions?: Record<string, unknown>;
}

export interface Role {
  id: string;
  name: string;
  description: string;
  permissions: Permission[];
  inheritsFrom?: string[];
}

// ============================================
// Memory Types
// ============================================

export type MemoryType = 'fact' | 'decision' | 'process' | 'template' | 'knowledge' | 'meeting' | 'incident';

export interface MemoryEntry {
  id: string;
  type: MemoryType;
  title: string;
  content: string;
  tags: string[];
  authorId: string;
  departmentId?: string;
  projectId?: string;
  createdAt: string;
  updatedAt: string;
  version: number;
  previousVersionId?: string;
  accessLevel: 'private' | 'department' | 'company' | 'public';
  embeddings?: number[];          // For semantic search
  metadata?: {
    links?: Array<{ targetId: string; type: string }>;
    [key: string]: unknown;
  };
}

export interface MemoryQuery {
  query: string;
  filters?: {
    types?: MemoryType[];
    departments?: DepartmentName[];
    projects?: string[];
    authors?: string[];
    tags?: string[];
    dateRange?: { from: string; to: string };
  };
  limit: number;
  offset: number;
  semanticSearch: boolean;
}

// ============================================
// HR & Recruitment Types
// ============================================

export interface SkillGap {
  skill: string;
  category: EmployeeSkill['category'];
  requiredProficiency: number;
  currentMaxProficiency: number;
  affectedRoles: EmployeeRole[];
  priority: 'critical' | 'high' | 'medium' | 'low';
}

export interface RecruitmentCandidate {
  id: string;
  source: 'github' | 'linkedin' | 'referral' | 'application' | 'ai-generated';
  profileUrl?: string;
  name: string;
  email: string;
  skills: EmployeeSkill[];
  experience: WorkHistoryEntry[];
  matchedRole: EmployeeRole;
  matchScore: number;             // 0-100
  status: 'sourced' | 'screening' | 'interviewing' | 'offer' | 'hired' | 'rejected';
  notes: string;
  discoveredAt: string;
}

export interface TrainingRecommendation {
  employeeId: string;
  skill: string;
  currentProficiency: number;
  targetProficiency: number;
  recommendedResources: TrainingResource[];
  estimatedHours: number;
  priority: 'critical' | 'high' | 'medium' | 'low';
}

export interface TrainingResource {
  type: 'course' | 'certification' | 'book' | 'documentation' | 'mentor' | 'project';
  title: string;
  url?: string;
  provider?: string;
  cost?: number;
  durationHours: number;
}

export type AdvancedFeature =
  | 'hr-recruitment'
  | 'auto-hire'
  | 'github-candidate-discovery'
  | 'skill-gap-analysis'
  | 'training-recommendations'
  | 'org-chart-visualization'
  | 'project-templates'
  | 'project-isolation-modes'
  | 'memory-semantic-search'
  | 'memory-linking'
  | 'audit-realtime-streaming'
  | 'audit-compliance-reports'
  | 'permission-custom-roles'
  | 'permission-delegation'
  | 'department-budgets'
  | 'department-kpi-tracking'
  | 'multi-tenancy';

// ============================================
// Configuration Types
// ============================================

export interface BackendConfig {
  apiUrl: string;
  licenseUrl: string;
  portalUrl: string;
  timeoutMs: number;
  retryAttempts: number;
}

export interface PlatformConfig {
  name: 'claude-code' | 'codex';
  version: string;
  configPath: string;
}

export interface EmployeeConfig {
  autoHire: boolean;
  skillDiscovery: boolean;
  performanceTracking: boolean;
  workHistoryRetentionDays: number;
}

export interface DepartmentConfig {
  requiredDepartments: DepartmentName[];
  custom: string[];
}

export interface VerificationConfig {
  mandatory: boolean;
  adversarialReview: boolean;
  autoRejectOnFailure: boolean;
  timeoutMinutes: number;
}

export interface MemoryConfig {
  storagePath: string;
  maxSizeMb: number;
  encryption: boolean;
  syncIntervalMinutes: number;
}

export interface PermissionsConfig {
  defaultRole: 'viewer' | 'contributor' | 'admin';
  enforceRbac: boolean;
  auditLog: boolean;
}

export interface ProjectsConfig {
  isolationMode: 'strict' | 'shared' | 'hybrid';
  maxConcurrent: number;
  defaultTemplate: string;
}

export interface PlanFeatures {
  [plan: string]: LicenseFeatures;
}

export interface DemonGroupConfig {
  license: License;
  company: CompanyConfig;
  platform: PlatformConfig;
  backend: BackendConfig;
  employees: EmployeeConfig;
  departments: DepartmentConfig;
  verification: VerificationConfig;
  memory: MemoryConfig;
  permissions: PermissionsConfig;
  projects: ProjectsConfig;
  planFeatures: PlanFeatures;
}

// ============================================
// Event Types (for audit logging)
// ============================================

export interface AuditEvent {
  id: string;
  timestamp: string;
  actorId: string;                // Employee ID or 'system'
  actorType: 'employee' | 'system' | 'admin' | 'api';
  action: string;
  resourceType: string;
  resourceId: string;
  details: Record<string, unknown>;
  ipAddress?: string;
  userAgent?: string;
  result: 'success' | 'failure' | 'partial';
  errorMessage?: string;
}

// ============================================
// API Response Types
// ============================================

export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  error?: {
    code: string;
    message: string;
    details?: Record<string, unknown>;
  };
  meta?: {
    requestId: string;
    timestamp: string;
    version: string;
  };
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  pageSize: number;
  hasMore: boolean;
}