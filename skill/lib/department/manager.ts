/**
 * DEMON GROUP - Department Manager
 *
 * Manages departments, budgets, KPIs, and department-level operations.
 */

import * as fs from 'fs/promises';
import * as path from 'path';
import { fileURLToPath } from 'url';
import { v4 as uuidv4 } from 'uuid';
import type {
  Department,
  DepartmentName,
  DepartmentKPI,
  DepartmentConfig
} from '../types/index.js';
import { getConfig, getPlanLimit } from '../config/loader.js';
import { enforceDepartmentLimit, isDepartmentBudgetsEnabled, isDepartmentKpiEnabled } from '../licensing/enforcement.js';
import { getEmployeesByDepartment } from '../employee/registry.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const DEPARTMENT_DIR = path.join(process.cwd(), '.demon-group', 'departments');

let departmentCache: Map<DepartmentName, Department> = new Map();
let initialized = false;

const DEFAULT_DEPARTMENTS: Record<DepartmentName, Omit<Department, 'id' | 'createdAt' | 'members' | 'headId' | 'subDepartments'>> = {
  engineering: {
    name: 'engineering',
    displayName: 'Engineering',
    description: 'Software development, infrastructure, and technical operations',
    budget: { allocated: 0, spent: 0, currency: 'USD' },
    kpis: [
      { name: 'Deployment Frequency', target: 50, current: 0, unit: 'per month', frequency: 'monthly' },
      { name: 'Lead Time for Changes', target: 24, current: 0, unit: 'hours', frequency: 'weekly' },
      { name: 'Change Failure Rate', target: 5, current: 0, unit: '%', frequency: 'monthly' },
      { name: 'MTTR', target: 4, current: 0, unit: 'hours', frequency: 'monthly' },
      { name: 'Code Coverage', target: 80, current: 0, unit: '%', frequency: 'weekly' }
    ]
  },
  product: {
    name: 'product',
    displayName: 'Product',
    description: 'Product strategy, roadmap, and user experience',
    budget: { allocated: 0, spent: 0, currency: 'USD' },
    kpis: [
      { name: 'Feature Delivery Rate', target: 10, current: 0, unit: 'per quarter', frequency: 'quarterly' },
      { name: 'User Satisfaction (NPS)', target: 50, current: 0, unit: 'score', frequency: 'quarterly' },
      { name: 'Feature Adoption Rate', target: 60, current: 0, unit: '%', frequency: 'monthly' },
      { name: 'Time to Market', target: 30, current: 0, unit: 'days', frequency: 'monthly' }
    ]
  },
  design: {
    name: 'design',
    displayName: 'Design',
    description: 'User experience, interface design, and design systems',
    budget: { allocated: 0, spent: 0, currency: 'USD' },
    kpis: [
      { name: 'Design System Coverage', target: 90, current: 0, unit: '%', frequency: 'monthly' },
      { name: 'Usability Test Score', target: 85, current: 0, unit: 'score', frequency: 'quarterly' },
      { name: 'Design Review Turnaround', target: 48, current: 0, unit: 'hours', frequency: 'weekly' }
    ]
  },
  marketing: {
    name: 'marketing',
    displayName: 'Marketing',
    description: 'Brand, growth, content, and customer acquisition',
    budget: { allocated: 0, spent: 0, currency: 'USD' },
    kpis: [
      { name: 'MQLs Generated', target: 100, current: 0, unit: 'per month', frequency: 'monthly' },
      { name: 'CAC', target: 500, current: 0, unit: 'USD', frequency: 'monthly' },
      { name: 'Brand Awareness', target: 40, current: 0, unit: '%', frequency: 'quarterly' },
      { name: 'Content Publishing Rate', target: 8, current: 0, unit: 'per month', frequency: 'monthly' }
    ]
  },
  sales: {
    name: 'sales',
    displayName: 'Sales',
    description: 'Revenue generation, pipeline management, and customer relationships',
    budget: { allocated: 0, spent: 0, currency: 'USD' },
    kpis: [
      { name: 'ARR', target: 1000000, current: 0, unit: 'USD', frequency: 'quarterly' },
      { name: 'Pipeline Coverage', target: 3, current: 0, unit: 'ratio', frequency: 'monthly' },
      { name: 'Win Rate', target: 25, current: 0, unit: '%', frequency: 'monthly' },
      { name: 'Sales Cycle Length', target: 60, current: 0, unit: 'days', frequency: 'monthly' }
    ]
  },
  operations: {
    name: 'operations',
    displayName: 'Operations',
    description: 'Business operations, process optimization, and vendor management',
    budget: { allocated: 0, spent: 0, currency: 'USD' },
    kpis: [
      { name: 'Process Efficiency', target: 85, current: 0, unit: '%', frequency: 'monthly' },
      { name: 'Vendor SLA Compliance', target: 99, current: 0, unit: '%', frequency: 'monthly' },
      { name: 'Operational Cost Ratio', target: 15, current: 0, unit: '% of revenue', frequency: 'quarterly' }
    ]
  },
  hr: {
    name: 'hr',
    displayName: 'Human Resources',
    description: 'Recruitment, employee experience, compensation, and culture',
    budget: { allocated: 0, spent: 0, currency: 'USD' },
    kpis: [
      { name: 'Time to Fill', target: 30, current: 0, unit: 'days', frequency: 'monthly' },
      { name: 'Employee Retention', target: 90, current: 0, unit: '%', frequency: 'quarterly' },
      { name: 'eNPS', target: 50, current: 0, unit: 'score', frequency: 'quarterly' },
      { name: 'Training Completion Rate', target: 95, current: 0, unit: '%', frequency: 'quarterly' }
    ]
  },
  finance: {
    name: 'finance',
    displayName: 'Finance',
    description: 'Financial planning, accounting, compliance, and investor relations',
    budget: { allocated: 0, spent: 0, currency: 'USD' },
    kpis: [
      { name: 'Cash Runway', target: 18, current: 0, unit: 'months', frequency: 'monthly' },
      { name: 'Budget Variance', target: 5, current: 0, unit: '%', frequency: 'monthly' },
      { name: 'Invoice Processing Time', target: 5, current: 0, unit: 'days', frequency: 'monthly' },
      { name: 'Financial Close Time', target: 10, current: 0, unit: 'days', frequency: 'monthly' }
    ]
  },
  legal: {
    name: 'legal',
    displayName: 'Legal',
    description: 'Contracts, compliance, IP, and regulatory affairs',
    budget: { allocated: 0, spent: 0, currency: 'USD' },
    kpis: [
      { name: 'Contract Turnaround', target: 5, current: 0, unit: 'days', frequency: 'monthly' },
      { name: 'Compliance Score', target: 100, current: 0, unit: '%', frequency: 'quarterly' },
      { name: 'IP Filings', target: 4, current: 0, unit: 'per year', frequency: 'quarterly' }
    ]
  },
  security: {
    name: 'security',
    displayName: 'Security',
    description: 'Information security, privacy, and risk management',
    budget: { allocated: 0, spent: 0, currency: 'USD' },
    kpis: [
      { name: 'Vulnerability MTTR', target: 7, current: 0, unit: 'days', frequency: 'monthly' },
      { name: 'Security Training Completion', target: 100, current: 0, unit: '%', frequency: 'quarterly' },
      { name: 'Incident Count', target: 0, current: 0, unit: 'per quarter', frequency: 'quarterly' },
      { name: 'Compliance Audit Score', target: 95, current: 0, unit: '%', frequency: 'quarterly' }
    ]
  },
  verification: {
    name: 'verification',
    displayName: 'Verification',
    description: 'Independent quality assurance, adversarial review, and compliance verification',
    budget: { allocated: 0, spent: 0, currency: 'USD' },
    kpis: [
      { name: 'Review Coverage', target: 100, current: 0, unit: '%', frequency: 'monthly' },
      { name: 'Defect Detection Rate', target: 90, current: 0, unit: '%', frequency: 'monthly' },
      { name: 'Review Turnaround', target: 24, current: 0, unit: 'hours', frequency: 'weekly' },
      { name: 'False Positive Rate', target: 5, current: 0, unit: '%', frequency: 'monthly' }
    ]
  },
  pmo: {
    name: 'pmo',
    displayName: 'Project Management Office',
    description: 'Project governance, portfolio management, and delivery oversight',
    budget: { allocated: 0, spent: 0, currency: 'USD' },
    kpis: [
      { name: 'On-Time Delivery', target: 90, current: 0, unit: '%', frequency: 'monthly' },
      { name: 'Budget Adherence', target: 95, current: 0, unit: '%', frequency: 'monthly' },
      { name: 'Resource Utilization', target: 80, current: 0, unit: '%', frequency: 'weekly' },
      { name: 'Project Health Score', target: 85, current: 0, unit: 'score', frequency: 'weekly' }
    ]
  },
  executive: {
    name: 'executive',
    displayName: 'Executive',
    description: 'C-suite leadership and company-wide strategy',
    budget: { allocated: 0, spent: 0, currency: 'USD' },
    kpis: [
      { name: 'Revenue Growth', target: 20, current: 0, unit: '% YoY', frequency: 'quarterly' },
      { name: 'Strategic Initiative Completion', target: 80, current: 0, unit: '%', frequency: 'quarterly' },
      { name: 'Stakeholder Satisfaction', target: 90, current: 0, unit: '%', frequency: 'quarterly' }
    ]
  }
};

