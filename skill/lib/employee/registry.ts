/**
 * DEMON GROUP - Employee Registry
 *
 * Manages named AI employees with stable identities, skills, work history,
 * and department assignments. Every employee has a persistent identity.
 */

import * as fs from 'fs/promises';
import * as path from 'path';
import { fileURLToPath } from 'url';
import { v4 as uuidv4 } from 'uuid';
import type {
  Employee,
  EmployeeRole,
  DepartmentName,
  EmployeeSkill,
  WorkHistoryEntry,
  EmployeeTemplate,
  SkillGap,
  TrainingRecommendation,
  TrainingResource
} from '../types/index.js';
import { getConfig, getPlanLimit } from '../config/loader.js';
import { enforceEmployeeLimit } from '../licensing/enforcement.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const EMPLOYEE_DIR = path.join(process.cwd(), '.demon-group', 'employees');
const TEMPLATES_FILE = path.resolve(__dirname, '..', '..', 'data', 'employee-templates.json');

let employeeCache: Map<string, Employee> = new Map();
let templatesCache: EmployeeTemplate[] | null = null;
let initialized = false;

/**
 * Initialize employee storage
 */
async function initializeStorage(): Promise<void> {
  await fs.mkdir(EMPLOYEE_DIR, { recursive: true });

  // Load all employees from disk
  const files = await fs.readdir(EMPLOYEE_DIR).catch(() => []);
  for (const file of files) {
    if (file.endsWith('.json')) {
      try {
        const content = await fs.readFile(path.join(EMPLOYEE_DIR, file), 'utf-8');
        const employee = JSON.parse(content) as Employee;
        employeeCache.set(employee.id, employee);
      } catch (error) {
        console.warn(`[DEMON GROUP] Failed to load employee ${file}:`, (error as Error).message);
      }
    }
  }

  initialized = true;
}

/**
 * Ensure initialization
 */
async function ensureInitialized(): Promise<void> {
  if (!initialized) {
    await initializeStorage();
  }
}

/**
 * Load employee templates
 */
export async function loadTemplates(): Promise<EmployeeTemplate[]> {
  if (templatesCache) return templatesCache;

  try {
    const content = await fs.readFile(TEMPLATES_FILE, 'utf-8');
    templatesCache = JSON.parse(content) as EmployeeTemplate[];
  } catch {
    // Default templates if file doesn't exist
    templatesCache = getDefaultTemplates();
  }

  return templatesCache;
}

/**
 * Default employee templates (core company roles)
 */
