/**
 * DEMON GROUP - Owner Admin Dashboard
 * Private administration panel for managing customers, licenses, and free access.
 */

import express, { Request, Response, NextFunction } from 'express';
import session from 'express-session';
import cookieParser from 'cookie-parser';
import cors from 'cors';
import bcrypt from 'bcryptjs';
import Database from 'better-sqlite3';
import { fileURLToPath } from 'url';
import { dirname, join, resolve } from 'path';
import { existsSync, mkdirSync } from 'fs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);

// Extend Express Session type
declare module 'express-session' {
  interface SessionData {
    userId: number;
    username: string;
    role: string;
  }
}

interface AdminUser {
  id: number;
  username: string;
  password_hash: string;
  email: string;
  role: 'owner' | 'admin';
  created_at: string;
  last_login_at: string | null;
}

interface Customer {
  id: string;
  email: string;
  name: string;
  company_name: string | null;
  created_at: string;
  status: string;
  notes: string | null;
}

interface License {
  key: string;
  plan: string;
  status: string;
  customer_id: string;
  issued_at: string;
  expires_at: string | null;
  revoked_at: string | null;
  device_id: string | null;
  device_activated_at: string | null;
  is_free_trial: number;
  free_trial_expires_at: string | null;
}

interface FreeAccessGrant {
  id: number;
  license_key: string;
  granted_by: string;
  granted_to_email: string;
  granted_to_name: string;
  reason: string;
  notes: string | null;
  granted_at: string;
  expires_at: string;
  used: number;
  used_at: string | null;
}

interface DashboardStats {
  totalCustomers: number;
  activeLicenses: number;
  freeTrialsActive: number;
  freeTrialsGranted: number;
  revenueEstimate: number;
  planDistribution: Record<string, number>;
}

const app = express();
const PORT = process.env.ADMIN_PORT || 3001;
const ADMIN_DB_PATH = process.env.ADMIN_DB_PATH || resolve(process.cwd(), '.demon-group', 'admin.db');
const SESSION_SECRET = process.env.ADMIN_SESSION_SECRET || 'dev-admin-secret-change-in-production';
const LICENSING_API_URL = process.env.LICENSING_API_URL || 'http://localhost:3000';

// Ensure database directory exists
const dbDir = dirname(ADMIN_DB_PATH);
if (!existsSync(dbDir)) {
  mkdirSync(dbDir, { recursive: true });
}

// Initialize admin database
const adminDb = new Database(ADMIN_DB_PATH);
adminDb.pragma('journal_mode = WAL');
adminDb.pragma('foreign_keys = ON');

initializeDatabase();

function initializeDatabase(): void {
  // Admin users table
  adminDb.exec(`
    CREATE TABLE IF NOT EXISTS admin_users (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      username TEXT UNIQUE NOT NULL,
      password_hash TEXT NOT NULL,
      email TEXT UNIQUE NOT NULL,
      role TEXT NOT NULL DEFAULT 'admin',
      created_at TEXT NOT NULL DEFAULT (datetime('now')),
      last_login_at TEXT
    )
  `);

  // Customers table (mirror from licensing backend)
  adminDb.exec(`
    CREATE TABLE IF NOT EXISTS customers (
      id TEXT PRIMARY KEY,
      email TEXT UNIQUE NOT NULL,
      name TEXT NOT NULL,
      company_name TEXT,
      created_at TEXT NOT NULL,
      status TEXT NOT NULL DEFAULT 'active',
      notes TEXT
    )
  `);

  // Licenses table (mirror from licensing backend)
  adminDb.exec(`
    CREATE TABLE IF NOT EXISTS licenses (
      key TEXT PRIMARY KEY,
      plan TEXT NOT NULL,
      status TEXT NOT NULL,
      customer_id TEXT NOT NULL,
      issued_at TEXT NOT NULL,
      expires_at TEXT,
      revoked_at TEXT,
      device_id TEXT,
      device_activated_at TEXT,
      is_free_trial INTEGER NOT NULL DEFAULT 0,
      free_trial_expires_at TEXT
    )
  `);

  // Free access grants table
  adminDb.exec(`
    CREATE TABLE IF NOT EXISTS free_access_grants (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      license_key TEXT NOT NULL,
      granted_by TEXT NOT NULL,
      granted_to_email TEXT NOT NULL,
      granted_to_name TEXT NOT NULL,
      reason TEXT NOT NULL,
      notes TEXT,
      granted_at TEXT NOT NULL DEFAULT (datetime('now')),
      expires_at TEXT NOT NULL,
      used INTEGER NOT NULL DEFAULT 0,
      used_at TEXT
    )
  `);

  // Create default owner account if none exists
  const owner = adminDb.prepare("SELECT * FROM admin_users WHERE role = 'owner'").get() as AdminUser | undefined;
  if (!owner) {
    const passwordHash = bcrypt.hashSync('demo123', 10); // Change in production!
    adminDb.prepare(`
      INSERT INTO admin_users (username, password_hash, email, role)
      VALUES (?, ?, ?, 'owner')
    `).run('owner', passwordHash, 'owner@demon-group.local');
    console.log('[Admin Dashboard] Created default owner account (username: owner, password: demo123)');
  }

  // Create indexes
  adminDb.exec(`
    CREATE INDEX IF NOT EXISTS idx_licenses_customer ON licenses(customer_id);
    CREATE INDEX IF NOT EXISTS idx_licenses_plan ON licenses(plan);
    CREATE INDEX IF NOT EXISTS idx_licenses_status ON licenses(status);
    CREATE INDEX IF NOT EXISTS idx_free_grants_email ON free_access_grants(granted_to_email);
    CREATE INDEX IF NOT EXISTS idx_free_grants_used ON free_access_grants(used);
  `);
}