/**
 * Initialize department storage
 */
async function initializeStorage(): Promise<void> {
  await fs.mkdir(DEPARTMENT_DIR, { recursive: true });

  // Load all departments from disk
  const files = await fs.readdir(DEPARTMENT_DIR).catch(() => []);
  for (const file of files) {
    if (file.endsWith('.json')) {
      try {
        const content = await fs.readFile(path.join(DEPARTMENT_DIR, file), 'utf-8');
        const department = JSON.parse(content) as Department;
        departmentCache.set(department.name, department);
      } catch (error) {
        console.warn(`[DEMON GROUP] Failed to load department ${file}:`, (error as Error).message);
      }
    }
  }

  // Create missing default departments
  for (const [name, config] of Object.entries(DEFAULT_DEPARTMENTS)) {
    if (!departmentCache.has(name as DepartmentName)) {
      await createDefaultDepartment(name as DepartmentName);
    }
  }

  initialized = true;
}

/**
 * Create default department
 */
async function createDefaultDepartment(name: DepartmentName): Promise<Department> {
  const config = DEFAULT_DEPARTMENTS[name];
  const now = new Date().toISOString();

  const department: Department = {
    id: uuidv4(),
    ...config,
    createdAt: now,
    members: [],
    subDepartments: []
  };

  departmentCache.set(name, department);
  await saveDepartment(department);

  return department;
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
 * Save department to disk
 */
async function saveDepartment(department: Department): Promise<void> {
  await fs.mkdir(DEPARTMENT_DIR, { recursive: true });
  const filePath = path.join(DEPARTMENT_DIR, `${department.name}.json`);
  await fs.writeFile(filePath, JSON.stringify(department, null, 2), 'utf-8');
}

/**
 * Get department by name
 */
export async function getDepartment(name: DepartmentName): Promise<Department | null> {
  await ensureInitialized();
  return departmentCache.get(name) || null;
}

/**
 * Get all departments
 */
export async function getAllDepartments(): Promise<Department[]> {
  await ensureInitialized();
  return Array.from(departmentCache.values());
}

/**
 * Create or update department
 */
export async function upsertDepartment(department: Department): Promise<Department> {
  await ensureInitialized();

  // Check plan limit for new departments
  if (!departmentCache.has(department.name)) {
    const config = getConfig();
    enforceDepartmentLimit(departmentCache.size);
  }

  departmentCache.set(department.name, department);
  await saveDepartment(department);
  return department;
}

/**
 * Assign department head
 */
export async function assignDepartmentHead(
  departmentName: DepartmentName,
  employeeId: string
): Promise<Department | null> {
  await ensureInitialized();
  const department = departmentCache.get(departmentName);
  if (!department) return null;

  department.headId = employeeId;
  await saveDepartment(department);
  return department;
}

/**
 * Add member to department
 */
export async function addDepartmentMember(
  departmentName: DepartmentName,
  employeeId: string
): Promise<Department | null> {
  await ensureInitialized();
  const department = departmentCache.get(departmentName);
  if (!department) return null;

  if (!department.members.includes(employeeId)) {
    department.members.push(employeeId);
    await saveDepartment(department);
  }

  return department;
}

/**
 * Remove member from department
 */
export async function removeDepartmentMember(
  departmentName: DepartmentName,
  employeeId: string
): Promise<Department | null> {
  await ensureInitialized();
  const department = departmentCache.get(departmentName);
  if (!department) return null;

  department.members = department.members.filter(id => id !== employeeId);
  await saveDepartment(department);

  return department;
}

/**
 * Update department KPI
 */
export async function updateDepartmentKPI(
  departmentName: DepartmentName,
  kpiName: string,
  current: number
): Promise<Department | null> {
  if (!isDepartmentKpiEnabled()) {
    throw new Error('Department KPI tracking requires Pro plan or higher');
  }
  await ensureInitialized();
  const department = departmentCache.get(departmentName);
  if (!department) return null;

  const kpi = department.kpis.find(k => k.name === kpiName);
  if (kpi) {
    kpi.current = current;
    await saveDepartment(department);
  }

  return department;
}

/**
 * Update department budget
 */
export async function updateDepartmentBudget(
  departmentName: DepartmentName,
  allocated?: number,
  spent?: number
): Promise<Department | null> {
  if (!isDepartmentBudgetsEnabled()) {
    throw new Error('Department budgets require Pro plan or higher');
  }
  await ensureInitialized();
  const department = departmentCache.get(departmentName);
  if (!department || !department.budget) return null;

  if (allocated !== undefined) department.budget.allocated = allocated;
  if (spent !== undefined) department.budget.spent = spent;

  await saveDepartment(department);
  return department;
}

/**
 * Sync department members from employee registry
 */
export async function syncDepartmentMembers(): Promise<void> {
  await ensureInitialized();

  for (const deptName of Object.keys(DEFAULT_DEPARTMENTS) as DepartmentName[]) {
    const employees = await getEmployeesByDepartment(deptName);
    const department = departmentCache.get(deptName);

    if (department) {
      department.members = employees.map(e => e.id);
      if (department.headId && !employees.some(e => e.id === department.headId)) {
        delete department.headId;
      }
      await saveDepartment(department);
    }
  }
}

/**
 * Get department with populated members
 */
export async function getDepartmentWithMembers(name: DepartmentName): Promise<{
  department: Department;
  members: Array<{ id: string; name: string; role: string; title: string }>;
}> {
  await ensureInitialized();
  const department = departmentCache.get(name);
  if (!department) {
    throw new Error(`Department not found: ${name}`);
  }

  const { getEmployee } = await import('../employee/registry.js');
  const members = await Promise.all(
    department.members.map(async id => {
      const emp = await getEmployee(id);
      return emp ? { id: emp.id, name: emp.name, role: emp.role, title: emp.title } : null;
    })
  );

  return { department, members: members.filter(Boolean) as any };
}

/**
 * Check if department exists in plan
 */
export function isDepartmentAllowed(departmentName: DepartmentName): boolean {
  const config = getConfig();
  const allowedDepartments = [
    ...(config.departments.requiredDepartments || []),
    ...config.departments.custom
  ];
  return allowedDepartments.includes(departmentName);
}

/**
 * Get department count vs limit
 */
export async function getDepartmentCount(): Promise<{ current: number; limit: number }> {
  await ensureInitialized();
  const config = getConfig();
  const limit = getPlanLimit(config, 'maxDepartments');
  const current = departmentCache.size;
  return { current, limit };
}