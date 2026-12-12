/**
 * DEMON GROUP - Project Manager
 *
 * Manages projects, milestones, team assignments, and project templates.
 * Supports strict isolation between customer projects.
 */

import * as fs from 'fs/promises';
import * as path from 'path';
import { fileURLToPath } from 'url';
import { v4 as uuidv4 } from 'uuid';
import type {
  Project,
  ProjectStatus,
  ProjectVisibility,
  ProjectMember,
  ProjectTemplate,
  ProjectMilestone,
  DepartmentName,
  ProjectsConfig
} from '../types/index.js';
import { getConfig, getPlanLimit } from '../config/loader.js';
import { enforceProjectLimit, areProjectTemplatesEnabled, isProjectIsolationEnabled } from '../licensing/enforcement.js';
import { getEmployee, getEmployeesByRole } from '../employee/registry.js';
import { getDepartment } from '../department/manager.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const PROJECT_DIR = path.join(process.cwd(), '.demon-group', 'projects');
const TEMPLATES_FILE = path.resolve(__dirname, '..', '..', 'data', 'project-templates.json');

let projectCache: Map<string, Project> = new Map();
let templatesCache: ProjectTemplate[] | null = null;
let initialized = false;

/**
 * Initialize project storage
 */
async function initializeStorage(): Promise<void> {
  await fs.mkdir(PROJECT_DIR, { recursive: true });

  const files = await fs.readdir(PROJECT_DIR).catch(() => []);
  for (const file of files) {
    if (file.endsWith('.json')) {
      try {
        const content = await fs.readFile(path.join(PROJECT_DIR, file), 'utf-8');
        const project = JSON.parse(content) as Project;
        projectCache.set(project.id, project);
      } catch (error) {
        console.warn(`[DEMON GROUP] Failed to load project ${file}:`, (error as Error).message);
      }
    }
  }

  initialized = true;
}

async function ensureInitialized(): Promise<void> {
  if (!initialized) {
    await initializeStorage();
  }
}

async function loadTemplates(): Promise<ProjectTemplate[]> {
  if (templatesCache) return templatesCache;

  try {
    const content = await fs.readFile(TEMPLATES_FILE, 'utf-8');
    templatesCache = JSON.parse(content) as ProjectTemplate[];
  } catch {
    templatesCache = getDefaultTemplates();
  }

  return templatesCache;
}

