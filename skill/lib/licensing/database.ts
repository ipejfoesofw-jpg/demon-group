/**
 * DEMON GROUP - Licensing Database
 *
 * Database abstraction layer for license and device storage.
 * Supports SQLite, PostgreSQL, and in-memory for testing.
 */

import type {
  LicenseKey,
  DeviceActivation,
  SubscriptionEvent,
  PlanTier,
  LicenseMetadata
} from './types.js';
import { fileURLToPath } from 'url';
import * as path from 'path';
import * as fs from 'fs/promises';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

export interface DatabaseConfig {
  type: 'sqlite' | 'postgres' | 'memory';
  path?: string;
  connectionString?: string;
}

export type LicenseRecord = LicenseKey;
export type DeviceRecord = DeviceActivation;
export type SubscriptionEventRecord = SubscriptionEvent;

export class LicensingDatabase {
  private config: DatabaseConfig;
  private licenses: Map<string, LicenseRecord> = new Map();
  private devices: Map<string, DeviceRecord> = new Map();
  private subscriptionEvents: Map<string, SubscriptionEventRecord> = new Map();
  private initialized = false;

  constructor(config: DatabaseConfig) {
    this.config = config;
  }

  async initialize(): Promise<void> {
    if (this.initialized) return;

    if (this.config.type === 'sqlite' && this.config.path) {
      await this.initSQLite();
    } else if (this.config.type === 'postgres' && this.config.connectionString) {
      await this.initPostgres();
    } else {
      // In-memory mode - already initialized
    }

    this.initialized = true;
  }

  private async initSQLite(): Promise<void> {
    // Dynamic import to avoid requiring sqlite3 in all environments
    const Database = await import('better-sqlite3').then(m => m.default).catch(() => null);
    if (!Database) {
      throw new Error('better-sqlite3 not installed. Run: npm install better-sqlite3');
    }

    const db = new Database(this.config.path!);

    // Create tables
    db.exec(`
      CREATE TABLE IF NOT EXISTS licenses (
        key TEXT PRIMARY KEY,
        plan TEXT NOT NULL,
        status TEXT NOT NULL,
        issued_at TEXT NOT NULL,
        expires_at TEXT,
        revoked_at TEXT,
        metadata TEXT NOT NULL
      );

      CREATE TABLE IF NOT EXISTS devices (
        device_id TEXT PRIMARY KEY,
        license_key TEXT NOT NULL,
        activated_at TEXT NOT NULL,
        last_seen_at TEXT NOT NULL,
        platform TEXT NOT NULL,
        platform_version TEXT NOT NULL,
        os TEXT NOT NULL,
        hostname TEXT NOT NULL,
        ip_address TEXT,
        status TEXT NOT NULL,
        deactivated_at TEXT,
        FOREIGN KEY (license_key) REFERENCES licenses(key)
      );

      CREATE TABLE IF NOT EXISTS subscription_events (
        id TEXT PRIMARY KEY,
        type TEXT NOT NULL,
        license_key TEXT NOT NULL,
        plan TEXT NOT NULL,
        customer_id TEXT NOT NULL,
        timestamp TEXT NOT NULL,
        payload TEXT NOT NULL
      );

      CREATE INDEX IF NOT EXISTS idx_devices_license ON devices(license_key);
      CREATE INDEX IF NOT EXISTS idx_events_license ON subscription_events(license_key);
      CREATE INDEX IF NOT EXISTS idx_events_timestamp ON subscription_events(timestamp);
    `);

    // Load existing data into memory for fast access
    const licenses = db.prepare('SELECT * FROM licenses').all() as any[];
    for (const row of licenses) {
      this.licenses.set(row.key, this.rowToLicense(row));
    }

    const devices = db.prepare('SELECT * FROM devices').all() as any[];
    for (const row of devices) {
      this.devices.set(row.device_id, this.rowToDevice(row));
    }

    const events = db.prepare('SELECT * FROM subscription_events').all() as any[];
    for (const row of events) {
      this.subscriptionEvents.set(row.id, this.rowToEvent(row));
    }

    // Store db reference for writes
    (this as any).sqliteDb = db;
  }

