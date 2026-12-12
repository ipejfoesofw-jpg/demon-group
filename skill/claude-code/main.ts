/**
 * DEMON GROUP - Claude Code Platform Entry Point
 *
 * Main entry point for the DEMON GROUP skill when running in Claude Code.
 * Initializes all subsystems and provides CLI commands.
 */

import { Command } from 'commander';
import { loadConfig, getConfig, resetConfigCache, setLicense } from '../lib/config/loader.js';
import { createEmployee, getAllEmployees, getEmployee, getOrgChart } from '../lib/employee/registry.js';
import { getAllDepartments, syncDepartmentMembers, getDepartmentWithMembers } from '../lib/department/manager.js';
import { createProject, getAllProjects, getProjectWithTeam, createProjectFromTemplate } from '../lib/project/manager.js';
import { requestVerification, createMandatoryVerificationChain, getPendingVerifications, getVerificationStats } from '../lib/verification/engine.js';
import { createMemoryEntry, queryMemory, getRecentMemory, getMemoryStats } from '../lib/memory/store.js';
import { analyzeWorkforce, discoverCandidates, hireCandidate, autoHireForGaps, getHRStats } from '../lib/hr/recruiter.js';
import { hasPermission, requirePermission, getEffectivePermissions } from '../lib/permissions/rbac.js';
import { getAuditEvents, getAuditStats, exportAuditLog } from '../lib/audit/logger.js';
import { validateLicenseKey, generateDeviceId } from '../lib/config/validator.js';
import { getPlanSummary, getUpgradeMessage, isAtLeastPlan } from '../lib/licensing/enforcement.js';
import { createLicensingClient, type ActivationResult } from '../lib/licensing/client.js';
import type { LicenseBackendConfig } from '../lib/licensing/index.js';
import { fileURLToPath } from 'url';
import * as path from 'path';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const program = new Command();

program
  .name('demon-group')
  .description('DEMON GROUP - AI Company Operating System')
  .version('0.1.0');

let currentConfig: Awaited<ReturnType<typeof loadConfig>> | null = null;
let currentEmployeeId: string | null = null;

async function initialize(): Promise<void> {
  currentConfig = await loadConfig();

  // Auto-seed company if empty
  const employees = await getAllEmployees();
  if (employees.length === 0) {
    await seedCompany();
  }

  // Sync departments
  await syncDepartmentMembers();

  // Set current employee (CEO by default)
  const ceo = employees.find(e => e.role === 'ceo');
  if (ceo) {
    currentEmployeeId = ceo.id;
  }
}

async function seedCompany(): Promise<void> {
  console.log('[DEMON GROUP] Seeding initial company structure...');

  // Create CEO first
  const ceo = await createEmployee('ceo', { name: 'CEO' });
  console.log(`  Created CEO: ${ceo.name} (${ceo.id})`);

  // Create other executives
  const coo = await createEmployee('coo', { name: 'COO', managerId: ceo.id });
  const cto = await createEmployee('cto', { name: 'CTO', managerId: ceo.id });
  const cfo = await createEmployee('cfo', { name: 'CFO', managerId: ceo.id });
  console.log(`  Created executives: COO, CTO, CFO`);

  // Create VPs
  const vpEng = await createEmployee('vp-engineering', { name: 'VP Engineering', managerId: cto.id });
  const vpProd = await createEmployee('vp-product', { name: 'VP Product', managerId: ceo.id });
  console.log(`  Created VPs: Engineering, Product`);

  // Create department heads
  const engManager = await createEmployee('engineering-manager', { name: 'Engineering Manager', managerId: vpEng.id });
  const hrDirector = await createEmployee('hr-director', { name: 'HR Director', managerId: coo.id });
  const financeDirector = await createEmployee('finance-director', { name: 'Finance Director', managerId: cfo.id });
  const verificationLead = await createEmployee('verification-lead', { name: 'Verification Lead', managerId: cto.id });
  const projectManager = await createEmployee('project-manager', { name: 'Project Manager', managerId: coo.id });
  console.log(`  Created department heads: Engineering, HR, Finance, Verification, PMO`);

  // Create individual contributors
  await createEmployee('senior-engineer', { name: 'Senior Engineer', managerId: engManager.id });
  await createEmployee('engineer', { name: 'Engineer', managerId: engManager.id });
  await createEmployee('junior-engineer', { name: 'Junior Engineer', managerId: engManager.id });
  await createEmployee('recruiter', { name: 'Recruiter', managerId: hrDirector.id });
  await createEmployee('verification-engineer', { name: 'Verification Engineer', managerId: verificationLead.id });
  console.log(`  Created individual contributors`);

  // Create initial project
  const project = await createProject(
    'DEMON GROUP Platform',
    'Core platform development for DEMON GROUP skill',
    'engineering',
    ceo.id,
    { templateId: 'standard', visibility: 'company' }
  );
  console.log(`  Created initial project: ${project.name} (${project.id})`);

  console.log('[DEMON GROUP] Company seeded successfully!');
}