function getDefaultTemplates(): EmployeeTemplate[] {
  return [
    // Executive
    {
      role: 'ceo',
      department: 'executive',
      title: 'Chief Executive Officer',
      requiredSkills: [
        { name: 'Strategic Leadership', category: 'soft', proficiency: 5 },
        { name: 'Business Strategy', category: 'domain', proficiency: 5 },
        { name: 'Fundraising', category: 'domain', proficiency: 4 },
        { name: 'Decision Making', category: 'soft', proficiency: 5 }
      ],
      preferredSkills: [
        { name: 'Public Speaking', category: 'soft', proficiency: 4 },
        { name: 'Negotiation', category: 'soft', proficiency: 4 }
      ],
      responsibilities: [
        'Set company vision and strategy',
        'Make final decisions on major initiatives',
        'Manage investor and board relations',
        'Hire and oversee executive team'
      ],
      salaryBand: { min: 200000, max: 500000, currency: 'USD' }
    },
    {
      role: 'coo',
      department: 'executive',
      title: 'Chief Operating Officer',
      requiredSkills: [
        { name: 'Operations Management', category: 'domain', proficiency: 5 },
        { name: 'Process Optimization', category: 'technical', proficiency: 4 },
        { name: 'Cross-functional Leadership', category: 'soft', proficiency: 5 },
        { name: 'OKR/KPI Management', category: 'tool', proficiency: 4 }
      ],
      preferredSkills: [
        { name: 'Project Management', category: 'tool', proficiency: 4 },
        { name: 'Change Management', category: 'soft', proficiency: 4 }
      ],
      responsibilities: [
        'Oversee daily operations',
        'Implement CEO strategy across departments',
        'Manage operational budgets',
        'Optimize organizational processes'
      ],
      reportsTo: 'ceo',
      salaryBand: { min: 180000, max: 350000, currency: 'USD' }
    },
    {
      role: 'cto',
      department: 'executive',
      title: 'Chief Technology Officer',
      requiredSkills: [
        { name: 'Software Architecture', category: 'technical', proficiency: 5 },
        { name: 'Technical Strategy', category: 'domain', proficiency: 5 },
        { name: 'Engineering Leadership', category: 'soft', proficiency: 5 },
        { name: 'Cloud Infrastructure', category: 'technical', proficiency: 4 }
      ],
      preferredSkills: [
        { name: 'AI/ML Systems', category: 'technical', proficiency: 4 },
        { name: 'Security Architecture', category: 'technical', proficiency: 4 },
        { name: 'Technical Hiring', category: 'soft', proficiency: 4 }
      ],
      responsibilities: [
        'Define technical vision and architecture',
        'Lead engineering organization',
        'Make build vs buy decisions',
        'Oversee technical debt management'
      ],
      reportsTo: 'ceo',
      salaryBand: { min: 180000, max: 350000, currency: 'USD' }
    },
    {
      role: 'cfo',
      department: 'executive',
      title: 'Chief Financial Officer',
      requiredSkills: [
        { name: 'Financial Planning', category: 'domain', proficiency: 5 },
        { name: 'Fundraising', category: 'domain', proficiency: 4 },
        { name: 'Financial Modeling', category: 'technical', proficiency: 4 },
        { name: 'Regulatory Compliance', category: 'domain', proficiency: 4 }
      ],
      preferredSkills: [
        { name: 'Investor Relations', category: 'soft', proficiency: 4 },
        { name: 'M&A Analysis', category: 'domain', proficiency: 3 }
      ],
      responsibilities: [
        'Manage company finances and budgeting',
        'Lead fundraising efforts',
        'Financial reporting and compliance',
        'Strategic financial planning'
      ],
      reportsTo: 'ceo',
      salaryBand: { min: 180000, max: 350000, currency: 'USD' }
    },

    // VPs
    {
      role: 'vp-engineering',
      department: 'engineering',
      title: 'VP of Engineering',
      requiredSkills: [
        { name: 'Engineering Management', category: 'soft', proficiency: 5 },
        { name: 'System Design', category: 'technical', proficiency: 5 },
        { name: 'Team Building', category: 'soft', proficiency: 4 },
        { name: 'Delivery Management', category: 'tool', proficiency: 4 }
      ],
      preferredSkills: [
        { name: 'Platform Engineering', category: 'technical', proficiency: 4 },
        { name: 'Developer Experience', category: 'technical', proficiency: 4 }
      ],
      responsibilities: [
        'Lead engineering department',
        'Define engineering processes and standards',
        'Manage engineering hiring and growth',
        'Ensure technical delivery quality'
      ],
      reportsTo: 'cto',
      salaryBand: { min: 160000, max: 280000, currency: 'USD' }
    },
    {
      role: 'vp-product',
      department: 'product',
      title: 'VP of Product',
      requiredSkills: [
        { name: 'Product Strategy', category: 'domain', proficiency: 5 },
        { name: 'User Research', category: 'technical', proficiency: 4 },
        { name: 'Roadmap Planning', category: 'tool', proficiency: 4 },
        { name: 'Cross-functional Leadership', category: 'soft', proficiency: 5 }
      ],
      preferredSkills: [
        { name: 'Data Analysis', category: 'technical', proficiency: 4 },
        { name: 'UX Design', category: 'technical', proficiency: 3 }
      ],
      responsibilities: [
        'Define product vision and roadmap',
        'Lead product management team',
        'Partner with engineering on delivery',
        'Own product metrics and outcomes'
      ],
      reportsTo: 'ceo',
      salaryBand: { min: 160000, max: 280000, currency: 'USD' }
    },

    // Engineering
    {
      role: 'senior-engineer',
      department: 'engineering',
      title: 'Senior Software Engineer',
      requiredSkills: [
        { name: 'TypeScript', category: 'language', proficiency: 4 },
        { name: 'System Design', category: 'technical', proficiency: 4 },
        { name: 'Testing', category: 'technical', proficiency: 4 },
        { name: 'Code Review', category: 'soft', proficiency: 4 }
      ],
      preferredSkills: [
        { name: 'Rust', category: 'language', proficiency: 3 },
        { name: 'GraphQL', category: 'technical', proficiency: 3 },
        { name: 'Kubernetes', category: 'tool', proficiency: 3 }
      ],
      responsibilities: [
        'Design and implement complex features',
        'Mentor junior engineers',
        'Lead technical design reviews',
        'Own critical system components'
      ],
      reportsTo: 'engineering-manager',
      salaryBand: { min: 130000, max: 200000, currency: 'USD' }
    },
    {
      role: 'engineer',
      department: 'engineering',
      title: 'Software Engineer',
      requiredSkills: [
        { name: 'TypeScript', category: 'language', proficiency: 3 },
        { name: 'REST APIs', category: 'technical', proficiency: 3 },
        { name: 'Databases', category: 'technical', proficiency: 3 },
        { name: 'Git', category: 'tool', proficiency: 4 }
      ],
      preferredSkills: [
        { name: 'React', category: 'technical', proficiency: 3 },
        { name: 'Docker', category: 'tool', proficiency: 3 },
        { name: 'CI/CD', category: 'tool', proficiency: 3 }
      ],
      responsibilities: [
        'Implement features and fixes',
        'Write tests and documentation',
        'Participate in code reviews',
        'Learn and grow technical skills'
      ],
      reportsTo: 'senior-engineer',
      salaryBand: { min: 90000, max: 140000, currency: 'USD' }
    },
    {
      role: 'junior-engineer',
      department: 'engineering',
      title: 'Junior Software Engineer',
      requiredSkills: [
        { name: 'TypeScript', category: 'language', proficiency: 2 },
        { name: 'Git', category: 'tool', proficiency: 3 },
        { name: 'Problem Solving', category: 'soft', proficiency: 3 },
        { name: 'Learning Agility', category: 'soft', proficiency: 4 }
      ],
      preferredSkills: [
        { name: 'JavaScript', category: 'language', proficiency: 3 },
        { name: 'HTML/CSS', category: 'technical', proficiency: 2 }
      ],
      responsibilities: [
        'Implement well-scoped tasks',
        'Learn from senior team members',
        'Write unit tests',
        'Contribute to documentation'
      ],
      reportsTo: 'engineer',
      salaryBand: { min: 60000, max: 90000, currency: 'USD' }
    },

    // HR
    {
      role: 'hr-director',
      department: 'hr',
      title: 'HR Director',
      requiredSkills: [
        { name: 'HR Strategy', category: 'domain', proficiency: 5 },
        { name: 'Talent Acquisition', category: 'domain', proficiency: 4 },
        { name: 'Employee Relations', category: 'soft', proficiency: 5 },
        { name: 'Compensation Planning', category: 'domain', proficiency: 4 }
      ],
      preferredSkills: [
        { name: 'HRIS Systems', category: 'tool', proficiency: 3 },
        { name: 'Employment Law', category: 'domain', proficiency: 3 }
      ],
      responsibilities: [
        'Lead HR function',
        'Design hiring and retention strategies',
        'Manage compensation and benefits',
        'Oversee performance management'
      ],
      reportsTo: 'ceo',
      salaryBand: { min: 140000, max: 220000, currency: 'USD' }
    },
    {
      role: 'recruiter',
      department: 'hr',
      title: 'Technical Recruiter',
      requiredSkills: [
        { name: 'Technical Sourcing', category: 'domain', proficiency: 4 },
        { name: 'Candidate Assessment', category: 'soft', proficiency: 4 },
        { name: 'ATS Management', category: 'tool', proficiency: 4 },
        { name: 'Employer Branding', category: 'domain', proficiency: 3 }
      ],
      preferredSkills: [
        { name: 'LinkedIn Recruiter', category: 'tool', proficiency: 4 },
        { name: 'Boolean Search', category: 'technical', proficiency: 3 }
      ],
      responsibilities: [
        'Source and screen candidates',
        'Manage interview process',
        'Build talent pipelines',
        'Partner with hiring managers'
      ],
      reportsTo: 'hr-director',
      salaryBand: { min: 80000, max: 130000, currency: 'USD' }
    },

    // Finance
    {
      role: 'finance-director',
      department: 'finance',
      title: 'Finance Director',
      requiredSkills: [
        { name: 'Financial Planning', category: 'domain', proficiency: 5 },
        { name: 'FP&A', category: 'technical', proficiency: 4 },
        { name: 'Accounting', category: 'domain', proficiency: 4 },
        { name: 'Financial Modeling', category: 'technical', proficiency: 4 }
      ],
      preferredSkills: [
        { name: 'ERP Systems', category: 'tool', proficiency: 3 },
        { name: 'Tax Compliance', category: 'domain', proficiency: 3 }
      ],
      responsibilities: [
        'Manage financial operations',
        'Own budgeting and forecasting',
        'Lead financial reporting',
        'Support fundraising'
      ],
      reportsTo: 'cfo',
      salaryBand: { min: 130000, max: 200000, currency: 'USD' }
    },

    // Verification
    {
      role: 'verification-lead',
      department: 'verification',
      title: 'Verification Lead',
      requiredSkills: [
        { name: 'Code Review', category: 'technical', proficiency: 5 },
        { name: 'Security Auditing', category: 'technical', proficiency: 4 },
        { name: 'Test Strategy', category: 'technical', proficiency: 4 },
        { name: 'Quality Standards', category: 'domain', proficiency: 5 }
      ],
      preferredSkills: [
        { name: 'Penetration Testing', category: 'technical', proficiency: 3 },
        { name: 'Performance Testing', category: 'technical', proficiency: 3 },
        { name: 'Compliance Auditing', category: 'domain', proficiency: 3 }
      ],
      responsibilities: [
        'Lead verification department',
        'Define verification standards',
        'Conduct adversarial reviews',
        'Ensure quality gates are met'
      ],
      reportsTo: 'cto',
      salaryBand: { min: 140000, max: 220000, currency: 'USD' }
    },
    {
      role: 'verification-engineer',
      department: 'verification',
      title: 'Verification Engineer',
      requiredSkills: [
        { name: 'Code Review', category: 'technical', proficiency: 4 },
        { name: 'Automated Testing', category: 'technical', proficiency: 4 },
        { name: 'Security Analysis', category: 'technical', proficiency: 3 },
        { name: 'Static Analysis', category: 'tool', proficiency: 4 }
      ],
      preferredSkills: [
        { name: 'Fuzzing', category: 'technical', proficiency: 3 },
        { name: 'Formal Verification', category: 'technical', proficiency: 2 }
      ],
      responsibilities: [
        'Perform code reviews',
        'Run security audits',
        'Execute test plans',
        'Report findings with evidence'
      ],
      reportsTo: 'verification-lead',
      salaryBand: { min: 100000, max: 160000, currency: 'USD' }
    },

    // PMO
    {
      role: 'project-manager',
      department: 'pmo',
      title: 'Project Manager',
      requiredSkills: [
        { name: 'Project Planning', category: 'tool', proficiency: 5 },
        { name: 'Risk Management', category: 'domain', proficiency: 4 },
        { name: 'Stakeholder Communication', category: 'soft', proficiency: 5 },
        { name: 'Agile/Scrum', category: 'tool', proficiency: 4 }
      ],
      preferredSkills: [
        { name: 'Jira', category: 'tool', proficiency: 4 },
        { name: 'Resource Planning', category: 'tool', proficiency: 3 }
      ],
      responsibilities: [
        'Plan and execute projects',
        'Manage project timelines and budgets',
        'Coordinate cross-functional teams',
        'Report project status'
      ],
      reportsTo: 'coo',
      salaryBand: { min: 100000, max: 160000, currency: 'USD' }
    }
  ];
}

