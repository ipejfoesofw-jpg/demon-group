/**
 * DEMON GROUP - HR Recruiter
 *
 * Automatic recruitment system that discovers missing skills,
 * evaluates GitHub repositories for candidates, and recommends
 * training or hiring. Every employee has stable identity and work history.
 */

import * as fs from 'fs/promises';
import * as path from 'path';
import { fileURLToPath } from 'url';
import { v4 as uuidv4 } from 'uuid';
import type {
  SkillGap,
  RecruitmentCandidate,
  TrainingRecommendation,
  TrainingResource,
  EmployeeRole,
  EmployeeSkill,
  WorkHistoryEntry,
  DepartmentName
} from '../types/index.js';
import { getConfig, isFeatureEnabled, getPlanLimit } from '../config/loader.js';
import { isHrEnabled, isAutoHireEnabled, isGitHubDiscoveryEnabled } from '../licensing/enforcement.js';
import {
  getAllEmployees,
  getEmployeesByRole,
  createEmployee,
  findSkillGaps,
  generateTrainingRecommendations,
  addEmployeeSkill,
  addWorkHistory
} from '../employee/registry.js';
import { getDepartment, isDepartmentAllowed, getDepartmentCount } from '../department/manager.js';
import { logAuditEvent } from '../audit/logger.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const RECRUITMENT_DIR = path.join(process.cwd(), '.demon-group', 'recruitment');

let candidateCache: Map<string, RecruitmentCandidate> = new Map();
let initialized = false;