// ============================================
// License Commands
// ============================================

const licenseCmd = program.command('license').description('License management');

licenseCmd.command('activate <key>')
  .description('Activate license key with backend server')
  .option('--server <url>', 'License server URL (overrides DEMON_GROUP_LICENSE_API)')
  .action(async (key: string, opts: { server?: string }) => {
    if (!validateLicenseKey(key)) {
      console.error('Invalid license key format. Expected: dg_[a-zA-Z0-9]{32}');
      process.exit(1);
    }

    const clientConfig = opts.server ? { apiBaseUrl: opts.server } : {};
    const client = createLicensingClient('claude-code', clientConfig);

    console.log(`Activating license: ${key}`);
    console.log(`Device ID: ${client.getDeviceId()}`);
    console.log('Connecting to license server...');

    const result = await client.activate(key);

    if (result.success && result.license && result.entitlements) {
      console.log('✓ License activated successfully');
      console.log(`  Plan: ${result.license.plan}`);
      console.log(`  Device: ${result.device?.deviceId || client.getDeviceId()}`);
      console.log(`  Expires: ${result.license.expiresAt || 'Never'}`);
      if (result.offlineToken) {
        console.log('  Offline token: saved for offline use');
      }

      // Convert Entitlements to LicenseFeatures (use server-provided limits directly)
      const ent = result.entitlements;
      const licenseFeatures = {
        maxEmployees: ent.maxEmployees,
        maxDepartments: ent.maxDepartments,
        maxProjects: ent.maxProjects,
        maxAgentUsagePerMonth: ent.maxAgentUsagePerMonth ?? ent.maxEmployees * 1000,
        hrEnabled: ent.advancedFeatures.includes('hr-recruitment'),
        verificationEnabled: ent.verificationTypes.length > 0,
        integrations: ent.apiAccess ? ['api'] : [],
        apiAccess: ent.apiAccess
      };

      // Update local config
      await setLicense({
        key,
        plan: result.license.plan,
        deviceId: result.device?.deviceId || client.getDeviceId(),
        expiresAt: result.license.expiresAt || new Date(Date.now() + 30 * 24 * 60 * 60 * 1000).toISOString(),
        features: licenseFeatures,
        status: 'active',
        activatedAt: new Date().toISOString()
      });
    } else {
      console.error('✗ Activation failed:', result.error || 'Unknown error');
      if (result.errorCode) {
        console.error(`  Error code: ${result.errorCode}`);
      }
      process.exit(1);
    }
  });

licenseCmd.command('validate [key]')
  .description('Validate current license with backend server')
  .option('--server <url>', 'License server URL (overrides DEMON_GROUP_LICENSE_API)')
  .option('--force', 'Force refresh (bypass cache)')
  .action(async (key: string | undefined, opts: { server?: string; force?: boolean }) => {
    const config = getConfig();
    const licenseKey = key || config.license.key;

    if (!licenseKey) {
      console.error('No license key provided or configured');
      process.exit(1);
    }

    const clientConfig = opts.server ? { apiBaseUrl: opts.server } : {};
    const client = createLicensingClient('claude-code', clientConfig);

    console.log(`Validating license: ${licenseKey}`);
    console.log(`Device ID: ${client.getDeviceId()}`);

    const result = await client.validate(licenseKey, opts.force);

    if (result.valid) {
      console.log('✓ License is valid');
      console.log(`  Plan: ${result.license?.plan || 'unknown'}`);
      console.log(`  Status: ${result.license?.status || 'active'}`);
      console.log(`  Device: ${result.device?.deviceId || client.getDeviceId()}`);
      console.log(`  Expires: ${result.license?.expiresAt || 'Never'}`);
      if (result.offline) {
        console.log('  Mode: Offline (cached)');
      }
    } else {
      console.error('✗ License validation failed:', result.error);
      if (result.errorCode) {
        console.error(`  Error code: ${result.errorCode}`);
      }
      if (result.offline) {
        console.error('  Mode: Offline validation');
      }
      process.exit(1);
    }
  });

