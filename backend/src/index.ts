/**
 * DEMON GROUP - Licensing Server Entry Point
 * Main CLI for starting the licensing backend server.
 */

import { createLicenseServer, ServerContext } from './server.js';
import type { LicenseBackendConfig } from './types.js';
import { fileURLToPath } from 'url';
import { dirname, resolve } from 'path';
import { readFileSync, existsSync } from 'fs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);

interface CLIArgs {
  port?: number;
  host?: string;
  dbPath?: string;
  dbType?: 'sqlite' | 'postgres' | 'memory';
  postgresUrl?: string;
  signingSecret?: string;
  stripeSecret?: string;
  stripeEndpoint?: string;
  paddleSecret?: string;
  paddleEndpoint?: string;
  corsOrigin?: string | string[];
  logLevel?: 'debug' | 'info' | 'warn' | 'error';
  help?: boolean;
  version?: boolean;
}

function parseArgs(): CLIArgs {
  const args: CLIArgs = {};
  const argv = process.argv.slice(2);

  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i]!;

    switch (arg) {
      case '-p':
      case '--port':
        args.port = parseInt(argv[++i] || '', 10);
        break;
      case '-h':
      case '--host':
        args.host = argv[++i] || '';
        break;
      case '--db-path':
        args.dbPath = argv[++i] || '';
        break;
      case '--db-type':
        args.dbType = (argv[++i] || 'sqlite') as 'sqlite' | 'postgres' | 'memory';
        break;
      case '--postgres-url':
        args.postgresUrl = argv[++i] || '';
        break;
      case '--signing-secret':
        args.signingSecret = argv[++i] || '';
        break;
      case '--stripe-secret':
        args.stripeSecret = argv[++i] || '';
        break;
      case '--stripe-endpoint':
        args.stripeEndpoint = argv[++i] || '';
        break;
      case '--paddle-secret':
        args.paddleSecret = argv[++i] || '';
        break;
      case '--paddle-endpoint':
        args.paddleEndpoint = argv[++i] || '';
        break;
      case '--cors-origin':
        args.corsOrigin = argv[++i] || '';
        break;
      case '--log-level':
        args.logLevel = (argv[++i] || 'info') as 'debug' | 'info' | 'warn' | 'error';
        break;
      case '--help':
        args.help = true;
        break;
      case '--version':
        args.version = true;
        break;
      default:
        if (arg.startsWith('--')) {
          console.error(`Unknown option: ${arg}`);
          process.exit(1);
        }
    }
  }

  return args;
}

function loadConfigFile(): Partial<LicenseBackendConfig> | null {
  const configPath = resolve(process.cwd(), 'config.json');
  if (!existsSync(configPath)) {
    return null;
  }

  try {
    const content = readFileSync(configPath, 'utf-8');
    return JSON.parse(content);
  } catch (error) {
    console.warn(`Failed to load config file: ${error}`);
    return null;
  }
}

function buildConfig(args: CLIArgs): LicenseBackendConfig {
  const fileConfig = loadConfigFile() || {};

  const envConfig: Partial<LicenseBackendConfig> = {
    port: parseInt(process.env['PORT'] || '', 10) || undefined,
    host: process.env['HOST'] || undefined,
    database: {
      type: (process.env['DB_TYPE'] as 'sqlite' | 'postgres' | 'memory') || 'sqlite',
      path: process.env['DB_PATH'] || undefined,
      connectionString: process.env['DATABASE_URL'] || undefined
    },
    signing: {
      secret: process.env['SIGNING_SECRET'] || '',
      algorithm: 'HS256'
    },
    webhooks: {
      stripe: process.env['STRIPE_WEBHOOK_SECRET'] ? {
        secret: process.env['STRIPE_WEBHOOK_SECRET']!,
        endpoint: process.env['STRIPE_WEBHOOK_ENDPOINT'] || '/webhooks/stripe'
      } : undefined,
      paddle: process.env['PADDLE_WEBHOOK_SECRET'] ? {
        publicKey: process.env['PADDLE_WEBHOOK_SECRET']!,
        endpoint: process.env['PADDLE_WEBHOOK_ENDPOINT'] || '/webhooks/paddle'
      } : undefined
    },
    cors: {
      origin: process.env['CORS_ORIGIN']?.split(',') || ['*'],
      credentials: true
    }
  };

  const defaultConfig: LicenseBackendConfig = {
    port: 3000,
    host: '0.0.0.0',
    database: {
      type: 'sqlite',
      path: resolve(process.cwd(), '.demon-group', 'licensing.db')
    },
    signing: {
      secret: 'dev-secret-change-in-production',
      algorithm: 'HS256'
    },
    rateLimit: {
      windowMs: 60000,
      maxRequests: 100
    },
    webhooks: {},
    cors: {
      origin: ['*'],
      credentials: true
    }
  };

  return deepMerge(defaultConfig, fileConfig, envConfig, args as any);
}