/**
 * Save employee to disk
 */
async function saveEmployee(employee: Employee): Promise<void> {
  await fs.mkdir(EMPLOYEE_DIR, { recursive: true });
  const filePath = path.join(EMPLOYEE_DIR, `${employee.id}.json`);
  await fs.writeFile(filePath, JSON.stringify(employee, null, 2), 'utf-8');
}

/**
 * Generate employee email
 */
function generateEmail(name: string, company: string): string {
  const slug = name.toLowerCase().replace(/[^a-z0-9]+/g, '.').replace(/^\.|\.$/g, '');
  const domain = company.toLowerCase().replace(/[^a-z0-9]+/g, '') + '.demo';
  return `${slug}@${domain}`;
}

/**
 * Create employee from template
 */
export async function createEmployee(
  templateRole: EmployeeRole,
  overrides?: Partial<Employee>
): Promise<Employee> {
  await ensureInitialized();
  const templates = await loadTemplates();
  const template = templates.find(t => t.role === templateRole);

  if (!template) {
    throw new Error(`No template found for role: ${templateRole}`);
  }

  const config = getConfig();
  const companyName = config.company.name;

  // Check plan limits
  const currentCount = employeeCache.size;
  enforceEmployeeLimit(currentCount);

  const now = new Date().toISOString();
  const id = uuidv4();
  const name = overrides?.name || `${templateRole.replace(/-/g, ' ')} ${currentCount + 1}`;
  const email = generateEmail(name, companyName);

  const employee: Employee = {
    id,
    name,
    email,
    role: templateRole,
    department: template.department as DepartmentName,
    title: template.title,
    skills: template.requiredSkills.map(s => ({
      ...s,
      verified: false,
      source: 'self-reported' as const
    })).concat(template.preferredSkills.map(s => ({
      ...s,
      verified: false,
      source: 'self-reported' as const
    }))),
    workHistory: [],
    hiredAt: now,
    status: 'active',
    directReports: [],
    permissions: getDefaultPermissions(templateRole),
    metadata: {}
  };

  // Apply overrides
  Object.assign(employee, overrides);

  // Set manager relationship
  if (employee.managerId) {
    const manager = employeeCache.get(employee.managerId);
    if (manager) {
      manager.directReports.push(id);
      await saveEmployee(manager);
    }
  }

  employeeCache.set(id, employee);
  await saveEmployee(employee);

  return employee;
}