licenseCmd.command('status')
  .description('Show license status (local config)')
  .action(() => {
    const config = getConfig();
    console.log('License Status (Local):');
    console.log(`  Key: ${config.license.key || 'Not set'}`);
    console.log(`  Plan: ${config.license.plan}`);
    console.log(`  Device: ${config.license.deviceId}`);
    console.log(`  Expires: ${config.license.expiresAt || 'Never'}`);
    console.log(`  Status: ${config.license.status || 'unknown'}`);
    console.log('\nFeatures:');
    for (const [k, v] of Object.entries(config.license.features)) {
      console.log(`  ${k}: ${v}`);
    }
  });

licenseCmd.command('deactivate [key]')
  .description('Deactivate license on current device')
  .option('--server <url>', 'License server URL (overrides DEMON_GROUP_LICENSE_API)')
  .action(async (key: string | undefined, opts: { server?: string }) => {
    const config = getConfig();
    const licenseKey = key || config.license.key;

    if (!licenseKey) {
      console.error('No license key provided or configured');
      process.exit(1);
    }

    const clientConfig = opts.server ? { apiBaseUrl: opts.server } : {};
    const client = createLicensingClient('claude-code', clientConfig);

    console.log(`Deactivating license: ${licenseKey}`);
    console.log(`Device ID: ${client.getDeviceId()}`);

    const success = await client.deactivate(licenseKey);

    if (success) {
      console.log('✓ License deactivated successfully');
      // Clear local license - set to free plan with empty key
      const freeFeatures = {
        maxEmployees: 3,
        maxDepartments: 3,
        maxProjects: 1,
        maxAgentUsagePerMonth: 1000,
        hrEnabled: false,
        verificationEnabled: true,
        integrations: [],
        apiAccess: false
      };
      await setLicense({
        key: '',
        plan: 'free',
        deviceId: config.license.deviceId,
        expiresAt: new Date().toISOString(),
        features: freeFeatures,
        status: 'expired'
      });
    } else {
      console.error('✗ Deactivation failed');
      process.exit(1);
    }
  });

licenseCmd.command('usage [key]')
  .description('Show license usage statistics')
  .option('--server <url>', 'License server URL (overrides DEMON_GROUP_LICENSE_API)')
  .action(async (key: string | undefined, opts: { server?: string }) => {
    const config = getConfig();
    const licenseKey = key || config.license.key;

    if (!licenseKey) {
      console.error('No license key provided or configured');
      process.exit(1);
    }

    const clientConfig = opts.server ? { apiBaseUrl: opts.server } : {};
    const client = createLicensingClient('claude-code', clientConfig);

    console.log(`Fetching usage for: ${licenseKey}`);

    const usage = await client.getUsageStats(licenseKey);

    if (usage) {
      console.log('\nUsage Statistics:');
      console.log(`  Employees: ${usage.employees} / ${usage.limits.maxEmployees}`);
      console.log(`  Projects: ${usage.projects} / ${usage.limits.maxProjects}`);
      console.log(`  Departments: ${usage.departments} / ${usage.limits.maxDepartments}`);
      console.log(`  Memory Entries: ${usage.memoryEntries} / ${usage.limits.maxMemoryEntries}`);
      console.log(`  Devices: ${usage.devices}`);
    } else {
      console.log('Usage data not available (server may not support this endpoint)');
    }
  });

licenseCmd.command('device')
  .description('Show device ID')
  .action(() => {
    const config = getConfig();
    console.log(`Device ID: ${config.license.deviceId || generateDeviceId()}`);
  });

licenseCmd.command('plan')
  .description('Show plan summary and upgrade options')
  .action(() => {
    const config = getConfig();
    const summary = getPlanSummary();

    console.log(`Current Plan: ${summary.plan}`);
    console.log('\nLimits:');
    for (const [k, v] of Object.entries(summary.limits)) {
      console.log(`  ${k}: ${v}`);
    }

    console.log('\nFeatures:');
    for (const [k, v] of Object.entries(summary.features)) {
      console.log(`  ${k}: ${v ? 'Enabled' : 'Disabled'}`);
    }

    // Show next plan upgrade info
    const planOrder = ['free', 'starter', 'pro', 'ultra', 'max'] as const;
    const currentIndex = planOrder.indexOf(summary.plan);
    if (currentIndex < planOrder.length - 1) {
      const nextPlan = planOrder[currentIndex + 1];
      console.log('\nUpgrade Path:');
      console.log(`  Next: ${nextPlan}`);
      console.log(`  Message: ${getUpgradeMessage('apiAccess')}`);
    }
  });