  private async initPostgres(): Promise<void> {
    const pg = await import('pg').then(m => m.default).catch(() => null);
    if (!pg) {
      throw new Error('pg not installed. Run: npm install pg');
    }

    const pool = new pg.Pool({ connectionString: this.config.connectionString });

    await pool.query(`
      CREATE TABLE IF NOT EXISTS licenses (
        key VARCHAR(64) PRIMARY KEY,
        plan VARCHAR(20) NOT NULL,
        status VARCHAR(20) NOT NULL,
        issued_at TIMESTAMPTZ NOT NULL,
        expires_at TIMESTAMPTZ,
        revoked_at TIMESTAMPTZ,
        metadata JSONB NOT NULL
      );

      CREATE TABLE IF NOT EXISTS devices (
        device_id VARCHAR(64) PRIMARY KEY,
        license_key VARCHAR(64) NOT NULL REFERENCES licenses(key),
        activated_at TIMESTAMPTZ NOT NULL,
        last_seen_at TIMESTAMPTZ NOT NULL,
        platform VARCHAR(20) NOT NULL,
        platform_version VARCHAR(50) NOT NULL,
        os VARCHAR(100) NOT NULL,
        hostname VARCHAR(255) NOT NULL,
        ip_address VARCHAR(45),
        status VARCHAR(20) NOT NULL,
        deactivated_at TIMESTAMPTZ
      );

      CREATE TABLE IF NOT EXISTS subscription_events (
        id VARCHAR(64) PRIMARY KEY,
        type VARCHAR(50) NOT NULL,
        license_key VARCHAR(64) NOT NULL,
        plan VARCHAR(20) NOT NULL,
        customer_id VARCHAR(100) NOT NULL,
        timestamp TIMESTAMPTZ NOT NULL,
        payload JSONB NOT NULL
      );

      CREATE INDEX IF NOT EXISTS idx_devices_license ON devices(license_key);
      CREATE INDEX IF NOT EXISTS idx_events_license ON subscription_events(license_key);
      CREATE INDEX IF NOT EXISTS idx_events_timestamp ON subscription_events(timestamp);
    `);

    // Load data
    const licensesResult = await pool.query('SELECT * FROM licenses');
    for (const row of licensesResult.rows) {
      this.licenses.set(row.key, this.rowToLicensePg(row));
    }

    const devicesResult = await pool.query('SELECT * FROM devices');
    for (const row of devicesResult.rows) {
      this.devices.set(row.device_id, this.rowToDevicePg(row));
    }

    const eventsResult = await pool.query('SELECT * FROM subscription_events');
    for (const row of eventsResult.rows) {
      this.subscriptionEvents.set(row.id, this.rowToEventPg(row));
    }

    (this as any).pgPool = pool;
  }

  private rowToLicense(row: any): LicenseRecord {
    return {
      key: row.key,
      plan: row.plan,
      status: row.status,
      issuedAt: row.issued_at,
      expiresAt: row.expires_at,
      revokedAt: row.revoked_at,
      metadata: typeof row.metadata === 'string' ? JSON.parse(row.metadata) : row.metadata
    };
  }

  private rowToDevice(row: any): DeviceRecord {
    return {
      deviceId: row.device_id,
      licenseKey: row.license_key,
      activatedAt: row.activated_at,
      lastSeenAt: row.last_seen_at,
      platform: row.platform,
      platformVersion: row.platform_version,
      os: row.os,
      hostname: row.hostname,
      ipAddress: row.ip_address,
      status: row.status,
      deactivatedAt: row.deactivated_at
    };
  }

  private rowToEvent(row: any): SubscriptionEventRecord {
    return {
      id: row.id,
      type: row.type,
      licenseKey: row.license_key,
      plan: row.plan,
      customerId: row.customer_id,
      timestamp: row.timestamp,
      payload: typeof row.payload === 'string' ? JSON.parse(row.payload) : row.payload
    };
  }

  private rowToLicensePg(row: any): LicenseRecord {
    return {
      key: row.key,
      plan: row.plan,
      status: row.status,
      issuedAt: row.issued_at,
      expiresAt: row.expires_at,
      revokedAt: row.revoked_at,
      metadata: row.metadata
    };
  }

  private rowToDevicePg(row: any): DeviceRecord {
    return {
      deviceId: row.device_id,
      licenseKey: row.license_key,
      activatedAt: row.activated_at,
      lastSeenAt: row.last_seen_at,
      platform: row.platform,
      platformVersion: row.platform_version,
      os: row.os,
      hostname: row.hostname,
      ipAddress: row.ip_address,
      status: row.status,
      deactivatedAt: row.deactivated_at
    };
  }

  private rowToEventPg(row: any): SubscriptionEventRecord {
    return {
      id: row.id,
      type: row.type,
      licenseKey: row.license_key,
      plan: row.plan,
      customerId: row.customer_id,
      timestamp: row.timestamp,
      payload: row.payload
    };
  }

