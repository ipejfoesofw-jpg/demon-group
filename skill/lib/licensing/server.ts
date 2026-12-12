/**
 * DEMON GROUP - Licensing Server
 *
 * REST API server for license validation, device activation, and webhook handling.
 */

import { createServer, IncomingMessage, ServerResponse } from 'http';
import { parse } from 'url';
import { hostname as osHostname } from 'os';
import { LicensingDatabase, createDatabase } from './database.js';
import { LicenseValidator, createValidator, type ValidatorConfig } from './validator.js';
import type {
  LicenseKey,
  DeviceActivation,
  Entitlements,
  LicenseValidationRequest,
  LicenseValidationResponse,
  DeviceActivationRequest,
  DeviceActivationResponse,
  DeviceDeactivationRequest,
  DeviceDeactivationResponse,
  SubscriptionEvent,
  WebhookPayload,
  PlanTier,
  LicenseErrorCode,
  LicenseBackendConfig,
  LicenseMetadata
} from './types.js';
import { getEntitlementsForPlan, validateLicenseKeyFormat, generateLicenseKey } from './types.js';
import { createHmac, timingSafeEqual } from 'crypto';

export interface ServerContext {
  database: LicensingDatabase;
  validator: LicenseValidator;
  config: LicenseBackendConfig;
}

async function parseBody(req: IncomingMessage): Promise<any> {
  return new Promise((resolve, reject) => {
    let body = '';
    req.on('data', chunk => { body += chunk; });
    req.on('end', () => {
      try {
        resolve(body ? JSON.parse(body) : {});
      } catch {
        resolve({});
      }
    });
    req.on('error', reject);
  });
}

function sendJson(res: ServerResponse, status: number, data: any): void {
  res.writeHead(status, { 'Content-Type': 'application/json' });
  res.end(JSON.stringify(data));
}

function sendError(res: ServerResponse, status: number, code: LicenseErrorCode, message: string): void {
  sendJson(res, status, { error: message, errorCode: code });
}

function corsHeaders(res: ServerResponse, config: LicenseBackendConfig): void {
  const origin = config.cors.origin;
  if (Array.isArray(origin)) {
    res.setHeader('Access-Control-Allow-Origin', origin.join(', '));
  } else {
    res.setHeader('Access-Control-Allow-Origin', origin);
  }
  res.setHeader('Access-Control-Allow-Credentials', String(config.cors.credentials));
  res.setHeader('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type, Authorization, X-Device-ID, X-Platform, X-Platform-Version');
}

async function handleOptions(req: IncomingMessage, res: ServerResponse, config: LicenseBackendConfig): Promise<boolean> {
  if (req.method === 'OPTIONS') {
    corsHeaders(res, config);
    res.writeHead(204);
    res.end();
    return true;
  }
  return false;
}

function verifyWebhookSignature(payload: string, signature: string, secret: string): boolean {
  const expected = createHmac('sha256', secret).update(payload).digest('hex');
  return timingSafeEqual(Buffer.from(signature), Buffer.from(expected));
}