licenseCmd.command('server')
  .description('Start licensing backend server')
  .option('-p, --port <port>', 'Port to listen on', '3001')
  .option('-h, --host <host>', 'Host to bind to', '0.0.0.0')
  .option('--db <path>', 'Database path (SQLite file or PostgreSQL URL)')
  .option('--signing-secret <secret>', 'Signing secret for tokens')
  .option('--stripe-secret <secret>', 'Stripe webhook secret')
  .option('--stripe-endpoint <path>', 'Stripe webhook endpoint path', '/webhook/stripe')
  .option('--paddle-secret <secret>', 'Paddle webhook secret')
  .option('--paddle-endpoint <path>', 'Paddle webhook endpoint path', '/webhook/paddle')
  .option('--cors-origin <origin>', 'CORS allowed origin', '*')
  .action(async (opts) => {
    const { createLicenseServer } = await import('../lib/licensing/server.js');

    const config: LicenseBackendConfig = {
      port: parseInt(opts.port),
      host: opts.host,
      database: {
        type: opts.db?.startsWith('postgres') ? 'postgres' : 'sqlite',
        ...(opts.db?.startsWith('postgres') ? { connectionString: opts.db } : { path: opts.db || '.demon-group/licensing.db' })
      },
      signing: {
        secret: opts.signingSecret || 'dev-secret-change-in-production',
        algorithm: 'HS256'
      },
      rateLimit: {
        windowMs: 60000,
        maxRequests: 100
      },
      webhooks: {
        ...(opts.stripeSecret ? {
          stripe: {
            secret: opts.stripeSecret,
            endpoint: opts.stripeEndpoint
          }
        } : {}),
        ...(opts.paddleSecret ? {
          paddle: {
            publicKey: opts.paddleSecret,
            endpoint: opts.paddleEndpoint
          }
        } : {})
      },
      cors: {
        origin: opts.corsOrigin,
        credentials: true
      }
    };

    console.log('[DEMON GROUP Licensing] Starting server...');
    console.log(`  Host: ${config.host}`);
    console.log(`  Port: ${config.port}`);
    console.log(`  Database: ${config.database.type === 'postgres' ? 'PostgreSQL' : 'SQLite'} (${config.database.path || config.database.connectionString})`);

    const { server, start, stop } = await createLicenseServer(config);

    // Handle graceful shutdown
    process.on('SIGINT', async () => {
      console.log('\n[DEMON GROUP Licensing] Shutting down...');
      await stop();
      process.exit(0);
    });
    process.on('SIGTERM', async () => {
      console.log('\n[DEMON GROUP Licensing] Shutting down...');
      await stop();
      process.exit(0);
    });

    await start();
    console.log('[DEMON GROUP Licensing] Server ready');
  });

// ============================================
// Employee Commands
// ============================================

const employeeCmd = program.command('employee').alias('emp').description('Employee management');

employeeCmd.command('list')
  .description('List all employees')
  .option('-d, --department <dept>', 'Filter by department')
  .option('-r, --role <role>', 'Filter by role')
  .action(async (opts) => {
    let employees = await getAllEmployees();

    if (opts.department) employees = employees.filter(e => e.department === opts.department);
    if (opts.role) employees = employees.filter(e => e.role === opts.role);

    console.log('Employees:');
    for (const e of employees) {
      console.log(`  ${e.name} (${e.role}) - ${e.department} - ${e.status} - ${e.id.slice(0,8)}`);
    }
    console.log(`\nTotal: ${employees.length}`);
  });

employeeCmd.command('show <id>')
  .description('Show employee details')
  .action(async (id: string) => {
    const emp = await getEmployee(id);
    if (!emp) {
      console.error('Employee not found');
      process.exit(1);
    }

    const manager = emp.managerId ? await getEmployee(emp.managerId) : null;
    console.log(`Employee: ${emp.name}`);
    console.log(`  ID: ${emp.id}`);
    console.log(`  Email: ${emp.email}`);
    console.log(`  Role: ${emp.role} (${emp.title})`);
    console.log(`  Department: ${emp.department}`);
    console.log(`  Status: ${emp.status}`);
    console.log(`  Hired: ${emp.hiredAt}`);
    console.log(`  Manager: ${manager?.name || emp.managerId || 'None'}`);
    console.log(`  Reports: ${emp.directReports.length}`);
    console.log('\nSkills:');
    for (const s of emp.skills) {
      console.log(`  ${s.name} (${s.category}) - Level ${s.proficiency} ${s.verified ? '✓' : ''}`);
    }
    console.log('\nWork History:');
    for (const w of emp.workHistory) {
      console.log(`  ${w.projectName} (${w.role}) - ${w.startDate} to ${w.endDate || 'present'}`);
    }
  });