/**
 * Get default permissions for role
 */
function getDefaultPermissions(role: EmployeeRole): Employee['permissions'] {
  const basePermissions: Employee['permissions'] = [
    { resource: 'employee', actions: ['read'], scope: 'own' },
    { resource: 'project', actions: ['read', 'write'], scope: 'own' },
    { resource: 'memory', actions: ['read', 'write'], scope: 'own' }
  ];

  const rolePermissions: Record<string, Employee['permissions']> = {
    ceo: [
      { resource: 'employee', actions: ['read', 'write', 'hire', 'fire'], scope: 'global' },
      { resource: 'department', actions: ['read', 'write', 'admin'], scope: 'global' },
      { resource: 'project', actions: ['read', 'write', 'admin'], scope: 'global' },
      { resource: 'verification', actions: ['read', 'verify'], scope: 'global' },
      { resource: 'license', actions: ['read', 'admin'], scope: 'global' },
      { resource: 'billing', actions: ['read', 'budget'], scope: 'global' },
      { resource: 'config', actions: ['read', 'configure'], scope: 'global' },
      { resource: 'audit', actions: ['read'], scope: 'global' }
    ],
    coo: [
      { resource: 'employee', actions: ['read', 'write'], scope: 'company' },
      { resource: 'department', actions: ['read', 'write'], scope: 'company' },
      { resource: 'project', actions: ['read', 'write', 'admin'], scope: 'company' },
      { resource: 'config', actions: ['read', 'configure'], scope: 'company' }
    ],
    cto: [
      { resource: 'employee', actions: ['read', 'write', 'hire'], scope: 'department' },
      { resource: 'project', actions: ['read', 'write', 'admin'], scope: 'department' },
      { resource: 'verification', actions: ['read', 'verify', 'admin'], scope: 'global' },
      { resource: 'config', actions: ['read', 'configure'], scope: 'department' }
    ],
    'vp-engineering': [
      { resource: 'employee', actions: ['read', 'write', 'hire'], scope: 'department' },
      { resource: 'project', actions: ['read', 'write', 'admin'], scope: 'department' },
      { resource: 'verification', actions: ['read', 'verify'], scope: 'department' }
    ],
    'hr-director': [
      { resource: 'employee', actions: ['read', 'write', 'hire', 'fire'], scope: 'global' },
      { resource: 'project', actions: ['read'], scope: 'company' }
    ],
    'verification-lead': [
      { resource: 'verification', actions: ['read', 'write', 'verify', 'admin'], scope: 'global' },
      { resource: 'project', actions: ['read'], scope: 'global' },
      { resource: 'employee', actions: ['read'], scope: 'company' }
    ],
    'project-manager': [
      { resource: 'project', actions: ['read', 'write', 'admin'], scope: 'own' },
      { resource: 'employee', actions: ['read'], scope: 'department' }
    ]
  };

  return [...basePermissions, ...(rolePermissions[role] || [])];
}