// Sync with licensing backend
async function syncWithLicensingBackend(): Promise<void> {
  try {
    const response = await fetch(`${LICENSING_API_URL}/api/v1/admin/licenses`);
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const data = await response.json() as { licenses: any[] };

    const getCustomerByEmail = adminDb.prepare('SELECT id FROM customers WHERE email = ?');
    const insertCustomer = adminDb.prepare(`
      INSERT INTO customers (id, email, name, company_name, created_at, status, notes)
      VALUES (?, ?, ?, ?, ?, ?, ?)
    `);

    const upsertLicense = adminDb.prepare(`
      INSERT OR REPLACE INTO licenses (key, plan, status, customer_id, issued_at, expires_at, revoked_at, device_id, device_activated_at, is_free_trial, free_trial_expires_at)
      VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    `);

    for (const license of data.licenses) {
      // Check if customer exists by email
      let customer = getCustomerByEmail.get(license.customerEmail) as { id: string } | undefined;
      let customerId: string;

      if (customer) {
        customerId = customer.id;
      } else {
        customerId = license.customerId;
        insertCustomer.run(
          customerId,
          license.customerEmail,
          license.customerName || license.customerEmail.split('@')[0],
          null,
          license.issuedAt,
          'active',
          null
        );
      }

      upsertLicense.run(
        license.key,
        license.plan,
        license.status,
        customerId,
        license.issuedAt,
        license.expiresAt,
        license.revokedAt,
        null,
        null,
        license.plan === 'free' ? 1 : 0,
        license.expiresAt
      );
    }
  } catch (error) {
    console.warn('[Admin Dashboard] Failed to sync with licensing backend:', error);
  }
}

// Middleware
app.use(cors({
  origin: process.env.ADMIN_CORS_ORIGIN || 'http://localhost:3001',
  credentials: true
}));
app.use(express.json());
app.use(cookieParser());
app.use(session({
  secret: SESSION_SECRET,
  resave: false,
  saveUninitialized: false,
  cookie: {
    secure: process.env.NODE_ENV === 'production',
    httpOnly: true,
    maxAge: 24 * 60 * 60 * 1000 // 24 hours
  }
}));

// Auth middleware
function requireAuth(req: Request, res: Response, next: NextFunction): void {
  if (!req.session.userId) {
    res.status(401).json({ error: 'Unauthorized' });
    return;
  }
  next();
}

function requireOwner(req: Request, res: Response, next: NextFunction): void {
  const user = adminDb.prepare('SELECT * FROM admin_users WHERE id = ?').get(req.session.userId) as AdminUser | undefined;
  if (!user || user.role !== 'owner') {
    res.status(403).json({ error: 'Owner access required' });
    return;
  }
  next();
}