employeeCmd.command('create <role>')
  .description('Create employee from role template')
  .option('-n, --name <name>', 'Employee name')
  .option('-m, --manager <id>', 'Manager employee ID')
  .action(async (role: string, opts) => {
    const emp = await createEmployee(role as any, { name: opts.name, managerId: opts.manager });
    console.log(`Created ${emp.role}: ${emp.name} (${emp.id})`);
  });

employeeCmd.command('org-chart')
  .description('Show organizational chart')
  .action(async () => {
    const chart = await getOrgChart();
    console.log('Organizational Chart:');
    for (const [id, { employee, reports }] of Object.entries(chart)) {
      const indent = employee.managerId ? '  ' : '';
      console.log(`${indent}${employee.name} (${employee.role})`);
      for (const report of reports) {
        console.log(`${indent}  └─ ${report.name} (${report.role})`);
      }
    }
  });

// ============================================
// Department Commands
// ============================================

const deptCmd = program.command('department').alias('dept').description('Department management');

deptCmd.command('list')
  .description('List all departments')
  .action(async () => {
    const depts = await getAllDepartments();
    for (const d of depts) {
      console.log(`${d.displayName} (${d.name}) - ${d.members.length} members`);
      for (const kpi of d.kpis) {
        console.log(`  ${kpi.name}: ${kpi.current}/${kpi.target} ${kpi.unit} (${kpi.frequency})`);
      }
    }
  });

deptCmd.command('show <name>')
  .description('Show department with members')
  .action(async (name: string) => {
    const { department, members } = await getDepartmentWithMembers(name as any);
    console.log(`Department: ${department.displayName}`);
    console.log(`  Members: ${members.length}`);
    for (const m of members) {
      console.log(`  ${m.name} (${m.role}) - ${m.title}`);
    }
    console.log('\nKPIs:');
    for (const kpi of department.kpis) {
      console.log(`  ${kpi.name}: ${kpi.current}/${kpi.target} ${kpi.unit}`);
    }
  });

// ============================================
// Project Commands
// ============================================

const projectCmd = program.command('project').alias('proj').description('Project management');

projectCmd.command('list')
  .description('List projects')
  .option('-s, --status <status>', 'Filter by status')
  .option('-d, --department <dept>', 'Filter by department')
  .action(async (opts) => {
    const projects = await getAllProjects(opts);
    console.log('Projects:');
    for (const p of projects) {
      console.log(`  ${p.name} [${p.status}] - ${p.departmentId} - ${p.teamMembers.length} members - ${p.id.slice(0,8)}`);
    }
  });

projectCmd.command('create')
  .description('Create new project')
  .requiredOption('-n, --name <name>', 'Project name')
  .requiredOption('-d, --description <desc>', 'Description')
  .requiredOption('--dept <dept>', 'Department')
  .requiredOption('--owner <id>', 'Owner employee ID')
  .option('--template <id>', 'Template ID')
  .option('--visibility <vis>', 'Visibility (private|department|company|public)')
  .action(async (opts) => {
    const project = await createProject(opts.name, opts.description, opts.dept as any, opts.owner, {
      templateId: opts.template,
      visibility: opts.visibility as any
    });
    console.log(`Created project: ${project.name} (${project.id})`);
  });

projectCmd.command('show <id>')
  .description('Show project with team')
  .action(async (id: string) => {
    const { project, team } = await getProjectWithTeam(id);
    console.log(`Project: ${project.name}`);
    console.log(`  Status: ${project.status}`);
    console.log(`  Department: ${project.departmentId}`);
    console.log(`  Owner: ${(await getEmployee(project.ownerId))?.name}`);
    console.log(`  Team (${team.length}):`);
    for (const m of team) {
      if (m.employee) {
        console.log(`  ${m.employee.name} (${m.role}) - ${m.allocationPercent}%`);
      }
    }
  });

projectCmd.command('templates')
  .description('List project templates')
  .action(async () => {
    const { getProjectTemplates } = await import('../lib/project/manager.js');
    const templates = await getProjectTemplates();
    for (const t of templates) {
      console.log(`${t.id}: ${t.name} - ${t.description} (${t.estimatedDurationDays} days)`);
    }
  });

// ============================================
// Verification Commands
// ============================================

const verifyCmd = program.command('verify').description('Verification management');

verifyCmd.command('request')
  .description('Request verification')
  .requiredOption('-p, --project <id>', 'Project ID')
  .requiredOption('-t, --type <type>', 'Verification type')
  .requiredOption('-r, --requester <id>', 'Requester employee ID')
  .option('--task <id>', 'Task ID')
  .action(async (opts) => {
    const verification = await requestVerification(
      opts.project,
      opts.type as any,
      opts.requester,
      opts.task
    );
    console.log(`Verification requested: ${verification.id}`);
    console.log(`Type: ${verification.type}`);
    console.log(`Assigned to: ${verification.assignedTo.join(', ')}`);
    console.log(`Deadline: ${verification.deadline}`);
  });

