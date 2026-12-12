/**
 * DEMON GROUP - Audit Logger
 *
 * Immutable audit trail for all system operations.
 * Used for compliance, debugging, and security monitoring.
 */

import * as fs from 'fs/promises';
import * as path from 'path';
import { fileURLToPath } from 'url';
import { v4 as uuidv4 } from 'uuid';
import type { AuditEvent } from '../types/index.js';
import { getConfig } from '../config/loader.js';
import { isAuditStreamingEnabled, isAuditComplianceEnabled, getMaxAuditRetentionDays } from '../licensing/enforcement.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

let auditCache: AuditEvent[] = [];
let initialized = false;
let writeBuffer: AuditEvent[] = [];
let flushInterval: NodeJS.Timeout | null = null;

function getAuditDir(): string {
  const config = getConfig();
  return path.join(process.cwd(), config.memory.storagePath, 'audit');
}

async function initializeStorage(): Promise<void> {
  const auditDir = getAuditDir();
  await fs.mkdir(auditDir, { recursive: true });

  // Load recent audit events (last 1000)
  const files = await fs.readdir(auditDir).catch(() => []);
  const logFiles = files.filter(f => f.endsWith('.json')).sort().reverse();

  for (const file of logFiles.slice(0, 10)) {
    try {
      const content = await fs.readFile(path.join(auditDir, file), 'utf-8');
      const events = JSON.parse(content) as AuditEvent[];
      auditCache.push(...events);
    } catch (error) {
      console.warn(`[DEMON GROUP] Failed to load audit log ${file}:`, (error as Error).message);
    }
  }

  // Sort by timestamp
  auditCache.sort((a, b) => new Date(a.timestamp).getTime() - new Date(b.timestamp).getTime());

  // Start periodic flush
  flushInterval = setInterval(flushBuffer, 5000);

  initialized = true;
}

async function ensureInitialized(): Promise<void> {
  if (!initialized) {
    await initializeStorage();
  }
}

async function flushBuffer(): Promise<void> {
  if (writeBuffer.length === 0) return;

  const events = [...writeBuffer];
  writeBuffer = [];

  try {
    const auditDir = getAuditDir();
    await fs.mkdir(auditDir, { recursive: true });

    const dateStr = new Date().toISOString().split('T')[0];
    const fileName = `audit-${dateStr}.json`;
    const filePath = path.join(auditDir, fileName);

    let existing: AuditEvent[] = [];
    try {
      const content = await fs.readFile(filePath, 'utf-8');
      existing = JSON.parse(content);
    } catch {
      // File doesn't exist yet
    }

    const combined = [...existing, ...events];
    await fs.writeFile(filePath, JSON.stringify(combined, null, 2), 'utf-8');
  } catch (error) {
    console.error('[DEMON GROUP] Failed to flush audit buffer:', (error as Error).message);
    // Put events back in buffer
    writeBuffer.unshift(...events);
  }
}

export async function logAuditEvent(event: Omit<AuditEvent, 'id' | 'timestamp'>): Promise<AuditEvent> {
  await ensureInitialized();

  const auditEvent: AuditEvent = {
    id: uuidv4(),
    timestamp: new Date().toISOString(),
    ...event
  };

  // Add to memory cache (keep last 10000)
  auditCache.push(auditEvent);
  if (auditCache.length > 10000) {
    auditCache = auditCache.slice(-10000);
  }

  // Add to write buffer
  writeBuffer.push(auditEvent);

  // Flush immediately for critical events
  if (['security', 'license', 'billing', 'permission'].some(c => event.action.includes(c))) {
    await flushBuffer();
  }

  return auditEvent;
}