function getDefaultTemplates(): ProjectTemplate[] {
  return [
    {
      id: 'standard',
      name: 'Standard Project',
      description: 'General-purpose project template with standard milestones',
      department: 'engineering',
      defaultTeam: [
        { role: 'lead', allocationPercent: 100 },
        { role: 'contributor', allocationPercent: 100 },
        { role: 'contributor', allocationPercent: 50 },
        { role: 'reviewer', allocationPercent: 25 }
      ],
      milestones: [
        {
          name: 'Planning & Design',
          description: 'Requirements gathering, technical design, and task breakdown',
          targetDate: '',
          deliverables: ['Requirements doc', 'Technical design', 'Task breakdown'],
          dependencies: []
        },
        {
          name: 'Implementation',
          description: 'Core development work',
          targetDate: '',
          deliverables: ['Working feature', 'Unit tests', 'Documentation'],
          dependencies: ['Planning & Design']
        },
        {
          name: 'Testing & Review',
          description: 'Integration testing, code review, and verification',
          targetDate: '',
          deliverables: ['Test results', 'Code review approval', 'Verification sign-off'],
          dependencies: ['Implementation']
        },
        {
          name: 'Deployment & Launch',
          description: 'Production deployment and go-live',
          targetDate: '',
          deliverables: ['Deployed to production', 'Launch checklist', 'Monitoring setup'],
          dependencies: ['Testing & Review']
        }
      ],
      requiredSkills: ['TypeScript', 'System Design', 'Testing'],
      estimatedDurationDays: 30
    },
    {
      id: 'feature',
      name: 'Feature Development',
      description: 'New feature development with full lifecycle',
      department: 'engineering',
      defaultTeam: [
        { role: 'lead', allocationPercent: 100 },
        { role: 'contributor', allocationPercent: 100 },
        { role: 'reviewer', allocationPercent: 25 }
      ],
      milestones: [
        {
          name: 'Design',
          description: 'Feature specification and technical design',
          targetDate: '',
          deliverables: ['Feature spec', 'API design', 'UI mockups'],
          dependencies: []
        },
        {
          name: 'Development',
          description: 'Implementation with tests',
          targetDate: '',
          deliverables: ['Feature code', 'Unit tests', 'Integration tests'],
          dependencies: ['Design']
        },
        {
          name: 'Review & Verify',
          description: 'Code review and adversarial verification',
          targetDate: '',
          deliverables: ['Code review', 'Verification report'],
          dependencies: ['Development']
        },
        {
          name: 'Release',
          description: 'Staging deployment and production release',
          targetDate: '',
          deliverables: ['Staging verified', 'Production deployed', 'Rollback plan'],
          dependencies: ['Review & Verify']
        }
      ],
      requiredSkills: ['TypeScript', 'Testing', 'Code Review'],
      estimatedDurationDays: 14
    },
    {
      id: 'bugfix',
      name: 'Bug Fix',
      description: 'Rapid bug investigation and fix',
      department: 'engineering',
      defaultTeam: [
        { role: 'lead', allocationPercent: 50 },
        { role: 'contributor', allocationPercent: 100 }
      ],
      milestones: [
        {
          name: 'Investigation',
          description: 'Reproduce, diagnose, and root cause analysis',
          targetDate: '',
          deliverables: ['Root cause analysis', 'Reproduction steps'],
          dependencies: []
        },
        {
          name: 'Fix & Test',
          description: 'Implement fix with regression tests',
          targetDate: '',
          deliverables: ['Fix commit', 'Regression tests'],
          dependencies: ['Investigation']
        },
        {
          name: 'Verify & Deploy',
          description: 'Verification review and deployment',
          targetDate: '',
          deliverables: ['Verification sign-off', 'Deployed fix'],
          dependencies: ['Fix & Test']
        }
      ],
      requiredSkills: ['Debugging', 'Testing'],
      estimatedDurationDays: 3
    },
    {
      id: 'security-audit',
      name: 'Security Audit',
      description: 'Comprehensive security assessment',
      department: 'security',
      defaultTeam: [
        { role: 'lead', allocationPercent: 100 },
        { role: 'contributor', allocationPercent: 100 },
        { role: 'reviewer', allocationPercent: 50 }
      ],
      milestones: [
        {
          name: 'Scope & Recon',
          description: 'Define scope and initial reconnaissance',
          targetDate: '',
          deliverables: ['Scope document', 'Asset inventory'],
          dependencies: []
        },
        {
          name: 'Testing',
          description: 'Automated and manual security testing',
          targetDate: '',
          deliverables: ['Vulnerability findings', 'Exploit evidence'],
          dependencies: ['Scope & Recon']
        },
        {
          name: 'Analysis',
          description: 'Risk assessment and impact analysis',
          targetDate: '',
          deliverables: ['Risk ratings', 'Remediation priorities'],
          dependencies: ['Testing']
        },
        {
          name: 'Reporting',
          description: 'Final report and remediation tracking',
          targetDate: '',
          deliverables: ['Audit report', 'Remediation plan'],
          dependencies: ['Analysis']
        }
      ],
      requiredSkills: ['Security Auditing', 'Penetration Testing', 'Risk Assessment'],
      estimatedDurationDays: 21
    },
    {
      id: 'product-launch',
      name: 'Product Launch',
      description: 'Cross-functional product launch coordination',
      department: 'product',
      defaultTeam: [
        { role: 'lead', allocationPercent: 100 },
        { role: 'contributor', allocationPercent: 100 },
        { role: 'contributor', allocationPercent: 50 },
        { role: 'stakeholder', allocationPercent: 25 }
      ],
      milestones: [
        {
          name: 'Launch Planning',
          description: 'Define launch goals, timeline, and responsibilities',
          targetDate: '',
          deliverables: ['Launch plan', 'Go-to-market strategy', 'RACI matrix'],
          dependencies: []
        },
        {
          name: 'Pre-Launch',
          description: 'Beta testing, marketing prep, sales enablement',
          targetDate: '',
          deliverables: ['Beta feedback', 'Marketing assets', 'Sales playbook'],
          dependencies: ['Launch Planning']
        },
        {
          name: 'Launch',
          description: 'Public release and monitoring',
          targetDate: '',
          deliverables: ['Public release', 'Launch metrics', 'Incident response'],
          dependencies: ['Pre-Launch']
        },
        {
          name: 'Post-Launch',
          description: 'Retrospective and optimization',
          targetDate: '',
          deliverables: ['Launch retrospective', 'Optimization plan'],
          dependencies: ['Launch']
        }
      ],
      requiredSkills: ['Product Strategy', 'Project Planning', 'Stakeholder Communication'],
      estimatedDurationDays: 60
    }
  ];
}