// Auth routes
app.post('/api/auth/login', (req: Request, res: Response) => {
  const { username, password } = req.body;
  if (!username || !password) {
    res.status(400).json({ error: 'Username and password required' });
    return;
  }

  const user = adminDb.prepare('SELECT * FROM admin_users WHERE username = ?').get(username) as AdminUser | undefined;
  if (!user || !bcrypt.compareSync(password, user.password_hash)) {
    res.status(401).json({ error: 'Invalid credentials' });
    return;
  }

  adminDb.prepare("UPDATE admin_users SET last_login_at = datetime('now') WHERE id = ?").run(user.id);

  req.session.userId = user.id;
  req.session.username = user.username;
  req.session.role = user.role;

  res.json({
    user: {
      id: user.id,
      username: user.username,
      email: user.email,
      role: user.role
    }
  });
});

app.post('/api/auth/logout', (req: Request, res: Response) => {
  req.session.destroy(() => {
    res.clearCookie('connect.sid');
    res.json({ success: true });
  });
});

app.get('/api/auth/me', requireAuth, (req: Request, res: Response) => {
  const user = adminDb.prepare('SELECT id, username, email, role, created_at, last_login_at FROM admin_users WHERE id = ?').get(req.session.userId);
  if (!user) {
    res.status(404).json({ error: 'User not found' });
    return;
  }
  res.json({ user });
});

// Dashboard stats
app.get('/api/dashboard/stats', requireAuth, async (req: Request, res: Response) => {
  await syncWithLicensingBackend();

  const totalCustomers = adminDb.prepare("SELECT COUNT(*) as count FROM customers WHERE status = 'active'").get() as { count: number };
  const activeLicenses = adminDb.prepare("SELECT COUNT(*) as count FROM licenses WHERE status = 'active'").get() as { count: number };
  const freeTrialsActive = adminDb.prepare("SELECT COUNT(*) as count FROM licenses WHERE is_free_trial = 1 AND status = 'active' AND (free_trial_expires_at IS NULL OR free_trial_expires_at > datetime('now'))").get() as { count: number };
  const freeTrialsGranted = adminDb.prepare("SELECT COUNT(*) as count FROM free_access_grants").get() as { count: number };

  const planDist = adminDb.prepare("SELECT plan, COUNT(*) as count FROM licenses WHERE status = 'active' GROUP BY plan").all() as { plan: string; count: number }[];
  const planDistribution: Record<string, number> = {};
  for (const row of planDist) {
    planDistribution[row.plan] = row.count;
  }

  // Estimate revenue (rough)
  const planPrices: Record<string, number> = { starter: 29, pro: 99, ultra: 299, max: 999 };
  let revenueEstimate = 0;
  for (const [plan, count] of Object.entries(planDistribution)) {
    revenueEstimate += (planPrices[plan] || 0) * count;
  }

  const stats: DashboardStats = {
    totalCustomers: totalCustomers.count,
    activeLicenses: activeLicenses.count,
    freeTrialsActive: freeTrialsActive.count,
    freeTrialsGranted: freeTrialsGranted.count,
    revenueEstimate,
    planDistribution
  };

  res.json(stats);
});

// Customer management
app.get('/api/customers', requireAuth, (req: Request, res: Response) => {
  const { search, status, limit = '50', offset = '0' } = req.query;
  let query = 'SELECT * FROM customers WHERE 1=1';
  const params: any[] = [];

  if (search) {
    query += ' AND (email LIKE ? OR name LIKE ? OR company_name LIKE ?)';
    const term = `%${search}%`;
    params.push(term, term, term);
  }
  if (status) {
    query += ' AND status = ?';
    params.push(status);
  }

  query += ' ORDER BY created_at DESC LIMIT ? OFFSET ?';
  params.push(parseInt(limit as string), parseInt(offset as string));

  const customers = adminDb.prepare(query).all(...params);
  const total = adminDb.prepare("SELECT COUNT(*) as count FROM customers WHERE status = 'active'").get() as { count: number };

  res.json({ customers, total: total.count });
});

app.get('/api/customers/:id', requireAuth, (req: Request, res: Response) => {
  const customer = adminDb.prepare('SELECT * FROM customers WHERE id = ?').get(req.params.id) as Customer | undefined;
  if (!customer) {
    res.status(404).json({ error: 'Customer not found' });
    return;
  }

  const licenses = adminDb.prepare('SELECT * FROM licenses WHERE customer_id = ? ORDER BY issued_at DESC').all(req.params.id);
  const grants = adminDb.prepare('SELECT * FROM free_access_grants WHERE granted_to_email = (SELECT email FROM customers WHERE id = ?) ORDER BY granted_at DESC').all(req.params.id);

  res.json({ customer, licenses, grants });
});

