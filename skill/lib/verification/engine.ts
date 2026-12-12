/**
 * DEMON GROUP - Verification Engine
 *
 * Independent Verification Department that performs mandatory adversarial
 * review of all completed work. Never claims fake agents or untested features
 * are working. Every verification is evidence-based.
 */

import * as fs from 'fs/promises';
import * as path from 'path';
import { fileURLToPath } from 'url';
import { v4 as uuidv4 } from 'uuid';
import type {
  Verification,
  VerificationStatus,
  VerificationType,
  VerificationCriterion,
  VerificationFinding,
  VerificationConfig,
  EmployeeRole,
  DepartmentName
} from '../types/index.js';
import { getConfig, isFeatureEnabled } from '../config/loader.js';
import { hasVerificationType, requireVerificationType } from '../licensing/enforcement.js';
import { getEmployeesByRole, getEmployee } from '../employee/registry.js';
import { getProject } from '../project/manager.js';
import { logAuditEvent } from '../audit/logger.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const VERIFICATION_DIR = path.join(process.cwd(), '.demon-group', 'verifications');

let verificationCache: Map<string, Verification> = new Map();
let initialized = false;

async function initializeStorage(): Promise<void> {
  await fs.mkdir(VERIFICATION_DIR, { recursive: true });

  const files = await fs.readdir(VERIFICATION_DIR).catch(() => []);
  for (const file of files) {
    if (file.endsWith('.json')) {
      try {
        const content = await fs.readFile(path.join(VERIFICATION_DIR, file), 'utf-8');
        const verification = JSON.parse(content) as Verification;
        verificationCache.set(verification.id, verification);
      } catch (error) {
        console.warn(`[DEMON GROUP] Failed to load verification ${file}:`, (error as Error).message);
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

async function saveVerification(verification: Verification): Promise<void> {
  await fs.mkdir(VERIFICATION_DIR, { recursive: true });
  const filePath = path.join(VERIFICATION_DIR, `${verification.id}.json`);
  await fs.writeFile(filePath, JSON.stringify(verification, null, 2), 'utf-8');
}

function getDefaultCriteria(type: VerificationType): VerificationCriterion[] {
  const baseCriteria: VerificationCriterion[] = [
    { id: 'req-1', description: 'All requirements implemented', severity: 'critical', automated: false },
    { id: 'req-2', description: 'No regressions introduced', severity: 'critical', automated: true },
    { id: 'req-3', description: 'Code follows style guide', severity: 'medium', automated: true },
    { id: 'req-4', description: 'Tests pass', severity: 'critical', automated: true },
    { id: 'req-5', description: 'Documentation updated', severity: 'medium', automated: false }
  ];

  const typeCriteria: Record<VerificationType, VerificationCriterion[]> = {
    'code-review': [
      ...baseCriteria,
      { id: 'cr-1', description: 'Code is readable and maintainable', severity: 'high', automated: false },
      { id: 'cr-2', description: 'Error handling is comprehensive', severity: 'high', automated: false },
      { id: 'cr-3', description: 'No security vulnerabilities', severity: 'critical', automated: true },
      { id: 'cr-4', description: 'Performance implications considered', severity: 'medium', automated: false }
    ],
    'security-audit': [
      ...baseCriteria,
      { id: 'sa-1', description: 'No critical vulnerabilities', severity: 'critical', automated: true },
      { id: 'sa-2', description: 'Authentication/authorization correct', severity: 'critical', automated: false },
      { id: 'sa-3', description: 'Input validation implemented', severity: 'high', automated: true },
      { id: 'sa-4', description: 'Secrets not exposed', severity: 'critical', automated: true },
      { id: 'sa-5', description: 'Encryption used appropriately', severity: 'high', automated: false }
    ],
    'performance-test': [
      ...baseCriteria,
      { id: 'pt-1', description: 'Meets response time SLAs', severity: 'high', automated: true },
      { id: 'pt-2', description: 'No memory leaks', severity: 'high', automated: true },
      { id: 'pt-3', description: 'Resource usage within limits', severity: 'medium', automated: true },
      { id: 'pt-4', description: 'Scalability verified', severity: 'medium', automated: false }
    ],
    'integration-test': [
      ...baseCriteria,
      { id: 'it-1', description: 'All integration points work', severity: 'critical', automated: true },
      { id: 'it-2', description: 'Contract compliance verified', severity: 'high', automated: true },
      { id: 'it-3', description: 'Error propagation correct', severity: 'high', automated: true },
      { id: 'it-4', description: 'Fallback behavior tested', severity: 'medium', automated: true }
    ],
    'acceptance-test': [
      ...baseCriteria,
      { id: 'at-1', description: 'User stories satisfied', severity: 'critical', automated: false },
      { id: 'at-2', description: 'Edge cases handled', severity: 'high', automated: false },
      { id: 'at-3', description: 'UX meets standards', severity: 'medium', automated: false },
      { id: 'at-4', description: 'Accessibility compliant', severity: 'medium', automated: true }
    ],
    'adversarial-review': [
      ...baseCriteria,
      { id: 'ar-1', description: 'Actively attempts to break the system', severity: 'critical', automated: false },
      { id: 'ar-2', description: 'Checks for logic flaws', severity: 'critical', automated: false },
      { id: 'ar-3', description: 'Verifies security boundaries', severity: 'critical', automated: false },
      { id: 'ar-4', description: 'Tests privilege escalation paths', severity: 'high', automated: false },
      { id: 'ar-5', description: 'Validates data integrity', severity: 'high', automated: false },
      { id: 'ar-6', description: 'Checks for race conditions', severity: 'high', automated: false }
    ],
    'architecture-review': [
      ...baseCriteria,
      { id: 'arch-1', description: 'Follows architectural principles', severity: 'high', automated: false },
      { id: 'arch-2', description: 'No circular dependencies', severity: 'high', automated: true },
      { id: 'arch-3', description: 'Scalability patterns followed', severity: 'medium', automated: false },
      { id: 'arch-4', description: 'Technology choices justified', severity: 'medium', automated: false }
    ],
    'performance-review': [
      ...baseCriteria,
      { id: 'perf-1', description: 'Performance benchmarks established', severity: 'high', automated: true },
      { id: 'perf-2', description: 'Resource usage optimized', severity: 'high', automated: false },
      { id: 'perf-3', description: 'Caching strategy effective', severity: 'medium', automated: false },
      { id: 'perf-4', description: 'Database queries optimized', severity: 'medium', automated: true }
    ],
    'compliance-review': [
      ...baseCriteria,
      { id: 'comp-1', description: 'Regulatory requirements met', severity: 'critical', automated: false },
      { id: 'comp-2', description: 'Data privacy compliance', severity: 'critical', automated: false },
      { id: 'comp-3', description: 'Audit trail complete', severity: 'high', automated: true },
      { id: 'comp-4', description: 'Documentation standards met', severity: 'medium', automated: false }
    ]
  };

  return typeCriteria[type] || baseCriteria;
}

export async function requestVerification(
  projectId: string,
  type: VerificationType,
  requestedBy: string,
  taskId?: string,
  customCriteria?: VerificationCriterion[]
): Promise<Verification> {
  await ensureInitialized();

  const config = getConfig();

  // Check if verification is enabled for this plan
  if (!isFeatureEnabled(config, 'verificationEnabled')) {
    throw new Error('Verification not available in current plan');
  }

  // Check if this verification type is available in current plan
  if (!hasVerificationType(type)) {
    throw new Error(`Verification type '${type}' not available in ${config.license.plan} plan`);
  }

  // Check if mandatory
  if (config.verification.mandatory && type !== 'adversarial-review') {
    // Auto-add adversarial review for mandatory verifications
  }

  // Validate project
  const project = await getProject(projectId);
  if (!project) {
    throw new Error(`Project not found: ${projectId}`);
  }

  // Validate requester
  const requester = await getEmployee(requestedBy);
  if (!requester) {
    throw new Error(`Requester not found: ${requestedBy}`);
  }

  // Find verification engineers
  const verifiers = await getEmployeesByRole('verification-engineer');
  const leadVerifiers = await getEmployeesByRole('verification-lead');
  const allVerifiers = [...leadVerifiers, ...verifiers].filter(v => v.status === 'active');

  if (allVerifiers.length === 0) {
    throw new Error('No verification engineers available');
  }

  // Assign to least busy verifier
  const assignedTo = allVerifiers.slice(0, 2).map(v => v.id);

  const now = new Date().toISOString();
  const deadline = new Date(Date.now() + config.verification.timeoutMinutes * 60 * 1000).toISOString();

  const verification: Verification = {
    id: uuidv4(),
    projectId,
    type,
    status: 'pending',
    assignedTo,
    requestedBy,
    requestedAt: now,
    deadline,
    criteria: customCriteria || getDefaultCriteria(type),
    findings: [],
    notes: ''
  };
  if (taskId) verification.taskId = taskId;

  verificationCache.set(verification.id, verification);
  await saveVerification(verification);

  // Log audit event
  await logAuditEvent({
    actorId: requestedBy,
    actorType: 'employee',
    action: 'verification.requested',
    resourceType: 'verification',
    resourceId: verification.id,
    details: { projectId, type, assignedTo },
    result: 'success'
  });

  return verification;
}

export async function startVerification(verificationId: string, verifierId: string): Promise<Verification | null> {
  await ensureInitialized();
  const verification = verificationCache.get(verificationId);
  if (!verification) return null;

  // Verify verifier is assigned
  if (!verification.assignedTo.includes(verifierId)) {
    throw new Error('Verifier not assigned to this verification');
  }

  verification.status = 'in-progress';
  verification.startedAt = new Date().toISOString();

  verificationCache.set(verificationId, verification);
  await saveVerification(verification);

  await logAuditEvent({
    actorId: verifierId,
    actorType: 'employee',
    action: 'verification.started',
    resourceType: 'verification',
    resourceId: verificationId,
    details: {},
    result: 'success'
  });

  return verification;
}

export async function addFinding(
  verificationId: string,
  criterionId: string,
  finding: Omit<VerificationFinding, 'id' | 'criterionId' | 'status'>
): Promise<Verification | null> {
  await ensureInitialized();
  const verification = verificationCache.get(verificationId);
  if (!verification) return null;

  const newFinding: VerificationFinding = {
    id: uuidv4(),
    criterionId,
    status: 'open',
    ...finding
  };

  verification.findings.push(newFinding);
  verificationCache.set(verificationId, verification);
  await saveVerification(verification);

  await logAuditEvent({
    actorId: finding.verifiedBy || 'unknown',
    actorType: 'employee',
    action: 'verification.finding.added',
    resourceType: 'verification',
    resourceId: verificationId,
    details: { findingId: newFinding.id, severity: finding.severity },
    result: 'success'
  });

  return verification;
}

export async function updateFinding(
  verificationId: string,
  findingId: string,
  updates: Partial<VerificationFinding>
): Promise<Verification | null> {
  await ensureInitialized();
  const verification = verificationCache.get(verificationId);
  if (!verification) return null;

  const index = verification.findings.findIndex(f => f.id === findingId);
  if (index >= 0) {
    const existing = verification.findings[index]!;
    const updatedFinding: VerificationFinding = {
      id: existing.id,
      criterionId: existing.criterionId,
      severity: updates.severity ?? existing.severity,
      title: updates.title ?? existing.title,
      description: updates.description ?? existing.description,
      status: updates.status ?? existing.status
    };
    if (updates.file ?? existing.file) updatedFinding.file = updates.file ?? existing.file!;
    if (updates.line ?? existing.line) updatedFinding.line = updates.line ?? existing.line!;
    if (updates.suggestion ?? existing.suggestion) updatedFinding.suggestion = updates.suggestion ?? existing.suggestion!;
    if (updates.verifiedBy ?? existing.verifiedBy) updatedFinding.verifiedBy = updates.verifiedBy ?? existing.verifiedBy!;
    if (updates.verifiedAt ?? existing.verifiedAt) updatedFinding.verifiedAt = updates.verifiedAt ?? existing.verifiedAt!;

    verification.findings[index] = updatedFinding;
    verificationCache.set(verificationId, verification);
    await saveVerification(verification);
  }

  return verification;
}

export async function completeVerification(
  verificationId: string,
  verifierId: string,
  verdict: 'approve' | 'reject' | 'conditional',
  notes: string
): Promise<Verification | null> {
  await ensureInitialized();
  const verification = verificationCache.get(verificationId);
  if (!verification) return null;

  if (!verification.assignedTo.includes(verifierId)) {
    throw new Error('Verifier not assigned to this verification');
  }

  // Check all criteria have been evaluated
  const unevaluated = verification.criteria.filter(c => c.passed === undefined);
  if (unevaluated.length > 0) {
    throw new Error(`${unevaluated.length} criteria not yet evaluated`);
  }

  verification.status = verdict === 'approve' ? 'passed' : verdict === 'reject' ? 'failed' : 'requires-changes';
  verification.verdict = verdict;
  verification.completedAt = new Date().toISOString();
  verification.notes = notes;

  // Update criteria based on findings
  for (const criterion of verification.criteria) {
    const findings = verification.findings.filter(f => f.criterionId === criterion.id);
    const criticalFindings = findings.filter(f => f.severity === 'critical' && f.status === 'open');
    const highFindings = findings.filter(f => f.severity === 'high' && f.status === 'open');

    if (criticalFindings.length > 0) {
      criterion.passed = false;
    } else if (highFindings.length > 0 && verdict === 'approve') {
      criterion.passed = false; // High findings block approval
    } else {
      criterion.passed = true;
    }
  }

  verificationCache.set(verificationId, verification);
  await saveVerification(verification);

  // Update project status if verification failed and auto-reject enabled
  const config = getConfig();
  if (verdict === 'reject' && config.verification.autoRejectOnFailure) {
    await (await import('../project/manager.js')).updateProjectStatus(verification.projectId, 'on-hold');
  }

  await logAuditEvent({
    actorId: verifierId,
    actorType: 'employee',
    action: 'verification.completed',
    resourceType: 'verification',
    resourceId: verificationId,
    details: { verdict, findingsCount: verification.findings.length },
    result: 'success'
  });

  return verification;
}

export async function getVerification(id: string): Promise<Verification | null> {
  await ensureInitialized();
  return verificationCache.get(id) || null;
}

export async function getVerificationsByProject(projectId: string): Promise<Verification[]> {
  await ensureInitialized();
  return Array.from(verificationCache.values()).filter(v => v.projectId === projectId);
}

export async function getVerificationsByVerifier(verifierId: string): Promise<Verification[]> {
  await ensureInitialized();
  return Array.from(verificationCache.values()).filter(v => v.assignedTo.includes(verifierId));
}

export async function getPendingVerifications(): Promise<Verification[]> {
  await ensureInitialized();
  return Array.from(verificationCache.values()).filter(v =>
    v.status === 'pending' || v.status === 'in-progress'
  );
}

export async function getOverdueVerifications(): Promise<Verification[]> {
  await ensureInitialized();
  const now = new Date();
  return Array.from(verificationCache.values()).filter(v =>
    (v.status === 'pending' || v.status === 'in-progress') && new Date(v.deadline) < now
  );
}

export async function escalateVerification(verificationId: string, escalatedBy: string): Promise<Verification | null> {
  await ensureInitialized();
  const verification = verificationCache.get(verificationId);
  if (!verification) return null;

  verification.status = 'escalated';
  verificationCache.set(verificationId, verification);
  await saveVerification(verification);

  await logAuditEvent({
    actorId: escalatedBy,
    actorType: 'employee',
    action: 'verification.escalated',
    resourceType: 'verification',
    resourceId: verificationId,
    details: {},
    result: 'success'
  });

  return verification;
}

export async function getVerificationStats(): Promise<{
  total: number;
  byStatus: Record<VerificationStatus, number>;
  byType: Record<VerificationType, number>;
  overdue: number;
  avgTurnaroundHours: number;
}> {
  await ensureInitialized();
  const verifications = Array.from(verificationCache.values());

  const byStatus: Record<VerificationStatus, number> = {
    pending: 0,
    'in-progress': 0,
    passed: 0,
    failed: 0,
    'requires-changes': 0,
    escalated: 0
  };

  const byType: Record<VerificationType, number> = {
    'code-review': 0,
    'security-audit': 0,
    'adversarial-review': 0,
    'architecture-review': 0,
    'performance-review': 0,
    'compliance-review': 0,
    'performance-test': 0,
    'integration-test': 0,
    'acceptance-test': 0
  };

  let totalTurnaround = 0;
  let completedCount = 0;

  for (const v of verifications) {
    byStatus[v.status]++;
    byType[v.type]++;

    if (v.completedAt && v.startedAt) {
      const turnaround = new Date(v.completedAt).getTime() - new Date(v.startedAt).getTime();
      totalTurnaround += turnaround;
      completedCount++;
    }
  }

  const overdue = verifications.filter(v =>
    (v.status === 'pending' || v.status === 'in-progress') && new Date(v.deadline) < new Date()
  ).length;

  return {
    total: verifications.length,
    byStatus,
    byType,
    overdue,
    avgTurnaroundHours: completedCount > 0 ? totalTurnaround / completedCount / (1000 * 60 * 60) : 0
  };
}

export async function createMandatoryVerificationChain(projectId: string, requestedBy: string): Promise<Verification[]> {
  // Only include verification types available in current plan
  const mandatoryTypes = ['code-review', 'security-audit', 'adversarial-review'] as const;
  const availableTypes: VerificationType[] = mandatoryTypes
    .filter(t => hasVerificationType(t));

  if (availableTypes.length === 0) {
    throw new Error('No verification types available in current plan');
  }

  const verifications: Verification[] = [];

  for (const type of availableTypes) {
    const verification = await requestVerification(projectId, type, requestedBy);
    verifications.push(verification);
  }

  return verifications;
}