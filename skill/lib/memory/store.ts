/**
 * DEMON GROUP - Memory Store
 *
 * Persistent organizational knowledge with semantic search, versioning,
 * and access control. Company memory survives across sessions.
 */

import * as fs from 'fs/promises';
import * as path from 'path';
import { fileURLToPath } from 'url';
import { v4 as uuidv4 } from 'uuid';
import type {
  MemoryEntry,
  MemoryType,
  MemoryQuery,
  MemoryConfig,
  DepartmentName
} from '../types/index.js';
import { getConfig, getPlanLimit } from '../config/loader.js';
import { enforceMemoryLimit, getMaxMemoryEntries, isSemanticSearchEnabled, isMemoryLinkingEnabled } from '../licensing/enforcement.js';
import { getEmployee } from '../employee/registry.js';
import { logAuditEvent } from '../audit/logger.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

let memoryCache: Map<string, MemoryEntry> = new Map();
let initialized = false;

function getMemoryDir(): string {
  const config = getConfig();
  return path.join(process.cwd(), config.memory.storagePath);
}

async function initializeStorage(): Promise<void> {
  const memoryDir = getMemoryDir();
  await fs.mkdir(memoryDir, { recursive: true });

  const files = await fs.readdir(memoryDir).catch(() => []);
  for (const file of files) {
    if (file.endsWith('.json')) {
      try {
        const content = await fs.readFile(path.join(memoryDir, file), 'utf-8');
        const entry = JSON.parse(content) as MemoryEntry;
        memoryCache.set(entry.id, entry);
      } catch (error) {
        console.warn(`[DEMON GROUP] Failed to load memory ${file}:`, (error as Error).message);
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

async function saveEntry(entry: MemoryEntry): Promise<void> {
  const memoryDir = getMemoryDir();
  await fs.mkdir(memoryDir, { recursive: true });
  const filePath = path.join(memoryDir, `${entry.id}.json`);
  await fs.writeFile(filePath, JSON.stringify(entry, null, 2), 'utf-8');
}

function checkAccess(entry: MemoryEntry, employeeId: string, employeeRole: string, employeeDepartment: string): boolean {
  if (entry.accessLevel === 'public') return true;
  if (entry.accessLevel === 'private') return entry.authorId === employeeId;
  if (entry.accessLevel === 'department') return entry.departmentId === employeeDepartment;
  if (entry.accessLevel === 'company') return true;
  return false;
}

export async function createMemoryEntry(
  type: MemoryType,
  title: string,
  content: string,
  authorId: string,
  options?: {
    tags?: string[];
    departmentId?: string;
    projectId?: string;
    accessLevel?: 'private' | 'department' | 'company' | 'public';
    previousVersionId?: string;
    links?: Array<{ targetId: string; type: string }>;
  }
): Promise<MemoryEntry> {
  await ensureInitialized();

  // Enforce memory limit
  const currentCount = memoryCache.size;
  enforceMemoryLimit(currentCount);

  const author = await getEmployee(authorId);
  if (!author) {
    throw new Error(`Author not found: ${authorId}`);
  }

  const now = new Date().toISOString();
  const id = uuidv4();

  const entry: MemoryEntry = {
    id,
    type,
    title,
    content,
    tags: options?.tags || [],
    authorId,
    departmentId: options?.departmentId || author.department,
    createdAt: now,
    updatedAt: now,
    version: 1,
    accessLevel: options?.accessLevel || 'company',
    metadata: {
      links: options?.links || []
    }
  };
  if (options?.projectId) entry.projectId = options.projectId;
  if (options?.previousVersionId) entry.previousVersionId = options.previousVersionId;

  // Validate memory linking feature
  if (options?.links && options.links.length > 0) {
    if (!isMemoryLinkingEnabled()) {
      throw new Error('Memory linking requires Pro plan or higher');
    }
  }

  memoryCache.set(id, entry);
  await saveEntry(entry);

  await logAuditEvent({
    actorId: authorId,
    actorType: 'employee',
    action: 'memory.created',
    resourceType: 'memory',
    resourceId: id,
    details: { type, title, accessLevel: entry.accessLevel },
    result: 'success'
  });

  return entry;
}

export async function getMemoryEntry(id: string, requesterId?: string): Promise<MemoryEntry | null> {
  await ensureInitialized();
  const entry = memoryCache.get(id);
  if (!entry) return null;

  if (requesterId) {
    const requester = await getEmployee(requesterId);
    if (requester && !checkAccess(entry, requesterId, requester.role, requester.department)) {
      return null;
    }
  }

  return entry;
}

export async function updateMemoryEntry(
  id: string,
  updates: Partial<Pick<MemoryEntry, 'title' | 'content' | 'tags' | 'accessLevel'>>,
  requesterId: string
): Promise<MemoryEntry | null> {
  await ensureInitialized();
  const entry = memoryCache.get(id);
  if (!entry) return null;

  const requester = await getEmployee(requesterId);
  if (!requester || entry.authorId !== requesterId) {
    // Allow admins to update
    if (!['ceo', 'coo', 'cto'].includes(requester?.role || '')) {
      throw new Error('Unauthorized: only author or executives can update');
    }
  }

  const updated: MemoryEntry = {
    ...entry,
    ...updates,
    updatedAt: new Date().toISOString(),
    version: entry.version + 1,
    previousVersionId: entry.id
  };

  // Create new version, keep old one
  const newId = uuidv4();
  const newEntry: MemoryEntry = { ...updated, id: newId };

  memoryCache.set(newId, newEntry);
  await saveEntry(newEntry);

  await logAuditEvent({
    actorId: requesterId,
    actorType: 'employee',
    action: 'memory.updated',
    resourceType: 'memory',
    resourceId: newId,
    details: { previousVersionId: entry.id, changes: Object.keys(updates) },
    result: 'success'
  });

  return newEntry;
}

export async function deleteMemoryEntry(id: string, requesterId: string): Promise<boolean> {
  await ensureInitialized();
  const entry = memoryCache.get(id);
  if (!entry) return false;

  const requester = await getEmployee(requesterId);
  if (!requester || (entry.authorId !== requesterId && !['ceo', 'coo', 'cto'].includes(requester.role))) {
    throw new Error('Unauthorized');
  }

  memoryCache.delete(id);
  const memoryDir = getMemoryDir();
  await fs.unlink(path.join(memoryDir, `${id}.json`)).catch(() => {});

  await logAuditEvent({
    actorId: requesterId,
    actorType: 'employee',
    action: 'memory.deleted',
    resourceType: 'memory',
    resourceId: id,
    details: {},
    result: 'success'
  });

  return true;
}

export async function queryMemory(
  query: MemoryQuery,
  requesterId?: string
): Promise<{ entries: MemoryEntry[]; total: number }> {
  await ensureInitialized();
  let entries = Array.from(memoryCache.values());

  // Filter by requester access
  if (requesterId) {
    const requester = await getEmployee(requesterId);
    if (requester) {
      entries = entries.filter(e => checkAccess(e, requesterId, requester.role, requester.department));
    }
  }

  // Check semantic search feature
  const useSemanticSearch = query.semanticSearch && isSemanticSearchEnabled();

  // Text search (simple contains for now, semantic search would use embeddings)
  if (query.query) {
    if (useSemanticSearch) {
      // Semantic search would use embeddings here
      // For now, fall back to text search with a warning
      console.warn('[DEMON GROUP] Semantic search requested but not fully implemented; falling back to text search');
    }
    const lowerQuery = query.query.toLowerCase();
    entries = entries.filter(e =>
      e.title.toLowerCase().includes(lowerQuery) ||
      e.content.toLowerCase().includes(lowerQuery) ||
      e.tags.some(t => t.toLowerCase().includes(lowerQuery))
    );
  }

  // Apply filters
  if (query.filters) {
    if (query.filters.types?.length) {
      entries = entries.filter(e => query.filters!.types!.includes(e.type));
    }
    if (query.filters.departments?.length) {
      const deptNames = query.filters.departments as DepartmentName[];
      entries = entries.filter(e => e.departmentId && deptNames.includes(e.departmentId as DepartmentName));
    }
    if (query.filters.projects?.length) {
      entries = entries.filter(e => e.projectId && query.filters!.projects!.includes(e.projectId));
    }
    if (query.filters.authors?.length) {
      entries = entries.filter(e => query.filters!.authors!.includes(e.authorId));
    }
    if (query.filters.tags?.length) {
      entries = entries.filter(e => query.filters!.tags!.some(t => e.tags.includes(t)));
    }
    if (query.filters.dateRange) {
      const from = new Date(query.filters.dateRange.from).getTime();
      const to = new Date(query.filters.dateRange.to).getTime();
      entries = entries.filter(e => {
        const created = new Date(e.createdAt).getTime();
        return created >= from && created <= to;
      });
    }
  }

  // Sort by relevance (simple: newer first for now)
  entries.sort((a, b) => new Date(b.updatedAt).getTime() - new Date(a.updatedAt).getTime());

  const total = entries.length;
  const paginated = entries.slice(query.offset, query.offset + query.limit);

  return { entries: paginated, total };
}

export async function getMemoryByType(type: MemoryType, requesterId?: string): Promise<MemoryEntry[]> {
  return (await queryMemory({ query: '', filters: { types: [type] }, limit: 100, offset: 0, semanticSearch: false }, requesterId)).entries;
}

export async function getMemoryByProject(projectId: string, requesterId?: string): Promise<MemoryEntry[]> {
  return (await queryMemory({ query: '', filters: { projects: [projectId] }, limit: 100, offset: 0, semanticSearch: false }, requesterId)).entries;
}

export async function getMemoryByDepartment(departmentId: DepartmentName, requesterId?: string): Promise<MemoryEntry[]> {
  return (await queryMemory({ query: '', filters: { departments: [departmentId] }, limit: 100, offset: 0, semanticSearch: false }, requesterId)).entries;
}

export async function getRecentMemory(limit: number = 20, requesterId?: string): Promise<MemoryEntry[]> {
  return (await queryMemory({ query: '', limit, offset: 0, semanticSearch: false }, requesterId)).entries;
}

export async function getMemoryStats(): Promise<{
  total: number;
  byType: Record<MemoryType, number>;
  byAccessLevel: Record<string, number>;
  totalSizeKb: number;
}> {
  await ensureInitialized();
  const entries = Array.from(memoryCache.values());

  const byType: Record<MemoryType, number> = {
    fact: 0,
    decision: 0,
    process: 0,
    template: 0,
    knowledge: 0,
    meeting: 0,
    incident: 0
  };

  const byAccessLevel: Record<string, number> = {
    private: 0,
    department: 0,
    company: 0,
    public: 0
  };

  let totalSize = 0;

  for (const e of entries) {
    if (e.type in byType) byType[e.type as MemoryType]++;
    if (e.accessLevel in byAccessLevel) byAccessLevel[e.accessLevel] = (byAccessLevel[e.accessLevel] || 0) + 1;
    totalSize += JSON.stringify(e).length;
  }

  return {
    total: entries.length,
    byType,
    byAccessLevel,
    totalSizeKb: Math.round(totalSize / 1024)
  };
}

export async function linkMemoryEntries(entryId1: string, entryId2: string, linkType: string): Promise<void> {
  await ensureInitialized();
  const entry1 = memoryCache.get(entryId1);
  const entry2 = memoryCache.get(entryId2);

  if (!entry1 || !entry2) {
    throw new Error('One or both entries not found');
  }

  entry1.metadata = entry1.metadata || {};
  entry2.metadata = entry2.metadata || {};

  entry1.metadata.links = entry1.metadata.links || [];
  entry2.metadata.links = entry2.metadata.links || [];

  entry1.metadata.links.push({ targetId: entryId2, type: linkType });
  entry2.metadata.links.push({ targetId: entryId1, type: linkType });

  await saveEntry(entry1);
  await saveEntry(entry2);
}

export async function getLinkedEntries(entryId: string): Promise<Array<{ entry: MemoryEntry; linkType: string }>> {
  await ensureInitialized();
  const entry = memoryCache.get(entryId);
  if (!entry || !entry.metadata?.links) return [];

  const results = [];
  for (const link of entry.metadata.links) {
    const linked = memoryCache.get(link.targetId);
    if (linked) {
      results.push({ entry: linked, linkType: link.type });
    }
  }

  return results;
}