app.post('/api/customers', requireAuth, requireOwner, (req: Request, res: Response) => {
  const { email, name, companyName, notes } = req.body;
  if (!email || !name) {
    res.status(400).json({ error: 'Email and name required' });
    return;
  }

  const id = `cust_${Date.now()}_${Math.random().toString(36).slice(2, 9)}`;
  const now = new Date().toISOString();

  try {
    adminDb.prepare(`
      INSERT INTO customers (id, email, name, company_name, created_at, status, notes)
      VALUES (?, ?, ?, ?, ?, 'active', ?)
    `).run(id, email, name, companyName || null, now, notes || null);

    res.status(201).json({ id, email, name, companyName, createdAt: now, status: 'active', notes });
  } catch (error: any) {
    if (error.code === 'SQLITE_CONSTRAINT_UNIQUE') {
      res.status(409).json({ error: 'Email already exists' });
    } else {
      res.status(500).json({ error: 'Failed to create customer' });
    }
  }
});

app.put('/api/customers/:id', requireAuth, requireOwner, (req: Request, res: Response) => {
  const { name, companyName, status, notes } = req.body;
  const result = adminDb.prepare(`
    UPDATE customers SET name = ?, company_name = ?, status = ?, notes = ? WHERE id = ?
  `).run(name, companyName, status, notes, req.params.id);

  if (result.changes === 0) {
    res.status(404).json({ error: 'Customer not found' });
    return;
  }

  res.json({ success: true });
});

// License management
app.get('/api/licenses', requireAuth, (req: Request, res: Response) => {
  const { plan, status, customerId, limit = '50', offset = '0' } = req.query;
  let query = 'SELECT * FROM licenses WHERE 1=1';
  const params: any[] = [];

  if (plan) {
    query += ' AND plan = ?';
    params.push(plan);
  }
  if (status) {
    query += ' AND status = ?';
    params.push(status);
  }
  if (customerId) {
    query += ' AND customer_id = ?';
    params.push(customerId);
  }

  query += ' ORDER BY issued_at DESC LIMIT ? OFFSET ?';
  params.push(parseInt(limit as string), parseInt(offset as string));

  const licenses = adminDb.prepare(query).all(...params);
  res.json({ licenses });
});

app.post('/api/licenses', requireAuth, requireOwner, async (req: Request, res: Response) => {
  const { plan, customerId, durationDays } = req.body;
  if (!plan || !customerId) {
    res.status(400).json({ error: 'Plan and customerId required' });
    return;
  }

  // Create via licensing backend
  try {
    const response = await fetch(`${LICENSING_API_URL}/api/v1/admin/license`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ plan, customerId, durationDays })
    });

    if (!response.ok) {
      const error = await response.json();
      res.status(response.status).json(error);
      return;
    }

    const data = await response.json() as { license: { key: string; plan: string; status: string } };
    res.status(201).json(data.license);
  } catch (error) {
    res.status(500).json({ error: 'Failed to create license' });
  }
});

app.post('/api/licenses/:key/revoke', requireAuth, requireOwner, async (req: Request, res: Response) => {
  try {
    const response = await fetch(`${LICENSING_API_URL}/api/v1/admin/license/${req.params.key}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ status: 'revoked' })
    });

    if (!response.ok) {
      const error = await response.json();
      res.status(response.status).json(error);
      return;
    }

    adminDb.prepare("UPDATE licenses SET status = 'revoked', revoked_at = datetime('now') WHERE key = ?").run(req.params.key);

    res.json({ success: true });
  } catch (error) {
    res.status(500).json({ error: 'Failed to revoke license' });
  }
});

app.post('/api/licenses/:key/extend', requireAuth, requireOwner, async (req: Request, res: Response) => {
  const { additionalDays } = req.body;
  if (!additionalDays || additionalDays < 1) {
    res.status(400).json({ error: 'Additional days required' });
    return;
  }

  const license = adminDb.prepare('SELECT * FROM licenses WHERE key = ?').get(req.params.key) as License | undefined;
  if (!license) {
    res.status(404).json({ error: 'License not found' });
    return;
  }

  const currentExpiry = license.expires_at ? new Date(license.expires_at) : new Date();
  const newExpiry = new Date(Math.max(currentExpiry.getTime(), Date.now()));
  newExpiry.setDate(newExpiry.getDate() + additionalDays);

  try {
    const response = await fetch(`${LICENSING_API_URL}/api/v1/admin/license/${req.params.key}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ expiresAt: newExpiry.toISOString() })
    });

    if (!response.ok) {
      const error = await response.json();
      res.status(response.status).json(error);
      return;
    }

    adminDb.prepare('UPDATE licenses SET expires_at = ? WHERE key = ?').run(newExpiry.toISOString(), req.params.key);
    res.json({ success: true, newExpiresAt: newExpiry.toISOString() });
  } catch (error) {
    res.status(500).json({ error: 'Failed to extend license' });
  }
});