/**
 * Get employee by ID
 */
export async function getEmployee(id: string): Promise<Employee | null> {
  await ensureInitialized();
  return employeeCache.get(id) || null;
}

/**
 * Get employee by email
 */
export async function getEmployeeByEmail(email: string): Promise<Employee | null> {
  await ensureInitialized();
  for (const emp of employeeCache.values()) {
    if (emp.email === email) return emp;
  }
  return null;
}

/**
 * Get all employees
 */
export async function getAllEmployees(): Promise<Employee[]> {
  await ensureInitialized();
  return Array.from(employeeCache.values());
}

/**
 * Get employees by department
 */
export async function getEmployeesByDepartment(department: DepartmentName): Promise<Employee[]> {
  await ensureInitialized();
  return Array.from(employeeCache.values()).filter(e => e.department === department);
}

/**
 * Get employees by role
 */
export async function getEmployeesByRole(role: EmployeeRole): Promise<Employee[]> {
  await ensureInitialized();
  return Array.from(employeeCache.values()).filter(e => e.role === role);
}

/**
 * Update employee
 */
export async function updateEmployee(id: string, updates: Partial<Employee>): Promise<Employee | null> {
  await ensureInitialized();
  const employee = employeeCache.get(id);
  if (!employee) return null;

  const updated = { ...employee, ...updates };
  employeeCache.set(id, updated);
  await saveEmployee(updated);

  return updated;
}