function deepMerge(target: any, ...sources: any[]): any {
  const result = { ...target };
  for (const source of sources) {
    if (!source) continue;
    for (const key of Object.keys(source)) {
      if (source[key] !== undefined) {
        if (typeof source[key] === 'object' && source[key] !== null && !Array.isArray(source[key])) {
          result[key] = deepMerge(result[key] || {}, source[key]);
        } else {
          result[key] = source[key];
        }
      }
    }
  }
  return result;
}

function printHelp(): void {
  console.log(`
DEMON GROUP Licensing Server

Usage: demon-licensing [options]

Options:
  -p, --port <number>           Server port (default: 3000)
  -h, --host <string>           Server host (default: 0.0.0.0)
      --db-path <path>          SQLite database path
      --db-type <type>          Database type: sqlite, postgres, memory (default: sqlite)
      --postgres-url <url>      PostgreSQL connection string
      --signing-secret <secret> JWT signing secret (required for production)
      --stripe-secret <secret>  Stripe webhook signing secret
      --stripe-endpoint <path>  Stripe webhook endpoint (default: /webhooks/stripe)
      --paddle-secret <secret>  Paddle webhook signing secret
      --paddle-endpoint <path>  Paddle webhook endpoint (default: /webhooks/paddle)
      --cors-origin <origin>    CORS origin(s), comma-separated (default: *)
      --log-level <level>       Log level: debug, info, warn, error (default: info)
      --help                    Show this help
      --version                 Show version

Environment variables:
  PORT, HOST, DB_TYPE, DB_PATH, DATABASE_URL
  SIGNING_SECRET, STRIPE_WEBHOOK_SECRET, STRIPE_WEBHOOK_ENDPOINT
  PADDLE_WEBHOOK_SECRET, PADDLE_WEBHOOK_ENDPOINT
  CORS_ORIGIN, LOG_LEVEL

Config file: ./config.json (optional)
`);
}

function printVersion(): void {
  console.log('DEMON GROUP Licensing Server v1.0.0');
}

let serverContext: ServerContext | null = null;

async function shutdown(signal: string): Promise<void> {
  console.log(`\n[DEMON GROUP Licensing] Received ${signal}, shutting down...`);

  if (serverContext) {
    try {
      await serverContext.database.close();
      console.log('[DEMON GROUP Licensing] Database closed');
    } catch (error) {
      console.error('Error closing database:', error);
    }
  }

  console.log('[DEMON GROUP Licensing] Shutdown complete');
  process.exit(0);
}

async function main(): Promise<void> {
  const args = parseArgs();

  if (args.help) {
    printHelp();
    process.exit(0);
  }

  if (args.version) {
    printVersion();
    process.exit(0);
  }

  const config = buildConfig(args);

  if (config.signing.secret === 'dev-secret-change-in-production' && process.env['NODE_ENV'] === 'production') {
    console.error('ERROR: SIGNING_SECRET must be set in production!');
    process.exit(1);
  }

  console.log('[DEMON GROUP Licensing] Starting server...');
  console.log(`  Host: ${config.host}`);
  console.log(`  Port: ${config.port}`);
  console.log(`  Database: ${config.database.type}${config.database.path ? ` (${config.database.path})` : ''}`);
  console.log(`  CORS: ${Array.isArray(config.cors.origin) ? config.cors.origin.join(', ') : config.cors.origin}`);

  const { context, start, stop } = await createLicenseServer(config);
  serverContext = context;

  process.on('SIGINT', () => shutdown('SIGINT'));
  process.on('SIGTERM', () => shutdown('SIGTERM'));
  process.on('unhandledRejection', (reason) => {
    console.error('Unhandled rejection:', reason);
  });
  process.on('uncaughtException', (error) => {
    console.error('Uncaught exception:', error);
    shutdown('uncaughtException');
  });

  await start();

  console.log('[DEMON GROUP Licensing] Server ready');
  console.log('[DEMON GROUP Licensing] Press Ctrl+C to stop');
}

main().catch((error) => {
  console.error('Fatal error:', error);
  process.exit(1);
});