// Free Access Grants - THE MAIN FEATURE FOR FAMILY/TESTERS
app.get('/api/free-access', requireAuth, (req: Request, res: Response) => {
  const { used, limit = '50', offset = '0' } = req.query;
  let query = 'SELECT * FROM free_access_grants WHERE 1=1';
  const params: any[] = [];

  if (used !== undefined) {
    query += ' AND used = ?';
    params.push(used === 'true' ? 1 : 0);
  }

  query += ' ORDER BY granted_at DESC LIMIT ? OFFSET ?';
  params.push(parseInt(limit as string), parseInt(offset as string));

  const grants = adminDb.prepare(query).all(...params);
  res.json({ grants });
});

app.post('/api/free-access/grant', requireAuth, requireOwner, async (req: Request, res: Response) => {
  const { email, name, reason, notes, durationHours = 12 } = req.body;

  if (!email || !name || !reason) {
    res.status(400).json({ error: 'Email, name, and reason required' });
    return;
  }

  const validReasons = ['family', 'tester', 'friend', 'other'];
  if (!validReasons.includes(reason)) {
    res.status(400).json({ error: 'Invalid reason' });
    return;
  }

  // Check abuse limits (max 3 free grants per email per 30 days)
  const recentGrants = adminDb.prepare(`
    SELECT COUNT(*) as count FROM free_access_grants
    WHERE granted_to_email = ? AND granted_at > datetime('now', '-30 days')
  `).get(email) as { count: number };

  if (recentGrants.count >= 3) {
    res.status(429).json({ error: 'Too many free grants for this email recently (max 3 per 30 days)' });
    return;
  }

  // Create a free license via licensing backend
  try {
    // First ensure customer exists or create one
    let customer = adminDb.prepare('SELECT * FROM customers WHERE email = ?').get(email) as Customer | undefined;
    if (!customer) {
      const customerId = `cust_${Date.now()}_${Math.random().toString(36).slice(2, 9)}`;
      const now = new Date().toISOString();
      adminDb.prepare(`
        INSERT INTO customers (id, email, name, created_at, status)
        VALUES (?, ?, ?, ?, 'active')
      `).run(customerId, email, name, now);
      customer = { id: customerId, email, name, company_name: null, created_at: now, status: 'active', notes: null };
    }

    // Create free license via backend
    const licenseResponse = await fetch(`${LICENSING_API_URL}/api/v1/admin/license`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        plan: 'free',
        customerId: customer.id,
        customerEmail: customer.email,
        customerName: customer.name,
        durationDays: Math.ceil(durationHours / 24),
        metadata: { freeTrial: true, grantedBy: req.session.username, reason }
      })
    });

    if (!licenseResponse.ok) {
      const error = await licenseResponse.json();
      res.status(licenseResponse.status).json(error);
      return;
    }

    const licenseData = await licenseResponse.json() as { license: { key: string } };
    const licenseKey = licenseData.license.key;

    const expiresAt = new Date(Date.now() + durationHours * 60 * 60 * 1000).toISOString();
    const now = new Date().toISOString();

    // Insert license into admin DB
    adminDb.prepare(`
      INSERT OR REPLACE INTO licenses (key, plan, status, customer_id, issued_at, expires_at, revoked_at, device_id, device_activated_at, is_free_trial, free_trial_expires_at)
      VALUES (?, 'free', 'active', ?, ?, ?, NULL, NULL, NULL, 1, ?)
    `).run(licenseKey, customer.id, now, expiresAt, expiresAt);

    // Record the grant
    const result = adminDb.prepare(`
      INSERT INTO free_access_grants (license_key, granted_by, granted_to_email, granted_to_name, reason, notes, expires_at)
      VALUES (?, ?, ?, ?, ?, ?, ?)
    `).run(licenseKey, req.session.username, email, name, reason, notes || null, expiresAt);

    res.status(201).json({
      grant: {
        id: result.lastInsertRowid,
        licenseKey,
        grantedBy: req.session.username,
        grantedToEmail: email,
        grantedToName: name,
        reason,
        notes,
        grantedAt: new Date().toISOString(),
        expiresAt,
        used: false
      }
    });
  } catch (error) {
    console.error('[Admin Dashboard] Failed to grant free access:', error);
    res.status(500).json({ error: 'Failed to grant free access' });
  }
});