export async function createLicenseServer(config: LicenseBackendConfig): Promise<{
  server: ReturnType<typeof createServer>;
  context: ServerContext;
  start: () => Promise<void>;
  stop: () => Promise<void>;
}> {
  // Initialize database
  const database = await createDatabase(config.database);

  // Initialize validator
  const validatorConfig: ValidatorConfig = {
    database,
    signingSecret: config.signing.secret,
    maxDevicesPerLicense: 1, // One-device enforcement
    allowOfflineValidation: true,
    offlineGracePeriodHours: 12,
    clockSkewToleranceSeconds: 300
  };

  const validator = createValidator(validatorConfig);

  const context: ServerContext = { database, validator, config };

  const server = createServer(async (req, res) => {
    // CORS
    corsHeaders(res, config);

    // Handle preflight
    if (await handleOptions(req, res, config)) return;

    const parsedUrl = parse(req.url || '', true);
    const path = parsedUrl.pathname || '';
    const method = req.method || 'GET';

    try {
      // Rate limiting would go here in production

      // Route handling
      if (path === '/health' && method === 'GET') {
        sendJson(res, 200, { status: 'ok', timestamp: new Date().toISOString() });
        return;
      }

      // License validation
      if (path === '/api/v1/license/validate' && method === 'POST') {
        await handleValidateLicense(req, res, context);
        return;
      }

      // Device activation
      if (path === '/api/v1/device/activate' && method === 'POST') {
        await handleActivateDevice(req, res, context);
        return;
      }

      // Device deactivation
      if (path === '/api/v1/device/deactivate' && method === 'POST') {
        await handleDeactivateDevice(req, res, context);
        return;
      }

      // Get license info
      if (path.startsWith('/api/v1/license/') && method === 'GET') {
        await handleGetLicense(req, res, context, path);
        return;
      }

      // Get entitlements
      if (path === '/api/v1/license/entitlements' && method === 'POST') {
        await handleGetEntitlements(req, res, context);
        return;
      }

      // Create license (admin)
      if (path === '/api/v1/admin/license' && method === 'POST') {
        await handleCreateLicense(req, res, context);
        return;
      }

      // Update license (admin)
      if (path.startsWith('/api/v1/admin/license/') && method === 'PUT') {
        await handleUpdateLicense(req, res, context, path);
        return;
      }

      // List licenses (admin)
      if (path === '/api/v1/admin/licenses' && method === 'GET') {
        await handleListLicenses(req, res, context);
        return;
      }

      // Stripe webhook
      if (path === config.webhooks.stripe?.endpoint && method === 'POST') {
        await handleStripeWebhook(req, res, context);
        return;
      }

      // Paddle webhook
      if (path === config.webhooks.paddle?.endpoint && method === 'POST') {
        await handlePaddleWebhook(req, res, context);
        return;
      }

      // Offline token generation
      if (path === '/api/v1/license/offline-token' && method === 'POST') {
        await handleOfflineToken(req, res, context);
        return;
      }

      // Validate offline token
      if (path === '/api/v1/license/validate-offline' && method === 'POST') {
        await handleValidateOffline(req, res, context);
        return;
      }

      // Usage stats
      if (path.startsWith('/api/v1/license/') && path.endsWith('/usage') && method === 'GET') {
        await handleUsageStats(req, res, context, path);
        return;
      }

      // 404
      sendJson(res, 404, { error: 'Not found', errorCode: 'NOT_FOUND' });

    } catch (error) {
      console.error('Server error:', error);
      sendJson(res, 500, { error: 'Internal server error', errorCode: 'SERVER_ERROR' });
    }
  });

  async function start(): Promise<void> {
    return new Promise((resolve) => {
      server.listen(config.port, config.host, () => {
        console.log(`[DEMON GROUP Licensing] Server running on ${config.host}:${config.port}`);
        resolve();
      });
    });
  }

  async function stop(): Promise<void> {
    return new Promise((resolve) => {
      server.close(() => {
        console.log('[DEMON GROUP Licensing] Server stopped');
        resolve();
      });
    });
  }

  return { server, context, start, stop };
}

// ============================================
// Route Handlers
// ============================================

async function handleValidateLicense(req: IncomingMessage, res: ServerResponse, context: ServerContext): Promise<void> {
  const body = await parseBody(req) as LicenseValidationRequest;

  // Extract device info from headers if not in body
  const deviceId = body.deviceId || req.headers['x-device-id'] as string;
  const platform = (body.platform || req.headers['x-platform'] || 'claude-code') as 'claude-code' | 'codex' | 'api';
  const platformVersion = body.platformVersion || req.headers['x-platform-version'] as string || '1.0.0';
  const os = body.os || process.platform;
  const hostname = body.hostname || osHostname();
  const ipAddress = body.ipAddress || req.socket.remoteAddress;

  if (!body.licenseKey) {
    sendError(res, 400, 'INVALID_KEY_FORMAT', 'License key is required');
    return;
  }

  if (!deviceId) {
    sendError(res, 400, 'INVALID_KEY_FORMAT', 'Device ID is required');
    return;
  }

  const request: LicenseValidationRequest = {
    licenseKey: body.licenseKey,
    deviceId,
    platform,
    platformVersion,
    os,
    hostname,
    ...(ipAddress && { ipAddress })
  };

  const response = await context.validator.validate(request);

  if (response.valid) {
    sendJson(res, 200, response);
  } else {
    const status = response.errorCode === 'RATE_LIMITED' ? 429 : 401;
    sendJson(res, status, response);
  }
}