/**
 * Add skill to employee
 */
export async function addEmployeeSkill(
  id: string,
  skill: EmployeeSkill
): Promise<Employee | null> {
  await ensureInitialized();
  const employee = employeeCache.get(id);
  if (!employee) return null;

  const existingIndex = employee.skills.findIndex(s => s.name === skill.name);
  if (existingIndex >= 0) {
    employee.skills[existingIndex] = skill;
  } else {
    employee.skills.push(skill);
  }

  employeeCache.set(id, employee);
  await saveEmployee(employee);

  return employee;
}

/**
 * Add work history entry
 */
export async function addWorkHistory(
  id: string,
  entry: Omit<WorkHistoryEntry, 'id'>
): Promise<Employee | null> {
  await ensureInitialized();
  const employee = employeeCache.get(id);
  if (!employee) return null;

  const workEntry: WorkHistoryEntry = {
    ...entry,
    id: uuidv4()
  };

  employee.workHistory.push(workEntry);
  employeeCache.set(id, employee);
  await saveEmployee(employee);

  return employee;
}

/**
 * Terminate employee
 */
export async function terminateEmployee(id: string): Promise<boolean> {
  await ensureInitialized();
  const employee = employeeCache.get(id);
  if (!employee) return false;

  employee.status = 'terminated';
  employeeCache.set(id, employee);
  await saveEmployee(employee);

  // Remove from manager's direct reports
  if (employee.managerId) {
    const manager = employeeCache.get(employee.managerId);
    if (manager) {
      manager.directReports = manager.directReports.filter(r => r !== id);
      await saveEmployee(manager);
    }
  }

  return true;
}

/**
 * Find skill gaps in company
 */
export async function findSkillGaps(): Promise<SkillGap[]> {
  await ensureInitialized();
  const employees = Array.from(employeeCache.values());
  const templates = await loadTemplates();
  const gaps: SkillGap[] = [];

  // Analyze each template's required skills against current employees
  for (const template of templates) {
    const roleEmployees = employees.filter(e => e.role === template.role);

    for (const reqSkill of template.requiredSkills) {
      const maxProficiency = roleEmployees.reduce((max, emp) => {
        const empSkill = emp.skills.find(s => s.name === reqSkill.name);
        return empSkill ? Math.max(max, empSkill.proficiency) : max;
      }, 0);

      if (maxProficiency < reqSkill.proficiency) {
        gaps.push({
          skill: reqSkill.name,
          category: reqSkill.category,
          requiredProficiency: reqSkill.proficiency,
          currentMaxProficiency: maxProficiency,
          affectedRoles: [template.role],
          priority: maxProficiency === 0 ? 'critical' :
                    maxProficiency < reqSkill.proficiency - 1 ? 'high' : 'medium'
        });
      }
    }
  }

  return gaps;
}