async function saveProject(project: Project): Promise<void> {
  await fs.mkdir(PROJECT_DIR, { recursive: true });
  const filePath = path.join(PROJECT_DIR, `${project.id}.json`);
  await fs.writeFile(filePath, JSON.stringify(project, null, 2), 'utf-8');
}

export async function createProject(
  name: string,
  description: string,
  departmentId: DepartmentName,
  ownerId: string,
  options?: {
    visibility?: ProjectVisibility;
    targetEndDate?: string;
    budget?: { allocated: number; currency: string };
    tags?: string[];
    templateId?: string;
  }
): Promise<Project> {
  await ensureInitialized();

  const config = getConfig();
  const currentCount = Array.from(projectCache.values()).filter(p => p.status !== 'archived').length;
  enforceProjectLimit(currentCount);

  // Validate department
  const department = await getDepartment(departmentId);
  if (!department) {
    throw new Error(`Department not found: ${departmentId}`);
  }

  // Validate owner
  const owner = await getEmployee(ownerId);
  if (!owner) {
    throw new Error(`Owner not found: ${ownerId}`);
  }

  // Check isolation mode (feature gated)
  if (config.projects.isolationMode === 'strict') {
    if (!isProjectIsolationEnabled()) {
      throw new Error('Strict isolation mode requires Pro plan or higher');
    }
    // In strict mode, verify owner belongs to department
    if (owner.department !== departmentId && !['ceo', 'coo', 'cto'].includes(owner.role)) {
      throw new Error('Strict isolation: owner must belong to project department');
    }
  }

  // Check template usage (feature gated)
  if (options?.templateId || config.projects.defaultTemplate) {
    if (!areProjectTemplatesEnabled()) {
      throw new Error('Project templates require Starter plan or higher');
    }
  }

  const now = new Date().toISOString();
  const id = uuidv4();

  // Apply template if specified
  let template: ProjectTemplate | undefined;
  if (options?.templateId) {
    const templates = await loadTemplates();
    template = templates.find(t => t.id === options.templateId);
  } else if (areProjectTemplatesEnabled()) {
    const templates = await loadTemplates();
    template = templates.find(t => t.id === config.projects.defaultTemplate);
  }

  const project: Project = {
    id,
    name,
    description,
    status: 'planning',
    visibility: options?.visibility || 'department',
    ownerId,
    departmentId,
    teamMembers: [],
    startDate: now,
    tags: options?.tags || [],
    metadata: {}
  };
  if (options?.targetEndDate) project.targetEndDate = options.targetEndDate;
  if (options?.budget) project.budget = { ...options.budget, spent: 0 };

  // Add owner as lead
  project.teamMembers.push({
    employeeId: ownerId,
    role: 'lead',
    joinedAt: now,
    allocationPercent: 100
  });

  // Apply template defaults
  if (template) {
    // Add default team members (placeholders - need actual employee IDs)
    for (const member of template.defaultTeam) {
      if (member.role !== 'lead') { // Lead already added
        project.teamMembers.push({
          employeeId: '', // Will be filled during staffing
          role: member.role,
          joinedAt: now,
          allocationPercent: member.allocationPercent
        });
      }
    }
    project.metadata.templateId = template.id;
    project.metadata.templateName = template.name;
  }

  projectCache.set(id, project);
  await saveProject(project);

  return project;
}