export async function getAuditEvents(filters?: {
  actorId?: string;
  actorType?: AuditEvent['actorType'];
  action?: string;
  resourceType?: string;
  resourceId?: string;
  result?: AuditEvent['result'];
  from?: string;
  to?: string;
  limit?: number;
  offset?: number;
}): Promise<{ events: AuditEvent[]; total: number }> {
  await ensureInitialized();

  let events = [...auditCache];

  if (filters) {
    if (filters.actorId) events = events.filter(e => e.actorId === filters.actorId);
    if (filters.actorType) events = events.filter(e => e.actorType === filters.actorType);
    if (filters.action) events = events.filter(e => e.action.includes(filters.action!));
    if (filters.resourceType) events = events.filter(e => e.resourceType === filters.resourceType);
    if (filters.resourceId) events = events.filter(e => e.resourceId === filters.resourceId);
    if (filters.result) events = events.filter(e => e.result === filters.result);
    if (filters.from) events = events.filter(e => new Date(e.timestamp) >= new Date(filters.from!));
    if (filters.to) events = events.filter(e => new Date(e.timestamp) <= new Date(filters.to!));
  }

  // Sort newest first
  events.sort((a, b) => new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime());

  const total = events.length;
  const limit = filters?.limit || 100;
  const offset = filters?.offset || 0;

  return { events: events.slice(offset, offset + limit), total };
}

export async function getAuditEventsByResource(resourceType: string, resourceId: string): Promise<AuditEvent[]> {
  return (await getAuditEvents({ resourceType, resourceId, limit: 1000 })).events;
}

export async function getAuditEventsByActor(actorId: string): Promise<AuditEvent[]> {
  return (await getAuditEvents({ actorId, limit: 1000 })).events;
}

export async function getSecurityEvents(limit: number = 100): Promise<AuditEvent[]> {
  const securityActions = ['security', 'permission', 'auth', 'login', 'access'];
  const { events } = await getAuditEvents({
    limit: limit * 5 // Get more to filter
  });

  return events
    .filter(e => securityActions.some(a => e.action.includes(a)))
    .slice(0, limit);
}

export async function getFailedEvents(limit: number = 100): Promise<AuditEvent[]> {
  const { events } = await getAuditEvents({ result: 'failure', limit: limit * 2 });
  return events.slice(0, limit);
}

export async function getAuditStats(): Promise<{
  totalEvents: number;
  byActorType: Record<string, number>;
  byResult: Record<AuditEvent['result'], number>;
  byResourceType: Record<string, number>;
  recentFailures: number;
  dateRange: { earliest: string; latest: string } | null;
}> {
  await ensureInitialized();

  const byActorType: Record<string, number> = {};
  const byResult: Record<AuditEvent['result'], number> = { success: 0, failure: 0, partial: 0 };
  const byResourceType: Record<string, number> = {};

  let earliest: Date | null = null;
  let latest: Date | null = null;

  for (const e of auditCache) {
    byActorType[e.actorType] = (byActorType[e.actorType] || 0) + 1;
    byResult[e.result]++;
    byResourceType[e.resourceType] = (byResourceType[e.resourceType] || 0) + 1;

    const ts = new Date(e.timestamp);
    if (!earliest || ts < earliest) earliest = ts;
    if (!latest || ts > latest) latest = ts;
  }

  const recentFailures = auditCache
    .filter(e => e.result === 'failure' && new Date(e.timestamp) > new Date(Date.now() - 24 * 60 * 60 * 1000))
    .length;

  return {
    totalEvents: auditCache.length,
    byActorType,
    byResult,
    byResourceType,
    recentFailures,
    dateRange: earliest && latest ? { earliest: earliest.toISOString(), latest: latest.toISOString() } : null
  };
}

export async function exportAuditLog(
  format: 'json' | 'csv' = 'json',
  filters?: Parameters<typeof getAuditEvents>[0]
): Promise<string> {
  if (!isAuditComplianceEnabled()) {
    throw new Error('Audit export requires Pro plan or higher for compliance reports');
  }
  const { events } = await getAuditEvents({ ...filters, limit: 10000 });

  if (format === 'json') {
    return JSON.stringify(events, null, 2);
  }

  // CSV format
  const headers = ['id', 'timestamp', 'actorId', 'actorType', 'action', 'resourceType', 'resourceId', 'result', 'errorMessage'];
  const rows = events.map(e => [
    e.id,
    e.timestamp,
    e.actorId,
    e.actorType,
    e.action,
    e.resourceType,
    e.resourceId,
    e.result,
    e.errorMessage || ''
  ]);

  return [headers.join(','), ...rows.map(r => r.map(v => `"${v}"`).join(','))].join('\n');
}

// Graceful shutdown
export async function shutdownAuditLogger(): Promise<void> {
  if (flushInterval) {
    clearInterval(flushInterval);
    flushInterval = null;
  }
  await flushBuffer();
}