verifyCmd.command('chain')
  .description('Create mandatory verification chain (code-review + security-audit + adversarial-review)')
  .requiredOption('-p, --project <id>', 'Project ID')
  .requiredOption('-r, --requester <id>', 'Requester employee ID')
  .action(async (opts) => {
    const verifications = await createMandatoryVerificationChain(opts.project, opts.requester);
    console.log(`Created ${verifications.length} verifications:`);
    for (const v of verifications) {
      console.log(`  ${v.type}: ${v.id} (deadline: ${v.deadline})`);
    }
  });

verifyCmd.command('pending')
  .description('Show pending verifications')
  .action(async () => {
    const pending = await getPendingVerifications();
    console.log(`Pending verifications: ${pending.length}`);
    for (const v of pending) {
      console.log(`  ${v.id} [${v.type}] - ${v.status} - assigned: ${v.assignedTo.length} - deadline: ${v.deadline}`);
    }
  });

verifyCmd.command('stats')
  .description('Show verification statistics')
  .action(async () => {
    const stats = await getVerificationStats();
    console.log('Verification Statistics:');
    console.log(`  Total: ${stats.total}`);
    console.log(`  Overdue: ${stats.overdue}`);
    console.log(`  Avg Turnaround: ${stats.avgTurnaroundHours.toFixed(1)} hours`);
    console.log('\nBy Status:');
    for (const [k, v] of Object.entries(stats.byStatus)) console.log(`  ${k}: ${v}`);
    console.log('\nBy Type:');
    for (const [k, v] of Object.entries(stats.byType)) console.log(`  ${k}: ${v}`);
  });

// ============================================
// Memory Commands
// ============================================

const memoryCmd = program.command('memory').alias('mem').description('Company memory');

memoryCmd.command('create')
  .description('Create memory entry')
  .requiredOption('-t, --type <type>', 'Memory type')
  .requiredOption('--title <title>', 'Title')
  .requiredOption('--content <content>', 'Content')
  .requiredOption('--author <id>', 'Author employee ID')
  .option('--tags <tags>', 'Comma-separated tags')
  .option('--dept <dept>', 'Department')
  .option('--project <id>', 'Project ID')
  .option('--access <level>', 'Access level (private|department|company|public)')
  .action(async (opts) => {
    const entry = await createMemoryEntry(
      opts.type as any,
      opts.title,
      opts.content,
      opts.author,
      {
        tags: opts.tags?.split(','),
        departmentId: opts.dept,
        projectId: opts.project,
        accessLevel: opts.access as any
      }
    );
    console.log(`Created memory entry: ${entry.id}`);
  });

memoryCmd.command('search')
  .description('Search memory')
  .option('-q, --query <query>', 'Search query')
  .option('-t, --type <type>', 'Filter by type')
  .option('--dept <dept>', 'Filter by department')
  .option('--project <id>', 'Filter by project')
  .option('-l, --limit <n>', 'Limit results', '20')
  .action(async (opts: { query?: string; type?: string; dept?: string; project?: string; limit?: string }) => {
    const filters: any = {};
    if (opts.type) filters.types = [opts.type];
    if (opts.dept) filters.departments = [opts.dept];
    if (opts.project) filters.projects = [opts.project];

    const { entries, total } = await queryMemory({
      query: opts.query || '',
      filters: Object.keys(filters).length > 0 ? filters : undefined,
      limit: parseInt(opts.limit || '20'),
      offset: 0,
      semanticSearch: false
    });

    console.log(`Found ${total} entries:`);
    for (const e of entries) {
      console.log(`  [${e.type}] ${e.title} - ${e.authorId.slice(0,8)} - ${e.createdAt}`);
      console.log(`    ${e.content.slice(0,100)}...`);
    }
  });

memoryCmd.command('recent')
  .description('Show recent memory entries')
  .option('-l, --limit <n>', 'Limit', '20')
  .action(async (opts) => {
    const entries = await getRecentMemory(parseInt(opts.limit));
    for (const e of entries) {
      console.log(`  [${e.type}] ${e.title} - ${e.authorId.slice(0,8)} - ${e.createdAt}`);
    }
  });