export async function getProject(id: string): Promise<Project | null> {
  await ensureInitialized();
  return projectCache.get(id) || null;
}

export async function getAllProjects(filters?: {
  status?: ProjectStatus;
  departmentId?: DepartmentName;
  ownerId?: string;
  visibility?: ProjectVisibility;
}): Promise<Project[]> {
  await ensureInitialized();
  let projects = Array.from(projectCache.values());

  if (filters) {
    if (filters.status) {
      projects = projects.filter(p => p.status === filters.status);
    }
    if (filters.departmentId) {
      projects = projects.filter(p => p.departmentId === filters.departmentId);
    }
    if (filters.ownerId) {
      projects = projects.filter(p => p.ownerId === filters.ownerId);
    }
    if (filters.visibility) {
      projects = projects.filter(p => p.visibility === filters.visibility);
    }
  }

  return projects;
}

export async function updateProject(
  id: string,
  updates: Partial<Project>
): Promise<Project | null> {
  await ensureInitialized();
  const project = projectCache.get(id);
  if (!project) return null;

  const updated = { ...project, ...updates };
  projectCache.set(id, updated);
  await saveProject(updated);

  return updated;
}

export async function addProjectMember(
  projectId: string,
  member: Omit<ProjectMember, 'joinedAt'>
): Promise<Project | null> {
  await ensureInitialized();
  const project = projectCache.get(projectId);
  if (!project) return null;

  // Validate employee exists
  const employee = await getEmployee(member.employeeId);
  if (!employee) {
    throw new Error(`Employee not found: ${member.employeeId}`);
  }

  // Check if already a member
  const existingIndex = project.teamMembers.findIndex(m => m.employeeId === member.employeeId);
  if (existingIndex >= 0) {
    project.teamMembers[existingIndex] = { ...member, joinedAt: new Date().toISOString() };
  } else {
    project.teamMembers.push({ ...member, joinedAt: new Date().toISOString() });
  }

  projectCache.set(projectId, project);
  await saveProject(project);

  return project;
}

export async function removeProjectMember(
  projectId: string,
  employeeId: string
): Promise<Project | null> {
  await ensureInitialized();
  const project = projectCache.get(projectId);
  if (!project) return null;

  project.teamMembers = project.teamMembers.filter(m => m.employeeId !== employeeId);
  projectCache.set(projectId, project);
  await saveProject(project);

  return project;
}

export async function updateProjectStatus(
  projectId: string,
  status: ProjectStatus
): Promise<Project | null> {
  await ensureInitialized();
  const project = projectCache.get(projectId);
  if (!project) return null;

  const now = new Date().toISOString();
  project.status = status;

  if (status === 'active' && !project.startDate) {
    project.startDate = now;
  }
  if (status === 'completed' || status === 'cancelled') {
    project.actualEndDate = now;
  }

  projectCache.set(projectId, project);
  await saveProject(project);

  return project;
}