async function initializeStorage(): Promise<void> {
  await fs.mkdir(RECRUITMENT_DIR, { recursive: true });

  const files = await fs.readdir(RECRUITMENT_DIR).catch(() => []);
  for (const file of files) {
    if (file.endsWith('.json')) {
      try {
        const content = await fs.readFile(path.join(RECRUITMENT_DIR, file), 'utf-8');
        const candidate = JSON.parse(content) as RecruitmentCandidate;
        candidateCache.set(candidate.id, candidate);
      } catch (error) {
        console.warn(`[DEMON GROUP] Failed to load candidate ${file}:`, (error as Error).message);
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

async function saveCandidate(candidate: RecruitmentCandidate): Promise<void> {
  await fs.mkdir(RECRUITMENT_DIR, { recursive: true });
  const filePath = path.join(RECRUITMENT_DIR, `${candidate.id}.json`);
  await fs.writeFile(filePath, JSON.stringify(candidate, null, 2), 'utf-8');
}

/**
 * Analyze company skill gaps and generate hiring/training plan
 */
export async function analyzeWorkforce(): Promise<{
  skillGaps: SkillGap[];
  trainingRecommendations: TrainingRecommendation[];
  hiringRecommendations: { role: EmployeeRole; priority: 'critical' | 'high' | 'medium' | 'low'; reason: string }[];
}> {
  await ensureInitialized();

  if (!isHrEnabled()) {
    throw new Error('HR not available in current plan');
  }

  const skillGaps = await findSkillGaps();
  const trainingRecommendations = await generateTrainingRecommendations();

  // Generate hiring recommendations based on critical gaps
  const hiringRecommendations: { role: EmployeeRole; priority: 'critical' | 'high' | 'medium' | 'low'; reason: string }[] = [];

  // Group gaps by affected roles
  const gapsByRole = new Map<EmployeeRole, SkillGap[]>();
  for (const gap of skillGaps) {
    for (const role of gap.affectedRoles) {
      if (!gapsByRole.has(role)) gapsByRole.set(role, []);
      gapsByRole.get(role)!.push(gap);
    }
  }

  for (const [role, gaps] of gapsByRole.entries()) {
    const criticalGaps = gaps.filter(g => g.priority === 'critical');
    const highGaps = gaps.filter(g => g.priority === 'high');

    if (criticalGaps.length > 0) {
      hiringRecommendations.push({
        role,
        priority: 'critical',
        reason: `${criticalGaps.length} critical skill gaps: ${criticalGaps.map(g => g.skill).join(', ')}`
      });
    } else if (highGaps.length > 2) {
      hiringRecommendations.push({
        role,
        priority: 'high',
        reason: `${highGaps.length} high-priority skill gaps: ${highGaps.map(g => g.skill).join(', ')}`
      });
    } else if (gaps.length > 0) {
      hiringRecommendations.push({
        role,
        priority: 'medium',
        reason: `${gaps.length} skill gaps: ${gaps.map(g => g.skill).join(', ')}`
      });
    }
  }

  // Check for missing required departments
  const { current: deptCount, limit: deptLimit } = await getDepartmentCount();
  const employees = await getAllEmployees();
  const departmentsPresent = new Set(employees.map((e) => e.department));
  const config = getConfig();
  const requiredDepts = config.departments.requiredDepartments || [];

  for (const dept of requiredDepts) {
    if (!departmentsPresent.has(dept) && deptCount < deptLimit) {
      // Find role that typically leads this department
      const leadRole = getDepartmentLeadRole(dept);
      if (leadRole && !employees.some((e) => e.role === leadRole)) {
        hiringRecommendations.push({
          role: leadRole,
          priority: 'high',
          reason: `Required department '${dept}' has no lead`
        });
      }
    }
  }

  return { skillGaps, trainingRecommendations, hiringRecommendations };
}

function getDepartmentLeadRole(department: DepartmentName): EmployeeRole | null {
  const leadRoles: Record<DepartmentName, EmployeeRole> = {
    engineering: 'vp-engineering',
    product: 'vp-product',
    design: 'vp-product',
    marketing: 'vp-marketing',
    sales: 'vp-sales',
    operations: 'vp-operations',
    hr: 'hr-director',
    finance: 'finance-director',
    legal: 'legal-counsel',
    security: 'security-officer',
    verification: 'verification-lead',
    pmo: 'project-manager',
    executive: 'ceo'
  };
  return leadRoles[department] || null;
}

/**
 * Discover candidates from GitHub (simulated - would use GitHub API in production)
 */
export async function discoverCandidates(
  role: EmployeeRole,
  options?: {
    skills?: string[];
    minExperience?: number;
    location?: string;
    limit?: number;
  }
): Promise<RecruitmentCandidate[]> {
  await ensureInitialized();

  if (!isGitHubDiscoveryEnabled()) {
    throw new Error('GitHub candidate discovery not available in current plan');
  }

  // In production, this would call GitHub API
  // For now, return simulated candidates based on role requirements
  const templates = await (await import('../employee/registry.js')).loadTemplates();
  const template = templates.find((t: { role: string }) => t.role === role);

  if (!template) {
    throw new Error(`No template for role: ${role}`);
  }

  const requiredSkills = template.requiredSkills.map((s: { name: string }) => s.name);
  const candidates: RecruitmentCandidate[] = [];

  // Generate simulated candidates
  for (let i = 0; i < (options?.limit || 5); i++) {
    const candidate: RecruitmentCandidate = {
      id: uuidv4(),
      source: 'github',
      profileUrl: `https://github.com/candidate${i}`,
      name: `Candidate ${i + 1}`,
      email: `candidate${i}@example.com`,
      skills: requiredSkills.map((skill: string, idx: number) => {
        const skillObj: EmployeeSkill = {
          name: skill,
          category: 'technical',
          proficiency: Math.min(5, 3 + Math.floor(Math.random() * 2)) as 1 | 2 | 3 | 4 | 5,
          verified: idx < 2,
          source: 'github'
        };
        if (idx < 2) {
          skillObj.verifiedAt = new Date().toISOString();
        }
        return skillObj;
      }),
      experience: [
        {
          id: uuidv4(),
          projectId: `proj-${i}`,
          projectName: `Project ${i}`,
          role: role.replace(/-/g, ' '),
          department: template.department,
          startDate: new Date(Date.now() - 365 * 24 * 60 * 60 * 1000 * (2 + i)).toISOString(),
          endDate: new Date().toISOString(),
          description: `Worked on ${template.department} projects`,
          achievements: ['Delivered key features', 'Improved performance'],
          technologies: requiredSkills.slice(0, 3),
          verified: true,
          verificationId: uuidv4()
        }
      ],
      matchedRole: role,
      matchScore: 70 + Math.floor(Math.random() * 25),
      status: 'sourced',
      notes: `Auto-discovered from GitHub for ${role}`,
      discoveredAt: new Date().toISOString()
    };

    candidates.push(candidate);
    candidateCache.set(candidate.id, candidate);
    await saveCandidate(candidate);
  }

  await logAuditEvent({
    actorId: 'system',
    actorType: 'system',
    action: 'recruitment.discovered',
    resourceType: 'candidate',
    resourceId: candidates[0]?.id || 'none',
    details: { role, count: candidates.length },
    result: 'success'
  });

  return candidates;
}

/**
 * Evaluate candidate for role
 */
export async function evaluateCandidate(
  candidateId: string,
  evaluatorId: string
): Promise<RecruitmentCandidate | null> {
  await ensureInitialized();
  const candidate = candidateCache.get(candidateId);
  if (!candidate) return null;

  const evaluator = await (await import('../employee/registry.js')).getEmployee(evaluatorId);
  if (!evaluator || !['hr-director', 'recruiter', 'ceo', 'coo'].includes(evaluator.role)) {
    throw new Error('Unauthorized: only HR or executives can evaluate candidates');
  }

  candidate.status = 'screening';
  candidate.notes += `\n[${new Date().toISOString()}] Screening started by ${evaluator.name}`;
  candidateCache.set(candidateId, candidate);
  await saveCandidate(candidate);

  return candidate;
}

/**
 * Hire candidate
 */
export async function hireCandidate(
  candidateId: string,
  hiringManagerId: string,
  overrides?: { startDate?: string; salaryBand?: { min: number; max: number; currency: string } }
): Promise<{ employee: any; candidate: RecruitmentCandidate } | null> {
  await ensureInitialized();
  const candidate = candidateCache.get(candidateId);
  if (!candidate) return null;

  const manager = await (await import('../employee/registry.js')).getEmployee(hiringManagerId);
  if (!manager || !['ceo', 'coo', 'cto', 'hr-director'].includes(manager.role)) {
    throw new Error('Unauthorized: only executives or HR can hire');
  }

  // Check plan limits
  const config = getConfig();
  const employees = await getAllEmployees();
  if (employees.length >= getPlanLimit(config, 'maxEmployees')) {
    throw new Error('Employee limit reached for current plan');
  }

  // Create employee from candidate
  const employee = await createEmployee(candidate.matchedRole, {
    name: candidate.name,
    email: candidate.email,
    skills: candidate.skills,
    metadata: {
      recruitedFrom: candidate.source,
      candidateId: candidate.id
    }
  });

  // Add work history from candidate experience
  for (const exp of candidate.experience) {
    await addWorkHistory(employee.id, exp);
  }

  candidate.status = 'hired';
  candidate.notes += `\n[${new Date().toISOString()}] Hired as ${employee.title} (${employee.id})`;
  candidateCache.set(candidateId, candidate);
  await saveCandidate(candidate);

  await logAuditEvent({
    actorId: hiringManagerId,
    actorType: 'employee',
    action: 'recruitment.hired',
    resourceType: 'employee',
    resourceId: employee.id,
    details: { candidateId, role: candidate.matchedRole },
    result: 'success'
  });

  return { employee, candidate };
}

/**
 * Get all candidates
 */
export async function getCandidates(filters?: { status?: RecruitmentCandidate['status']; role?: EmployeeRole }): Promise<RecruitmentCandidate[]> {
  await ensureInitialized();
  let candidates = Array.from(candidateCache.values());

  if (filters) {
    if (filters.status) candidates = candidates.filter(c => c.status === filters.status);
    if (filters.role) candidates = candidates.filter(c => c.matchedRole === filters.role);
  }

  return candidates.sort((a, b) => b.matchScore - a.matchScore);
}

/**
 * Auto-hire based on skill gaps (if autoHire enabled)
 */
export async function autoHireForGaps(): Promise<{ hired: any[]; failed: string[] }> {
  await ensureInitialized();
  const config = getConfig();

  if (!config.employees.autoHire) return { hired: [], failed: [] };
  if (!isHrEnabled()) return { hired: [], failed: [] };
  if (!isAutoHireEnabled()) return { hired: [], failed: [] };

  const { hiringRecommendations } = await analyzeWorkforce();
  const criticalRoles = hiringRecommendations.filter(r => r.priority === 'critical');

  const hired = [];
  const failed = [];

  for (const rec of criticalRoles) {
    try {
      const candidates = await discoverCandidates(rec.role, { limit: 3 });
      if (candidates.length > 0) {
        const bestCandidate = candidates.reduce((best, c) => c.matchScore > best.matchScore ? c : best);
        const result = await hireCandidate(bestCandidate.id, 'system');
        if (result) hired.push(result.employee);
      } else {
        failed.push(`No candidates found for ${rec.role}`);
      }
    } catch (error) {
      failed.push(`${rec.role}: ${(error as Error).message}`);
    }
  }

  return { hired, failed };
}

/**
 * Get HR stats
 */
export async function getHRStats(): Promise<{
  totalEmployees: number;
  byDepartment: Record<DepartmentName, number>;
  byRole: Record<string, number>;
  openPositions: number;
  candidatesInPipeline: number;
  skillGaps: number;
  trainingRecommendations: number;
}> {
  await ensureInitialized();
  const employees = await getAllEmployees();
  const candidates = await getCandidates();
  const { skillGaps, trainingRecommendations, hiringRecommendations } = await analyzeWorkforce();

  const byDepartment: Record<DepartmentName, number> = {
    engineering: 0, product: 0, design: 0, marketing: 0, sales: 0,
    operations: 0, hr: 0, finance: 0, legal: 0, security: 0,
    verification: 0, pmo: 0, executive: 0
  };

  const byRole: Record<string, number> = {};

  for (const e of employees) {
    if (e.status === 'active') {
      byDepartment[e.department]++;
      byRole[e.role] = (byRole[e.role] || 0) + 1;
    }
  }

  return {
    totalEmployees: employees.filter(e => e.status === 'active').length,
    byDepartment,
    byRole,
    openPositions: hiringRecommendations.length,
    candidatesInPipeline: candidates.filter(c => ['screening', 'interviewing', 'offer'].includes(c.status)).length,
    skillGaps: skillGaps.length,
    trainingRecommendations: trainingRecommendations.length
  };
}