  // License operations
  async getLicense(key: string): Promise<LicenseRecord | null> {
    if (this.config.type === 'sqlite' && (this as any).sqliteDb) {
      const db = (this as any).sqliteDb;
      const row = db.prepare('SELECT * FROM licenses WHERE key = ?').get(key);
      if (row) return this.rowToLicense(row);
    } else if (this.config.type === 'postgres' && (this as any).pgPool) {
      const pool = (this as any).pgPool;
      const result = await pool.query('SELECT * FROM licenses WHERE key = $1', [key]);
      if (result.rows.length > 0) return this.rowToLicensePg(result.rows[0]);
    }
    return this.licenses.get(key) || null;
  }

  async createLicense(license: LicenseRecord): Promise<void> {
    if (this.config.type === 'sqlite' && (this as any).sqliteDb) {
      const db = (this as any).sqliteDb;
      db.prepare(`
        INSERT INTO licenses (key, plan, status, issued_at, expires_at, revoked_at, metadata)
        VALUES (?, ?, ?, ?, ?, ?, ?)
      `).run(
        license.key, license.plan, license.status, license.issuedAt,
        license.expiresAt, license.revokedAt, JSON.stringify(license.metadata)
      );
    } else if (this.config.type === 'postgres' && (this as any).pgPool) {
      const pool = (this as any).pgPool;
      await pool.query(`
        INSERT INTO licenses (key, plan, status, issued_at, expires_at, revoked_at, metadata)
        VALUES ($1, $2, $3, $4, $5, $6, $7)
      `, [license.key, license.plan, license.status, license.issuedAt, license.expiresAt, license.revokedAt, license.metadata]);
    }
    this.licenses.set(license.key, license);
  }

  async updateLicense(key: string, updates: Partial<LicenseRecord>): Promise<void> {
    const existing = await this.getLicense(key);
    if (!existing) throw new Error('License not found');

    const updated = { ...existing, ...updates };

    if (this.config.type === 'sqlite' && (this as any).sqliteDb) {
      const db = (this as any).sqliteDb;
      db.prepare(`
        UPDATE licenses SET plan = ?, status = ?, expires_at = ?, revoked_at = ?, metadata = ?
        WHERE key = ?
      `).run(updated.plan, updated.status, updated.expiresAt, updated.revokedAt, JSON.stringify(updated.metadata), key);
    } else if (this.config.type === 'postgres' && (this as any).pgPool) {
      const pool = (this as any).pgPool;
      await pool.query(`
        UPDATE licenses SET plan = $2, status = $3, expires_at = $4, revoked_at = $5, metadata = $6
        WHERE key = $1
      `, [key, updated.plan, updated.status, updated.expiresAt, updated.revokedAt, updated.metadata]);
    }
    this.licenses.set(key, updated);
  }

  async listLicenses(filters?: { plan?: PlanTier; status?: string; customerId?: string }): Promise<LicenseRecord[]> {
    let licenses = Array.from(this.licenses.values());

    if (filters) {
      if (filters.plan) licenses = licenses.filter(l => l.plan === filters.plan);
      if (filters.status) licenses = licenses.filter(l => l.status === filters.status);
      if (filters.customerId) licenses = licenses.filter(l => l.metadata.customerId === filters.customerId);
    }

    return licenses;
  }

  // Device operations
  async getDevice(deviceId: string): Promise<DeviceRecord | null> {
    if (this.config.type === 'sqlite' && (this as any).sqliteDb) {
      const db = (this as any).sqliteDb;
      const row = db.prepare('SELECT * FROM devices WHERE device_id = ?').get(deviceId);
      if (row) return this.rowToDevice(row);
    } else if (this.config.type === 'postgres' && (this as any).pgPool) {
      const pool = (this as any).pgPool;
      const result = await pool.query('SELECT * FROM devices WHERE device_id = $1', [deviceId]);
      if (result.rows.length > 0) return this.rowToDevicePg(result.rows[0]);
    }
    return this.devices.get(deviceId) || null;
  }

  async getDevicesByLicense(licenseKey: string): Promise<DeviceRecord[]> {
    if (this.config.type === 'sqlite' && (this as any).sqliteDb) {
      const db = (this as any).sqliteDb;
      const rows = db.prepare('SELECT * FROM devices WHERE license_key = ?').all(licenseKey);
      return rows.map((row: any) => this.rowToDevice(row));
    } else if (this.config.type === 'postgres' && (this as any).pgPool) {
      const pool = (this as any).pgPool;
      const result = await pool.query('SELECT * FROM devices WHERE license_key = $1', [licenseKey]);
      return result.rows.map((row: any) => this.rowToDevicePg(row));
    }
    return Array.from(this.devices.values()).filter(d => d.licenseKey === licenseKey);
  }