export async function addMilestone(
  projectId: string,
  milestone: Omit<ProjectMilestone, 'name'> & { name: string }
): Promise<Project | null> {
  await ensureInitialized();
  const project = projectCache.get(projectId);
  if (!project) return null;

  const metadata = project.metadata as Record<string, unknown>;
  metadata.milestones = metadata.milestones || [];
  (metadata.milestones as ProjectMilestone[]).push(milestone);

  projectCache.set(projectId, project);
  await saveProject(project);

  return project;
}

export async function updateMilestone(
  projectId: string,
  milestoneName: string,
  updates: Partial<ProjectMilestone>
): Promise<Project | null> {
  await ensureInitialized();
  const project = projectCache.get(projectId);
  if (!project) return null;

  const metadata = project.metadata as Record<string, unknown>;
  const milestones = (metadata.milestones as ProjectMilestone[]) || [];
  const index = milestones.findIndex((m: ProjectMilestone) => m.name === milestoneName);
  if (index >= 0) {
    const existing = milestones[index]!;
    const updatedMilestone: ProjectMilestone = {
      name: existing.name,
      description: updates.description ?? existing.description,
      targetDate: updates.targetDate ?? existing.targetDate,
      deliverables: updates.deliverables ?? existing.deliverables,
      dependencies: updates.dependencies ?? existing.dependencies
    };
    milestones[index] = updatedMilestone;
    metadata.milestones = milestones;
    projectCache.set(projectId, project);
    await saveProject(project);
  }

  return project;
}

export async function getProjectWithTeam(projectId: string): Promise<{
  project: Project;
  team: Array<ProjectMember & { employee: { id: string; name: string; role: string; title: string } }>;
}> {
  await ensureInitialized();
  const project = projectCache.get(projectId);
  if (!project) {
    throw new Error(`Project not found: ${projectId}`);
  }

  const team = await Promise.all(
    project.teamMembers.map(async member => {
      const employee = await getEmployee(member.employeeId);
      return employee ? { ...member, employee: { id: employee.id, name: employee.name, role: employee.role, title: employee.title } } : null;
    })
  );

  return { project, team: team.filter(Boolean) as any };
}

export async function getProjectsByEmployee(employeeId: string): Promise<Project[]> {
  await ensureInitialized();
  return Array.from(projectCache.values()).filter(p =>
    p.teamMembers.some(m => m.employeeId === employeeId)
  );
}

export async function getProjectTemplates(): Promise<ProjectTemplate[]> {
  if (!areProjectTemplatesEnabled()) {
    throw new Error('Project templates require Starter plan or higher');
  }
  return loadTemplates();
}

export async function createProjectFromTemplate(
  templateId: string,
  name: string,
  departmentId: DepartmentName,
  ownerId: string,
  overrides?: Partial<Project>
): Promise<Project> {
  const templates = await loadTemplates();
  const template = templates.find(t => t.id === templateId);

  if (!template) {
    throw new Error(`Template not found: ${templateId}`);
  }

  const project = await createProject(name, template.description, departmentId, ownerId, {
    templateId,
    ...overrides
  });

  // Add milestones from template
  if (template.milestones) {
    project.metadata.milestones = template.milestones.map(m => ({
      ...m,
      targetDate: m.targetDate || new Date(Date.now() + 7 * 24 * 60 * 60 * 1000).toISOString().split('T')[0]
    }));
    await saveProject(project);
  }

  return project;
}

export async function getProjectCount(): Promise<{ current: number; limit: number; byStatus: Record<ProjectStatus, number> }> {
  await ensureInitialized();
  const config = getConfig();
  const limit = getPlanLimit(config, 'maxProjects');
  const projects = Array.from(projectCache.values());

  const byStatus: Record<ProjectStatus, number> = {
    planning: 0,
    active: 0,
    'on-hold': 0,
    completed: 0,
    cancelled: 0,
    archived: 0
  };

  for (const p of projects) {
    byStatus[p.status]++;
  }

  return {
    current: projects.filter(p => p.status !== 'archived').length,
    limit,
    byStatus
  };
}