async function handleActivateDevice(req: IncomingMessage, res: ServerResponse, context: ServerContext): Promise<void> {
  const body = await parseBody(req) as DeviceActivationRequest;

  const deviceId = body.deviceId || req.headers['x-device-id'] as string;
  const platform = (body.platform || req.headers['x-platform'] || 'claude-code') as 'claude-code' | 'codex' | 'api';
  const platformVersion = body.platformVersion || req.headers['x-platform-version'] as string || '1.0.0';
  const os = body.os || process.platform;
  const hostname = body.hostname || osHostname();
  const ipAddress = body.ipAddress || req.socket.remoteAddress;

  if (!body.licenseKey) {
    sendError(res, 400, 'INVALID_KEY_FORMAT', 'License key is required');
    return;
  }

  if (!deviceId) {
    sendError(res, 400, 'INVALID_KEY_FORMAT', 'Device ID is required');
    return;
  }

  const request: DeviceActivationRequest = {
    licenseKey: body.licenseKey,
    deviceId,
    platform,
    platformVersion,
    os,
    hostname,
    ...(ipAddress && { ipAddress })
  };

  const response = await context.validator.activateDevice(request);

  if (response.success) {
    sendJson(res, 200, response);
  } else {
    const status = response.errorCode === 'DEVICE_LIMIT_EXCEEDED' ? 403 : 401;
    sendJson(res, status, response);
  }
}

async function handleDeactivateDevice(req: IncomingMessage, res: ServerResponse, context: ServerContext): Promise<void> {
  const body = await parseBody(req) as DeviceDeactivationRequest;

  if (!body.licenseKey || !body.deviceId) {
    sendError(res, 400, 'INVALID_KEY_FORMAT', 'License key and device ID are required');
    return;
  }

  const response = await context.validator.deactivateDevice(body);

  if (response.success) {
    sendJson(res, 200, response);
  } else {
    sendJson(res, 400, response);
  }
}

async function handleGetLicense(req: IncomingMessage, res: ServerResponse, context: ServerContext, path: string): Promise<void> {
  // Extract license key from path: /api/v1/license/{key}
  const key = path.split('/api/v1/license/')[1];
  if (!key) {
    sendError(res, 400, 'INVALID_KEY_FORMAT', 'License key is required');
    return;
  }

  const license = await context.database.getLicense(key);
  if (!license) {
    sendError(res, 404, 'KEY_NOT_FOUND', 'License not found');
    return;
  }

  // Don't expose sensitive metadata in public endpoint
  const publicLicense = {
    key: license.key,
    plan: license.plan,
    status: license.status,
    issuedAt: license.issuedAt,
    expiresAt: license.expiresAt
  };

  sendJson(res, 200, publicLicense);
}

async function handleGetEntitlements(req: IncomingMessage, res: ServerResponse, context: ServerContext): Promise<void> {
  const body = await parseBody(req) as { licenseKey: string };

  if (!body.licenseKey) {
    sendError(res, 400, 'INVALID_KEY_FORMAT', 'License key is required');
    return;
  }

  const entitlements = await context.validator.getEntitlements(body.licenseKey);
  if (!entitlements) {
    sendError(res, 404, 'KEY_NOT_FOUND', 'License not found');
    return;
  }

  sendJson(res, 200, { entitlements });
}

async function handleCreateLicense(req: IncomingMessage, res: ServerResponse, context: ServerContext): Promise<void> {
  // Admin endpoint - would require auth in production
  const body = await parseBody(req) as {
    plan: PlanTier;
    customerId: string;
    customerEmail: string;
    customerName: string;
    companyName?: string;
    subscriptionId?: string;
    paymentMethod?: 'stripe' | 'paddle' | 'manual';
    durationDays?: number;
    metadata?: Record<string, unknown>;
  };

  const required = ['plan', 'customerId', 'customerEmail', 'customerName'];
  for (const field of required) {
    if (!body[field as keyof typeof body]) {
      sendError(res, 400, 'INVALID_KEY_FORMAT', `${field} is required`);
      return;
    }
  }

  const key = generateLicenseKey();
  const now = new Date();
  const expiresAt = body.durationDays
    ? new Date(now.getTime() + body.durationDays * 24 * 60 * 60 * 1000).toISOString()
    : null;

  const metadata: LicenseMetadata = {
      customerId: body.customerId,
      customerEmail: body.customerEmail,
      customerName: body.customerName,
      ...body.metadata
    };
    if (body.companyName) metadata.companyName = body.companyName;
    if (body.subscriptionId) metadata.subscriptionId = body.subscriptionId;
    if (body.paymentMethod) metadata.paymentMethod = body.paymentMethod;

    const license: LicenseKey = {
      key,
      plan: body.plan,
      status: 'active',
      issuedAt: now.toISOString(),
      expiresAt,
      revokedAt: null,
      metadata
    };

  await context.database.createLicense(license);

  sendJson(res, 201, { license: { key: license.key, plan: license.plan, status: license.status } });
}