memoryCmd.command('stats')
  .description('Show memory statistics')
  .action(async () => {
    const stats = await getMemoryStats();
    console.log('Memory Statistics:');
    console.log(`  Total entries: ${stats.total}`);
    console.log(`  Total size: ${stats.totalSizeKb} KB`);
    console.log('\nBy Type:');
    for (const [k, v] of Object.entries(stats.byType)) console.log(`  ${k}: ${v}`);
    console.log('\nBy Access:');
    for (const [k, v] of Object.entries(stats.byAccessLevel)) console.log(`  ${k}: ${v}`);
  });

// ============================================
// HR Commands
// ============================================

const hrCmd = program.command('hr').description('HR and recruitment');

hrCmd.command('analyze')
  .description('Analyze workforce for skill gaps and hiring needs')
  .action(async () => {
    const { skillGaps, trainingRecommendations, hiringRecommendations } = await analyzeWorkforce();

    console.log('Workforce Analysis:');
    console.log(`\nSkill Gaps (${skillGaps.length}):`);
    for (const g of skillGaps) {
      console.log(`  ${g.skill} (${g.category}) - Need ${g.requiredProficiency}, have ${g.currentMaxProficiency} - ${g.priority}`);
    }

    console.log(`\nTraining Recommendations (${trainingRecommendations.length}):`);
    for (const t of trainingRecommendations) {
      console.log(`  ${t.skill} for ${t.employeeId.slice(0,8)} - ${t.currentProficiency}→${t.targetProficiency} (${t.priority})`);
    }

    console.log(`\nHiring Recommendations (${hiringRecommendations.length}):`);
    for (const h of hiringRecommendations) {
      console.log(`  ${h.role} - ${h.priority}: ${h.reason}`);
    }
  });

hrCmd.command('discover')
  .description('Discover candidates for role')
  .requiredOption('-r, --role <role>', 'Role to hire for')
  .option('-l, --limit <n>', 'Limit', '5')
  .action(async (opts) => {
    const candidates = await discoverCandidates(opts.role as any, { limit: parseInt(opts.limit) });
    console.log(`Found ${candidates.length} candidates for ${opts.role}:`);
    for (const c of candidates) {
      console.log(`  ${c.name} - Score: ${c.matchScore} - ${c.email}`);
    }
  });

hrCmd.command('hire')
  .description('Hire a candidate')
  .requiredOption('-c, --candidate <id>', 'Candidate ID')
  .requiredOption('-m, --manager <id>', 'Hiring manager ID')
  .action(async (opts) => {
    const result = await hireCandidate(opts.candidate, opts.manager);
    if (result) {
      console.log(`Hired: ${result.employee.name} (${result.employee.id}) as ${result.employee.title}`);
    }
  });

hrCmd.command('auto-hire')
  .description('Auto-hire for critical gaps')
  .action(async () => {
    const { hired, failed } = await autoHireForGaps();
    console.log(`Hired: ${hired.length}`);
    for (const e of hired) console.log(`  ${e.name} (${e.role})`);
    console.log(`Failed: ${failed.length}`);
    for (const f of failed) console.log(`  ${f}`);
  });

hrCmd.command('stats')
  .description('Show HR statistics')
  .action(async () => {
    const stats = await getHRStats();
    console.log('HR Statistics:');
    console.log(`  Total Employees: ${stats.totalEmployees}`);
    console.log(`  Open Positions: ${stats.openPositions}`);
    console.log(`  Candidates in Pipeline: ${stats.candidatesInPipeline}`);
    console.log(`  Skill Gaps: ${stats.skillGaps}`);
    console.log(`  Training Recommendations: ${stats.trainingRecommendations}`);
    console.log('\nBy Department:');
    for (const [k, v] of Object.entries(stats.byDepartment)) if (v > 0) console.log(`  ${k}: ${v}`);
    console.log('\nBy Role:');
    for (const [k, v] of Object.entries(stats.byRole)) console.log(`  ${k}: ${v}`);
  });

// ============================================
// Permission Commands
// ============================================

const permCmd = program.command('permission').alias('perm').description('Permission management');

permCmd.command('check')
  .description('Check permission')
  .requiredOption('-e, --employee <id>', 'Employee ID')
  .requiredOption('-r, --resource <resource>', 'Resource')
  .requiredOption('-a, --action <action>', 'Action')
  .option('-s, --scope <scope>', 'Scope (own|department|company|global)', 'own')
  .action(async (opts) => {
    const allowed = await hasPermission(opts.employee, opts.resource as any, opts.action as any, opts.scope as any);
    console.log(`Permission: ${allowed ? 'GRANTED' : 'DENIED'}`);
  });