app.post('/api/free-access/:id/revoke', requireAuth, requireOwner, (req: Request, res: Response) => {
  const grant = adminDb.prepare('SELECT * FROM free_access_grants WHERE id = ?').get(req.params.id) as FreeAccessGrant | undefined;
  if (!grant) {
    res.status(404).json({ error: 'Grant not found' });
    return;
  }

  if (grant.used) {
    res.status(400).json({ error: 'Cannot revoke already used grant' });
    return;
  }

  // Revoke the license
  adminDb.prepare("UPDATE licenses SET status = 'revoked', revoked_at = datetime('now') WHERE key = ?").run(grant.license_key);

  // Mark grant as used (revoked)
  adminDb.prepare("UPDATE free_access_grants SET used = 1, used_at = datetime('now') WHERE id = ?").run(req.params.id);

  res.json({ success: true });
});

// Plan configuration
app.get('/api/plans', requireAuth, (req: Request, res: Response) => {
  const plans = [
    { id: 'free', name: 'Free (Ad-Supported)', price: 0, durationHours: 12, features: { employees: 5, projects: 1, departments: 3, verification: ['code-review'], hr: false, api: false } },
    { id: 'starter', name: 'Starter', price: 29, durationDays: 30, features: { employees: 10, projects: 5, departments: 5, verification: ['code-review', 'security-audit'], hr: true, api: true } },
    { id: 'pro', name: 'Pro', price: 99, durationDays: 30, features: { employees: 50, projects: 25, departments: 10, verification: 'all', hr: 'full', api: true } },
    { id: 'ultra', name: 'Ultra', price: 299, durationDays: 30, features: { employees: 200, projects: 100, departments: 20, verification: 'all', hr: 'full', api: true, sso: true } },
    { id: 'max', name: 'Max', price: 999, durationDays: 30, features: { employees: -1, projects: -1, departments: -1, verification: 'all', hr: 'full', api: true, sso: true, onPremise: true, whiteLabel: true } }
  ];
  res.json({ plans });
});

// Admin user management (owner only)
app.get('/api/admin/users', requireAuth, requireOwner, (req: Request, res: Response) => {
  const users = adminDb.prepare('SELECT id, username, email, role, created_at, last_login_at FROM admin_users').all();
  res.json({ users });
});

app.post('/api/admin/users', requireAuth, requireOwner, (req: Request, res: Response) => {
  const { username, password, email, role } = req.body;
  if (!username || !password || !email) {
    res.status(400).json({ error: 'Username, password, and email required' });
    return;
  }

  const passwordHash = bcrypt.hashSync(password, 10);
  try {
    const result = adminDb.prepare(`
      INSERT INTO admin_users (username, password_hash, email, role)
      VALUES (?, ?, ?, ?)
    `).run(username, passwordHash, email, role || 'admin');
    res.status(201).json({ id: result.lastInsertRowid, username, email, role: role || 'admin' });
  } catch (error: any) {
    if (error.code === 'SQLITE_CONSTRAINT_UNIQUE') {
      res.status(409).json({ error: 'Username or email already exists' });
    } else {
      res.status(500).json({ error: 'Failed to create user' });
    }
  }
});

// Serve static files in production
if (process.env.NODE_ENV === 'production') {
  app.use(express.static(join(__dirname, '../public')));
  app.get('*', (req: Request, res: Response) => {
    res.sendFile(join(__dirname, '../public/index.html'));
  });
}

app.listen(PORT, () => {
  console.log(`[DEMON GROUP Admin Dashboard] Server running on http://localhost:${PORT}`);
  console.log(`[DEMON GROUP Admin Dashboard] Default login: owner / demo123 (CHANGE IN PRODUCTION)`);
});

export { app };