async function handleUpdateLicense(req: IncomingMessage, res: ServerResponse, context: ServerContext, path: string): Promise<void> {
  const key = path.split('/api/v1/admin/license/')[1];
  if (!key) {
    sendError(res, 400, 'INVALID_KEY_FORMAT', 'License key is required');
    return;
  }

  const body = await parseBody(req) as Partial<LicenseKey>;

  const license = await context.database.getLicense(key);
  if (!license) {
    sendError(res, 404, 'KEY_NOT_FOUND', 'License not found');
    return;
  }

  // Only allow certain fields to be updated
  const allowedUpdates: Partial<LicenseKey> = {};
  if (body.plan) allowedUpdates.plan = body.plan;
  if (body.status) allowedUpdates.status = body.status;
  if (body.expiresAt) allowedUpdates.expiresAt = body.expiresAt;
  if (body.metadata) allowedUpdates.metadata = { ...license.metadata, ...body.metadata };

  await context.database.updateLicense(key, allowedUpdates);

  const updated = await context.database.getLicense(key);
  sendJson(res, 200, { license: updated });
}

async function handleListLicenses(req: IncomingMessage, res: ServerResponse, context: ServerContext): Promise<void> {
  const parsedUrl = parse(req.url || '', true);
  const query = parsedUrl.query;

  const filters: any = {};
  if (query.plan) filters.plan = query.plan;
  if (query.status) filters.status = query.status;
  if (query.customerId) filters.customerId = query.customerId;

  const licenses = await context.database.listLicenses(filters);

  // Return public info only
  const publicLicenses = licenses.map(l => ({
    key: l.key,
    plan: l.plan,
    status: l.status,
    issuedAt: l.issuedAt,
    expiresAt: l.expiresAt,
    customerId: l.metadata.customerId,
    customerEmail: l.metadata.customerEmail
  }));

  sendJson(res, 200, { licenses: publicLicenses, total: publicLicenses.length });
}

async function handleStripeWebhook(req: IncomingMessage, res: ServerResponse, context: ServerContext): Promise<void> {
  const config = context.config;
  if (!config.webhooks.stripe) {
    sendError(res, 501, 'SERVER_ERROR', 'Stripe webhook not configured');
    return;
  }

  const body = await parseBody(req);
  const signature = req.headers['stripe-signature'] as string;

  // In production, use stripe.webhooks.constructEvent
  // For now, basic signature verification
  const payload = JSON.stringify(body);
  if (!verifyWebhookSignature(payload, signature || '', config.webhooks.stripe.secret)) {
    sendError(res, 400, 'SIGNATURE_INVALID', 'Invalid webhook signature');
    return;
  }

  // Handle Stripe events
  const eventType = body.type;
  const data = body.data.object;

  switch (eventType) {
    case 'checkout.session.completed':
    case 'invoice.payment_succeeded':
      await handlePaymentSuccess(data, 'stripe', context);
      break;
    case 'customer.subscription.deleted':
    case 'invoice.payment_failed':
      await handlePaymentFailure(data, 'stripe', context);
      break;
    case 'customer.subscription.updated':
      await handleSubscriptionUpdate(data, 'stripe', context);
      break;
  }

  sendJson(res, 200, { received: true });
}

async function handlePaddleWebhook(req: IncomingMessage, res: ServerResponse, context: ServerContext): Promise<void> {
  const config = context.config;
  if (!config.webhooks.paddle) {
    sendError(res, 501, 'SERVER_ERROR', 'Paddle webhook not configured');
    return;
  }

  const body = await parseBody(req);
  // Paddle signature verification would go here

  const eventType = body.alert_name || body.event_type;

  switch (eventType) {
    case 'subscription_created':
    case 'payment_succeeded':
      await handlePaymentSuccess(body, 'paddle', context);
      break;
    case 'subscription_cancelled':
    case 'payment_failed':
      await handlePaymentFailure(body, 'paddle', context);
      break;
    case 'subscription_updated':
      await handleSubscriptionUpdate(body, 'paddle', context);
      break;
  }

  sendJson(res, 200, { received: true });
}