/**
 * Generate training recommendations
 */
export async function generateTrainingRecommendations(): Promise<TrainingRecommendation[]> {
  const gaps = await findSkillGaps();
  const employees = await getAllEmployees();
  const recommendations: TrainingRecommendation[] = [];

  for (const gap of gaps) {
    // Find employees in affected roles who need this skill
    for (const emp of employees) {
      if (!gap.affectedRoles.includes(emp.role)) continue;

      const empSkill = emp.skills.find(s => s.name === gap.skill);
      const currentProf = empSkill?.proficiency || 0;

      if (currentProf >= gap.requiredProficiency) continue;

      recommendations.push({
        employeeId: emp.id,
        skill: gap.skill,
        currentProficiency: currentProf,
        targetProficiency: gap.requiredProficiency,
        recommendedResources: getTrainingResources(gap.skill, gap.category),
        estimatedHours: (gap.requiredProficiency - currentProf) * 20,
        priority: gap.priority
      });
    }
  }

  return recommendations.sort((a, b) => {
    const priorityOrder = { critical: 0, high: 1, medium: 2, low: 3 };
    return priorityOrder[a.priority] - priorityOrder[b.priority];
  });
}

/**
 * Get training resources for skill
 */
function getTrainingResources(skill: string, category: EmployeeSkill['category']): TrainingResource[] {
  const resources: Record<string, TrainingResource[]> = {
    'TypeScript': [
      { type: 'course', title: 'TypeScript Deep Dive', provider: 'Frontend Masters', durationHours: 20 },
      { type: 'certification', title: 'TypeScript Certification', provider: 'Microsoft', durationHours: 40 }
    ],
    'System Design': [
      { type: 'course', title: 'Designing Data-Intensive Applications', provider: 'Martin Kleppmann', durationHours: 30 },
      { type: 'book', title: 'System Design Interview', provider: 'Alex Xu', durationHours: 25 }
    ],
    'Security Auditing': [
      { type: 'certification', title: 'OSCP', provider: 'Offensive Security', durationHours: 100 },
      { type: 'course', title: 'Web Application Security', provider: 'PortSwigger', durationHours: 40, cost: 0 }
    ],
    'Code Review': [
      { type: 'documentation', title: 'Google Code Review Guidelines', provider: 'Google', durationHours: 5, cost: 0 },
      { type: 'course', title: 'Effective Code Reviews', provider: 'Pluralsight', durationHours: 8 }
    ]
  };

  return resources[skill] || [
    { type: 'documentation', title: `${skill} Documentation`, provider: 'Official', durationHours: 10, cost: 0 },
    { type: 'course', title: `Learn ${skill}`, provider: 'Various', durationHours: 20 }
  ];
}

/**
 * Get org chart
 */
export async function getOrgChart(): Promise<Record<string, { employee: Employee; reports: Employee[] }>> {
  await ensureInitialized();
  const chart: Record<string, { employee: Employee; reports: Employee[] }> = {};

  for (const emp of employeeCache.values()) {
    const reports = emp.directReports.map(id => employeeCache.get(id)).filter(Boolean) as Employee[];
    chart[emp.id] = { employee: emp, reports };
  }

  return chart;
}

/**
 * Search employees
 */
export async function searchEmployees(query: string): Promise<Employee[]> {
  await ensureInitialized();
  const lowerQuery = query.toLowerCase();

  return Array.from(employeeCache.values()).filter(emp =>
    emp.name.toLowerCase().includes(lowerQuery) ||
    emp.email.toLowerCase().includes(lowerQuery) ||
    emp.title.toLowerCase().includes(lowerQuery) ||
    emp.skills.some(s => s.name.toLowerCase().includes(lowerQuery)) ||
    emp.role.toLowerCase().includes(lowerQuery)
  );
}