  async createDevice(device: DeviceRecord): Promise<void> {
    if (this.config.type === 'sqlite' && (this as any).sqliteDb) {
      const db = (this as any).sqliteDb;
      db.prepare(`
        INSERT INTO devices (device_id, license_key, activated_at, last_seen_at, platform, platform_version, os, hostname, ip_address, status, deactivated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
      `).run(
        device.deviceId, device.licenseKey, device.activatedAt, device.lastSeenAt,
        device.platform, device.platformVersion, device.os, device.hostname,
        device.ipAddress, device.status, device.deactivatedAt
      );
    } else if (this.config.type === 'postgres' && (this as any).pgPool) {
      const pool = (this as any).pgPool;
      await pool.query(`
        INSERT INTO devices (device_id, license_key, activated_at, last_seen_at, platform, platform_version, os, hostname, ip_address, status, deactivated_at)
        VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11)
      `, [device.deviceId, device.licenseKey, device.activatedAt, device.lastSeenAt, device.platform, device.platformVersion, device.os, device.hostname, device.ipAddress, device.status, device.deactivatedAt]);
    }
    this.devices.set(device.deviceId, device);
  }

  async updateDevice(deviceId: string, updates: Partial<DeviceRecord>): Promise<void> {
    const existing = await this.getDevice(deviceId);
    if (!existing) throw new Error('Device not found');

    const updated = { ...existing, ...updates };

    if (this.config.type === 'sqlite' && (this as any).sqliteDb) {
      const db = (this as any).sqliteDb;
      db.prepare(`
        UPDATE devices SET last_seen_at = ?, status = ?, deactivated_at = ?, ip_address = ?
        WHERE device_id = ?
      `).run(updated.lastSeenAt, updated.status, updated.deactivatedAt, updated.ipAddress, deviceId);
    } else if (this.config.type === 'postgres' && (this as any).pgPool) {
      const pool = (this as any).pgPool;
      await pool.query(`
        UPDATE devices SET last_seen_at = $2, status = $3, deactivated_at = $4, ip_address = $5
        WHERE device_id = $1
      `, [deviceId, updated.lastSeenAt, updated.status, updated.deactivatedAt, updated.ipAddress]);
    }
    this.devices.set(deviceId, updated);
  }

  async deactivateDevice(deviceId: string): Promise<void> {
    await this.updateDevice(deviceId, { status: 'deactivated', deactivatedAt: new Date().toISOString() });
  }

  // Subscription event operations
  async createSubscriptionEvent(event: SubscriptionEventRecord): Promise<void> {
    if (this.config.type === 'sqlite' && (this as any).sqliteDb) {
      const db = (this as any).sqliteDb;
      db.prepare(`
        INSERT INTO subscription_events (id, type, license_key, plan, customer_id, timestamp, payload)
        VALUES (?, ?, ?, ?, ?, ?, ?)
      `).run(event.id, event.type, event.licenseKey, event.plan, event.customerId, event.timestamp, JSON.stringify(event.payload));
    } else if (this.config.type === 'postgres' && (this as any).pgPool) {
      const pool = (this as any).pgPool;
      await pool.query(`
        INSERT INTO subscription_events (id, type, license_key, plan, customer_id, timestamp, payload)
        VALUES ($1, $2, $3, $4, $5, $6, $7)
      `, [event.id, event.type, event.licenseKey, event.plan, event.customerId, event.timestamp, event.payload]);
    }
    this.subscriptionEvents.set(event.id, event);
  }

  async getSubscriptionEvents(licenseKey: string): Promise<SubscriptionEventRecord[]> {
    if (this.config.type === 'sqlite' && (this as any).sqliteDb) {
      const db = (this as any).sqliteDb;
      const rows = db.prepare('SELECT * FROM subscription_events WHERE license_key = ? ORDER BY timestamp DESC').all(licenseKey);
      return rows.map((row: any) => this.rowToEvent(row));
    } else if (this.config.type === 'postgres' && (this as any).pgPool) {
      const pool = (this as any).pgPool;
      const result = await pool.query('SELECT * FROM subscription_events WHERE license_key = $1 ORDER BY timestamp DESC', [licenseKey]);
      return result.rows.map((row: any) => this.rowToEventPg(row));
    }
    return Array.from(this.subscriptionEvents.values())
      .filter(e => e.licenseKey === licenseKey)
      .sort((a, b) => new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime());
  }

  async close(): Promise<void> {
    if (this.config.type === 'sqlite' && (this as any).sqliteDb) {
      (this as any).sqliteDb.close();
    } else if (this.config.type === 'postgres' && (this as any).pgPool) {
      await (this as any).pgPool.end();
    }
  }
}

// Factory function
export async function createDatabase(config: DatabaseConfig): Promise<LicensingDatabase> {
  const db = new LicensingDatabase(config);
  await db.initialize();
  return db;
}