permCmd.command('effective <employeeId>')
  .description('Show effective permissions for employee')
  .action(async (employeeId: string) => {
    const emp = await getEmployee(employeeId);
    if (!emp) {
      console.error('Employee not found');
      process.exit(1);
    }

    const perms = getEffectivePermissions(emp);
    console.log(`Effective permissions for ${emp.name} (${emp.role}):`);
    for (const p of perms) {
      console.log(`  ${p.resource}: ${p.actions.join(', ')} [${p.scope}]`);
    }
  });

// ============================================
// Audit Commands
// ============================================

const auditCmd = program.command('audit').description('Audit log');

auditCmd.command('list')
  .description('List audit events')
  .option('--actor <id>', 'Filter by actor')
  .option('--action <action>', 'Filter by action')
  .option('--resource <type>', 'Filter by resource type')
  .option('--result <result>', 'Filter by result (success|failure|partial)')
  .option('-l, --limit <n>', 'Limit', '50')
  .action(async (opts) => {
    const { events, total } = await getAuditEvents({
      actorId: opts.actor,
      action: opts.action,
      resourceType: opts.resource,
      result: opts.result as any,
      limit: parseInt(opts.limit)
    });

    console.log(`Audit Events (${total} total):`);
    for (const e of events) {
      console.log(`  [${e.timestamp}] ${e.actorId} (${e.actorType}) - ${e.action} - ${e.resourceType}:${e.resourceId} - ${e.result}`);
    }
  });

auditCmd.command('stats')
  .description('Show audit statistics')
  .action(async () => {
    const stats = await getAuditStats();
    console.log('Audit Statistics:');
    console.log(`  Total Events: ${stats.totalEvents}`);
    console.log(`  Recent Failures (24h): ${stats.recentFailures}`);
    console.log('\nBy Actor Type:');
    for (const [k, v] of Object.entries(stats.byActorType)) console.log(`  ${k}: ${v}`);
    console.log('\nBy Result:');
    for (const [k, v] of Object.entries(stats.byResult)) console.log(`  ${k}: ${v}`);
    console.log('\nBy Resource:');
    for (const [k, v] of Object.entries(stats.byResourceType).sort((a,b) => b[1]-a[1]).slice(0,20)) console.log(`  ${k}: ${v}`);
  });

auditCmd.command('export')
  .description('Export audit log')
  .option('-f, --format <fmt>', 'Format (json|csv)', 'json')
  .option('-o, --output <file>', 'Output file')
  .action(async (opts) => {
    const data = await exportAuditLog(opts.format as any);
    if (opts.output) {
      await (await import('fs/promises')).writeFile(opts.output, data);
      console.log(`Exported to ${opts.output}`);
    } else {
      console.log(data);
    }
  });

// ============================================
// Config Commands
// ============================================

const configCmd = program.command('config').description('Configuration');

configCmd.command('show')
  .description('Show current configuration')
  .action(() => {
    const config = getConfig();
    console.log(JSON.stringify(config, null, 2));
  });

configCmd.command('validate')
  .description('Validate configuration')
  .action(async () => {
    const { validateConfig } = await import('../lib/config/validator.js');
    const config = getConfig();
    const result = await validateConfig(config);
    if (result.valid) {
      console.log('Configuration valid ✓');
    } else {
      console.error('Configuration invalid:');
      for (const err of result.errors) console.error(`  ${err}`);
      process.exit(1);
    }
  });

// ============================================
// Main
// ============================================

program
  .command('init')
  .description('Initialize DEMON GROUP in current directory')
  .action(async () => {
    await initialize();
    console.log('DEMON GROUP initialized!');
    console.log(`Company: ${currentConfig?.company.name}`);
    console.log(`Plan: ${currentConfig?.license.plan}`);
    console.log(`Employees: ${(await getAllEmployees()).length}`);
  });

program
  .command('status')
  .description('Show system status')
  .action(async () => {
    const config = getConfig();
    const employees = await getAllEmployees();
    const projects = await getAllProjects();
    const { total: memTotal } = await getMemoryStats();
    const { totalEvents } = await getAuditStats();

    console.log('DEMON GROUP Status:');
    console.log(`  Company: ${config.company.name} (${config.company.size})`);
    console.log(`  Plan: ${config.license.plan}`);
    console.log(`  Platform: ${config.platform.name} v${config.platform.version}`);
    console.log(`\nEmployees: ${employees.length} (${config.license.features.maxEmployees} max)`);
    console.log(`Projects: ${projects.filter(p => p.status !== 'archived').length} (${config.license.features.maxProjects} max)`);
    console.log(`Memory Entries: ${memTotal}`);
    console.log(`Audit Events: ${totalEvents}`);
  });

// Parse and run
await initialize();
program.parseAsync(process.argv).catch(console.error);