async function handlePaymentSuccess(data: any, provider: 'stripe' | 'paddle', context: ServerContext): Promise<void> {
  // Extract license key from metadata
  const licenseKey = data.metadata?.license_key || data.subscription?.metadata?.license_key;
  if (!licenseKey) return;

  const license = await context.database.getLicense(licenseKey);
  if (!license) return;

  // Update license status to active
  await context.database.updateLicense(licenseKey, { status: 'active' });

  // Record subscription event
  const event: SubscriptionEvent = {
    id: `evt_${Date.now()}_${Math.random().toString(36).slice(2, 9)}`,
    type: 'payment.succeeded',
    licenseKey,
    plan: license.plan,
    customerId: license.metadata.customerId,
    timestamp: new Date().toISOString(),
    payload: { provider, data }
  };

  await context.database.createSubscriptionEvent(event);
}

async function handlePaymentFailure(data: any, provider: 'stripe' | 'paddle', context: ServerContext): Promise<void> {
  const licenseKey = data.metadata?.license_key || data.subscription?.metadata?.license_key;
  if (!licenseKey) return;

  // Mark license as past_due or expired based on grace period
  await context.database.updateLicense(licenseKey, { status: 'expired' });

  const license = await context.database.getLicense(licenseKey);
  if (!license) return;

  const event: SubscriptionEvent = {
    id: `evt_${Date.now()}_${Math.random().toString(36).slice(2, 9)}`,
    type: 'payment.failed',
    licenseKey,
    plan: license.plan,
    customerId: license.metadata.customerId,
    timestamp: new Date().toISOString(),
    payload: { provider, data }
  };

  await context.database.createSubscriptionEvent(event);
}

async function handleSubscriptionUpdate(data: any, provider: 'stripe' | 'paddle', context: ServerContext): Promise<void> {
  const licenseKey = data.metadata?.license_key || data.subscription?.metadata?.license_key;
  if (!licenseKey) return;

  const license = await context.database.getLicense(licenseKey);
  if (!license) return;

  // Update plan if changed
  const newPlan = data.items?.data[0]?.price?.metadata?.plan || data.plan || license.plan;
  if (newPlan !== license.plan) {
    await context.database.updateLicense(licenseKey, { plan: newPlan as any });
  }

  const event: SubscriptionEvent = {
    id: `evt_${Date.now()}_${Math.random().toString(36).slice(2, 9)}`,
    type: 'subscription.updated',
    licenseKey,
    plan: newPlan as any,
    customerId: license.metadata.customerId,
    timestamp: new Date().toISOString(),
    payload: { provider, data }
  };

  await context.database.createSubscriptionEvent(event);
}

async function handleOfflineToken(req: IncomingMessage, res: ServerResponse, context: ServerContext): Promise<void> {
  const body = await parseBody(req) as { licenseKey: string; deviceId: string };

  if (!body.licenseKey || !body.deviceId) {
    sendError(res, 400, 'INVALID_KEY_FORMAT', 'License key and device ID are required');
    return;
  }

  const license = await context.database.getLicense(body.licenseKey);
  if (!license) {
    sendError(res, 404, 'KEY_NOT_FOUND', 'License not found');
    return;
  }

  const device = await context.database.getDevice(body.deviceId);
  if (!device || device.licenseKey !== body.licenseKey) {
    sendError(res, 404, 'DEVICE_MISMATCH', 'Device not found or mismatch');
    return;
  }

  const token = context.validator.generateOfflineToken(license, device);

  sendJson(res, 200, { token, expiresAt: license.expiresAt });
}

async function handleValidateOffline(req: IncomingMessage, res: ServerResponse, context: ServerContext): Promise<void> {
  const body = await parseBody(req) as { token: string };

  if (!body.token) {
    sendError(res, 400, 'INVALID_KEY_FORMAT', 'Token is required');
    return;
  }

  const result = context.validator.validateOfflineToken(body.token);

  if (result.valid) {
    sendJson(res, 200, { valid: true, payload: result.payload });
  } else {
    sendJson(res, 401, { valid: false, error: result.error, errorCode: 'SIGNATURE_INVALID' });
  }
}

async function handleUsageStats(req: IncomingMessage, res: ServerResponse, context: ServerContext, path: string): Promise<void> {
  const key = path.split('/api/v1/license/')[1]?.split('/usage')[0];
  if (!key) {
    sendError(res, 400, 'INVALID_KEY_FORMAT', 'License key is required');
    return;
  }

  const stats = await context.validator.getUsageStats(key);
  if (!stats) {
    sendError(res, 404, 'KEY_NOT_FOUND', 'License not found');
    return;
  }

  sendJson(res, 200, stats);
}