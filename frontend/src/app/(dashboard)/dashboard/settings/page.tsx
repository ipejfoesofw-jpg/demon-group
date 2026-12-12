'use client'

import { useState } from 'react'
import { Card, CardHeader, CardTitle, CardContent, CardFooter } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { Select, SelectTrigger, SelectValue, SelectContent, SelectItem } from '@/components/ui/Select'
import { Tabs, TabsList, Tab, TabPanel } from '@/components/ui/Tabs'
import { Textarea } from '@/components/ui/Input'
import { Switch } from '@/components/ui/Switch'
import { cn, formatRelativeTime } from '@/lib/utils'
import {
  User,
  Shield,
  Key,
  Globe,
  Bell,
  Palette,
  Database,
  Server,
  GitBranch,
  Mail,
  Lock,
  Eye,
  EyeOff,
  Save,
  Loader2,
  CheckCircle,
  XCircle,
  Trash2,
  Plus,
  Copy,
  Download,
  Upload,
  Settings as SettingsIcon,
  Users,
  CreditCard,
  BarChart2,
  Zap,
  ShieldCheck,
  AlertTriangle,
} from 'lucide-react'

export default function SettingsPage() {
  const [activeTab, setActiveTab] = useState<'profile' | 'security' | 'notifications' | 'appearance' | 'integrations' | 'billing' | 'team' | 'advanced'>('profile')
  const [saving, setSaving] = useState<string | null>(null)
  const [showApiKey, setShowApiKey] = useState(false)
  const [apiKeys, setApiKeys] = useState([
    { id: 'key-1', name: 'Production API', key: 'tg_live_abc123...', created: '2024-01-10', lastUsed: '2024-01-16', status: 'active' },
    { id: 'key-2', name: 'Development', key: 'tg_test_xyz789...', created: '2024-01-12', lastUsed: '2024-01-15', status: 'active' },
    { id: 'key-3', name: 'CI/CD Pipeline', key: 'tg_live_def456...', created: '2024-01-08', lastUsed: '2024-01-14', status: 'revoked' },
  ])

  const handleSave = (section: string) => {
    setSaving(section)
    setTimeout(() => {
      setSaving(null)
    }, 1000)
  }

  return (
    <div className="p-4 md:p-6 space-y-6">
      <div className="flex items-center gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-white">Settings</h1>
          <p className="text-trustguard-teal-light mt-1">Configure your TrustGuard AI workspace</p>
        </div>
      </div>

      <Tabs value={activeTab} onValueChange={(tab: string) => setActiveTab(tab as "profile" | "security" | "notifications" | "appearance" | "integrations" | "billing" | "team" | "advanced")} className="space-y-6">
        <TabsList className="grid w-full grid-cols-4 md:grid-cols-8 gap-1 bg-trustguard-surface/50 p-1 rounded-xl border border-trustguard-border">
          <Tab value="profile" className="gap-1"><User className="h-4 w-4" /><span className="hidden sm:inline">Profile</span></Tab>
          <Tab value="security" className="gap-1"><Shield className="h-4 w-4" /><span className="hidden sm:inline">Security</span></Tab>
          <Tab value="notifications" className="gap-1"><Bell className="h-4 w-4" /><span className="hidden sm:inline">Notifications</span></Tab>
          <Tab value="appearance" className="gap-1"><Palette className="h-4 w-4" /><span className="hidden sm:inline">Appearance</span></Tab>
          <Tab value="integrations" className="gap-1"><GitBranch className="h-4 w-4" /><span className="hidden sm:inline">Integrations</span></Tab>
          <Tab value="billing" className="gap-1"><CreditCard className="h-4 w-4" /><span className="hidden sm:inline">Billing</span></Tab>
          <Tab value="team" className="gap-1"><Users className="h-4 w-4" /><span className="hidden sm:inline">Team</span></Tab>
          <Tab value="advanced" className="gap-1"><SettingsIcon className="h-4 w-4" /><span className="hidden sm:inline">Advanced</span></Tab>
        </TabsList>

        {/* Profile Tab */}
        <TabPanel value="profile" className="space-y-6">
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <Card variant="elevated" padding="lg">
              <CardHeader>
                <CardTitle>Profile Picture</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4 text-center">
                <div className="relative inline-block">
                  <div className="w-32 h-32 rounded-full bg-gradient-to-br from-trustguard-teal to-trustguard-yellow flex items-center justify-center text-4xl font-bold text-white mx-auto">
                    AJ
                  </div>
                  <Button variant="outline" size="sm" className="absolute bottom-0 right-0 -translate-x-1/2 translate-y-1/2" style={{ transform: 'translate(-50%, 50%)' }}>
                    <Upload className="h-4 w-4" />
                  </Button>
                </div>
                <div>
                  <p className="text-sm text-gray-400">Click to upload new avatar</p>
                  <p className="text-xs text-gray-500">JPG, PNG up to 2MB</p>
                </div>
                <Button variant="outline" onClick={() => handleSave('profile')}>
                  <Save className="h-4 w-4 mr-2" />
                  Save Changes
                </Button>
              </CardContent>
            </Card>

            <Card variant="elevated" padding="lg" className="lg:col-span-2">
              <CardHeader>
                <CardTitle>Personal Information</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-300 mb-1">Full Name</label>
                    <Input defaultValue="Alex Johnson" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-300 mb-1">Email</label>
                    <Input type="email" defaultValue="alex@trustguard.ai" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-300 mb-1">Username</label>
                    <Input defaultValue="alexj" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-300 mb-1">Role</label>
                    <Input defaultValue="Security Analyst" disabled />
                  </div>
                  <div className="md:col-span-2">
                    <label className="block text-sm font-medium text-gray-300 mb-1">Bio</label>
                    <Textarea 
                      defaultValue="Senior security analyst specializing in synthetic media detection and adversarial ML. 5+ years experience in cybersecurity and AI safety."
                      rows={3}
                    />
                  </div>
                  <div className="md:col-span-2">
                    <label className="block text-sm font-medium text-gray-300 mb-1">Timezone</label>
                    <Select>
                      <SelectTrigger className="w-full"><SelectValue placeholder="Select timezone" /></SelectTrigger>
                      <SelectContent>
                        <SelectItem value="utc">UTC</SelectItem>
                        <SelectItem value="est">EST (UTC-5)</SelectItem>
                        <SelectItem value="pst">PST (UTC-8)</SelectItem>
                        <SelectItem value="cet">CET (UTC+1)</SelectItem>
                        <SelectItem value="jst">JST (UTC+9)</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                </div>
                <Button onClick={() => handleSave('profile')}>
                  <Save className="h-4 w-4 mr-2" />
                  Save Profile
                </Button>
              </CardContent>
            </Card>
          </div>
        </TabPanel>

        {/* Security Tab */}
        <TabPanel value="security" className="space-y-6">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <Card variant="elevated" padding="lg">
              <CardHeader className="flex items-center justify-between">
                <CardTitle className="flex items-center gap-2">
                  <Key className="h-5 w-5" />
                  API Keys
                </CardTitle>
                <Button size="sm" className="gap-1">
                  <Plus className="h-4 w-4" />
                  Create Key
                </Button>
              </CardHeader>
              <CardContent className="space-y-4">
                {apiKeys.map((key) => (
                  <div key={key.id} className="p-4 rounded-xl bg-trustguard-surface border border-trustguard-border">
                    <div className="flex items-center justify-between mb-3">
                      <div>
                        <p className="font-medium text-white">{key.name}</p>
                        <p className="text-sm text-gray-400">Created {formatRelativeTime(key.created)} • Last used {formatRelativeTime(key.lastUsed)}</p>
                      </div>
                      <Badge variant={key.status === 'active' ? 'success' : 'outline'} dot>
                        {key.status}
                      </Badge>
                    </div>
                    <div className="flex items-center gap-3">
                      <code className={cn('flex-1 font-mono text-sm bg-black/50 px-3 py-2 rounded-lg', !showApiKey && 'text-trustguard-teal')}>
                        {showApiKey ? key.key : '••••••••••••••••'}
                      </code>
                      <Button variant="ghost" size="icon" onClick={() => setShowApiKey(!showApiKey)} className="p-2">
                        {showApiKey ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                      </Button>
                      <Button variant="ghost" size="icon" className="p-2">
                        <Copy className="h-4 w-4" />
                      </Button>
                      {key.status === 'active' && (
                        <Button variant="ghost" size="icon" className="p-2 text-trustguard-red">
                          <Trash2 className="h-4 w-4" />
                        </Button>
                      )}
                    </div>
                  </div>
                ))}
              </CardContent>
            </Card>

            <Card variant="elevated" padding="lg">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Shield className="h-5 w-5" />
                  Two-Factor Authentication
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="font-medium text-white">Authenticator App</p>
                    <p className="text-sm text-gray-400">Use Google Authenticator, Authy, or similar</p>
                  </div>
                  <Badge variant="success" dot>Enabled</Badge>
                </div>
                <div className="p-4 rounded-xl bg-trustguard-surface border border-trustguard-border">
                  <p className="text-sm text-gray-400 mb-2">Backup Codes</p>
                  <div className="grid grid-cols-2 gap-2 font-mono text-sm">
                    {Array.from({length: 8}, (_, i) => (
                      <code key={i} className="bg-black/50 px-2 py-1 rounded">ABCD-EFGH</code>
                    ))}
                  </div>
                  <Button variant="outline" size="sm" className="mt-3">
                    <Download className="h-4 w-4 mr-2" />
                    Download Backup Codes
                  </Button>
                </div>
                <Button variant="outline" className="w-full">
                  <Key className="h-4 w-4 mr-2" />
                  Regenerate Backup Codes
                </Button>
              </CardContent>
            </Card>

            <Card variant="elevated" padding="lg">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Lock className="h-5 w-5" />
                  Password
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-3">
                  <Input type="password" placeholder="Current password" />
                  <Input type="password" placeholder="New password" />
                  <Input type="password" placeholder="Confirm new password" />
                </div>
                <div className="p-3 rounded-lg bg-trustguard-yellow/10 border border-trustguard-yellow/20 text-sm text-trustguard-yellow">
                  <strong>Password Requirements:</strong> Minimum 12 characters, uppercase, lowercase, number, special character
                </div>
                <Button onClick={() => handleSave('security')}>
                  <Save className="h-4 w-4 mr-2" />
                  Update Password
                </Button>
              </CardContent>
            </Card>

            <Card variant="elevated" padding="lg">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <ShieldCheck className="h-5 w-5" />
                  Session Management
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-3">
                  {[
                    { device: 'Chrome on macOS (Current)', location: 'San Francisco, US', lastActive: 'Just now', current: true },
                    { device: 'Firefox on Windows', location: 'New York, US', lastActive: '2 hours ago', current: false },
                    { device: 'Safari on iPhone', location: 'Los Angeles, US', lastActive: '1 day ago', current: false },
                    { device: 'Chrome on Linux', location: 'London, UK', lastActive: '3 days ago', current: false },
                  ].map((session, i) => (
                    <div key={i} className="flex items-center justify-between p-3 rounded-lg bg-trustguard-surface border border-trustguard-border">
                      <div className="flex items-center gap-3">
                        <div className="w-10 h-10 rounded-lg bg-trustguard-teal/10 flex items-center justify-center">
                          <Server className="h-5 w-5 text-trustguard-teal" />
                        </div>
                        <div>
                          <p className="font-medium text-white">{session.device} {session.current && <Badge variant="success" size="sm">Current</Badge>}</p>
                          <p className="text-sm text-gray-400">{session.location} • {session.lastActive}</p>
                        </div>
                      </div>
                      {!session.current && (
                        <Button variant="ghost" size="sm" className="text-trustguard-red">
                          <Lock className="h-4 w-4 mr-1" />
                          Revoke
                        </Button>
                      )}
                    </div>
                  ))}
                </div>
                <Button variant="outline" className="w-full text-trustguard-red">
                  <Lock className="h-4 w-4 mr-2" />
                  Revoke All Other Sessions
                </Button>
              </CardContent>
            </Card>
          </div>
        </TabPanel>

        {/* Notifications Tab */}
        <TabPanel value="notifications" className="space-y-6">
          <Card variant="elevated" padding="lg">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Bell className="h-5 w-5" />
                Notification Preferences
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-6">
              {[
                { category: 'Investigation Alerts', items: [
                  { id: 'inv-complete', label: 'Investigation completed', desc: 'Notify when an investigation finishes', enabled: true },
                  { id: 'inv-failed', label: 'Investigation failed', desc: 'Notify when an investigation fails', enabled: true },
                  { id: 'inv-high-confidence', label: 'High confidence detection', desc: 'Notify when detection confidence > 95%', enabled: false },
                ]},
                { category: 'Pipeline Alerts', items: [
                  { id: 'pipe-queue-full', label: 'Queue backlog', desc: 'Notify when job queue exceeds threshold', enabled: true },
                  { id: 'pipe-slow', label: 'Slow processing', desc: 'Notify when avg processing time exceeds SLA', enabled: false },
                  { id: 'pipe-error-rate', label: 'High error rate', desc: 'Notify when error rate > 5%', enabled: true },
                ]},
                { category: 'Red Team Alerts', items: [
                  { id: 'rt-finding', label: 'New finding discovered', desc: 'Notify when red team finds vulnerability', enabled: true },
                  { id: 'rt-campaign-complete', label: 'Campaign completed', desc: 'Notify when red team campaign finishes', enabled: true },
                  { id: 'rt-critical', label: 'Critical severity finding', desc: 'Immediate alert for critical findings', enabled: true },
                ]},
                { category: 'System Alerts', items: [
                  { id: 'sys-maintenance', label: 'Scheduled maintenance', desc: 'Notify before planned maintenance windows', enabled: true },
                  { id: 'sys-update', label: 'Platform updates', desc: 'Notify about new features and updates', enabled: false },
                  { id: 'sys-security', label: 'Security advisories', desc: 'Critical security announcements', enabled: true },
                ]},
              ].map((group) => (
                <div key={group.category} className="space-y-4">
                  <h4 className="font-medium text-white flex items-center gap-2">
                    <AlertTriangle className="h-4 w-4 text-trustguard-yellow" />
                    {group.category}
                  </h4>
                  <div className="space-y-3 ml-6 border-l border-trustguard-border pl-4">
                    {group.items.map((item) => (
                      <div key={item.id} className="flex items-center justify-between p-3 rounded-lg bg-trustguard-surface/50">
                        <div>
                          <p className="font-medium text-white">{item.label}</p>
                          <p className="text-sm text-gray-400">{item.desc}</p>
                        </div>
                        <Switch checked={item.enabled} onChange={() => {}} />
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </CardContent>
          </Card>

          <Card variant="elevated" padding="lg">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Mail className="h-5 w-5" />
                Email Preferences
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex items-center justify-between p-3 rounded-lg bg-trustguard-surface border border-trustguard-border">
                <div>
                  <p className="font-medium text-white">Email Notifications</p>
                  <p className="text-sm text-gray-400">Receive notifications via email</p>
                </div>
                <Switch checked={true} onChange={() => {}} />
              </div>
              <div className="flex items-center justify-between p-3 rounded-lg bg-trustguard-surface border border-trustguard-border">
                <div>
                  <p className="font-medium text-white">Weekly Digest</p>
                  <p className="text-sm text-gray-400">Summary of activity every Monday</p>
                </div>
                <Switch checked={false} onChange={() => {}} />
              </div>
              <div className="flex items-center justify-between p-3 rounded-lg bg-trustguard-surface border border-trustguard-border">
                <div>
                  <p className="font-medium text-white">Security Alerts</p>
                  <p className="text-sm text-gray-400">Immediate email for critical security events</p>
                </div>
                <Switch checked={true} onChange={() => {}} />
              </div>
              <div className="flex items-center justify-between p-3 rounded-lg bg-trustguard-surface border border-trustguard-border">
                <div>
                  <p className="font-medium text-white">Marketing Emails</p>
                  <p className="text-sm text-gray-400">Product updates, tips, and announcements</p>
                </div>
                <Switch checked={false} onChange={() => {}} />
              </div>
            </CardContent>
          </Card>
        </TabPanel>

        {/* Appearance Tab */}
        <TabPanel value="appearance" className="space-y-6">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <Card variant="elevated" padding="lg">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Palette className="h-5 w-5" />
                  Theme
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-3 gap-4">
                  {[
                    { id: 'dark', name: 'Dark', icon: '🌙', desc: 'Dark mode (default)' },
                    { id: 'light', name: 'Light', icon: '☀️', desc: 'Light mode' },
                    { id: 'system', name: 'System', icon: '💻', desc: 'Follow system preference' },
                  ].map((theme) => (
                    <Button
                      key={theme.id}
                      variant="outline"
                      className="h-32 flex-col gap-3 p-6 border-2 transition-all"
                    >
                      <span className="text-4xl">{theme.icon}</span>
                      <span className="font-medium">{theme.name}</span>
                      <span className="text-xs text-gray-400">{theme.desc}</span>
                    </Button>
                  ))}
                </div>
              </CardContent>
            </Card>

            <Card variant="elevated" padding="lg">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Zap className="h-5 w-5" />
                  Accent Color
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex flex-wrap gap-3">
                  {[
                    { name: 'Teal (Default)', value: 'teal', color: '#00d4aa' },
                    { name: 'Blue', value: 'blue', color: '#3b82f6' },
                    { name: 'Purple', value: 'purple', color: '#a855f7' },
                    { name: 'Orange', value: 'orange', color: '#f97316' },
                    { name: 'Green', value: 'green', color: '#22c55e' },
                    { name: 'Red', value: 'red', color: '#ef4444' },
                  ].map((accent) => (
                    <Button
                      key={accent.value}
                      variant="outline"
                      className="flex items-center gap-3 px-4 py-3 border-2 transition-all"
                      style={{ borderColor: accent.value === 'teal' ? accent.color : 'transparent' }}
                    >
                      <div className="w-6 h-6 rounded-full" style={{ backgroundColor: accent.color }} />
                      <span>{accent.name}</span>
                    </Button>
                  ))}
                </div>
              </CardContent>
            </Card>

            <Card variant="elevated" padding="lg">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <BarChart2 className="h-5 w-5" />
                  Dashboard Density
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-3 gap-4">
                  {['Compact', 'Comfortable', 'Spacious'].map((density, i) => (
                    <Button
                      key={density}
                      variant="outline"
                      className="h-28 flex-col gap-2 p-4 border-2"
                    >
                      <div className="w-full h-16 bg-trustguard-surface rounded border border-trustguard-border flex items-center justify-center">
                        <span className="text-xs text-gray-400">Preview</span>
                      </div>
                      <span className="font-medium">{density}</span>
                    </Button>
                  ))}
                </div>
              </CardContent>
            </Card>

            <Card variant="elevated" padding="lg">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Eye className="h-5 w-5" />
                  Display Options
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-3">
                  {[
                    { id: 'animations', label: 'Animations', desc: 'Enable UI animations and transitions', enabled: true },
                    { id: 'reduced-motion', label: 'Reduced Motion', desc: 'Minimize motion for accessibility', enabled: false },
                    { id: 'high-contrast', label: 'High Contrast', desc: 'Increase contrast for better visibility', enabled: false },
                    { id: 'compact-sidebar', label: 'Compact Sidebar', desc: 'Show only icons in sidebar', enabled: false },
                    { id: 'show-tooltips', label: 'Tooltips', desc: 'Show helpful tooltips on hover', enabled: true },
                  ].map((opt) => (
                    <div key={opt.id} className="flex items-center justify-between p-3 rounded-lg bg-trustguard-surface border border-trustguard-border">
                      <div>
                        <p className="font-medium text-white">{opt.label}</p>
                        <p className="text-sm text-gray-400">{opt.desc}</p>
                      </div>
                      <Switch checked={opt.enabled} onChange={() => {}} />
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </div>
        </TabPanel>

        {/* Integrations Tab */}
        <TabPanel value="integrations" className="space-y-6">
          <Card variant="elevated" padding="lg">
            <CardHeader className="flex items-center justify-between">
              <CardTitle className="flex items-center gap-2">
                <GitBranch className="h-5 w-5" />
                Connected Integrations
              </CardTitle>
              <Button variant="outline" size="sm" className="gap-1">
                <Plus className="h-4 w-4" />
                Add Integration
              </Button>
            </CardHeader>
            <CardContent className="space-y-4">
              {[
                { name: 'GitHub', icon: GitBranch, status: 'connected', desc: 'Repository access for CI/CD', actions: ['Repositories', 'Webhooks', 'Settings'] },
                { name: 'Slack', icon: Mail, status: 'connected', desc: 'Notifications and alerts', actions: ['Channels', 'Test', 'Settings'] },
                { name: 'PagerDuty', icon: AlertTriangle, status: 'disconnected', desc: 'Incident management', actions: ['Connect'] },
                { name: 'Jira', icon: SettingsIcon, status: 'disconnected', desc: 'Issue tracking', actions: ['Connect'] },
                { name: 'Datadog', icon: BarChart2, status: 'connected', desc: 'Monitoring and observability', actions: ['Dashboards', 'Settings'] },
                { name: 'Splunk', icon: Database, status: 'disconnected', desc: 'Log aggregation', actions: ['Connect'] },
              ].map((integration) => (
                <div key={integration.name} className="flex items-center justify-between p-4 rounded-xl bg-trustguard-surface border border-trustguard-border">
                  <div className="flex items-center gap-4">
                    <div className={cn('p-3 rounded-xl', integration.status === 'connected' ? 'bg-trustguard-green/10' : 'bg-gray-500/10')}>
                      <integration.icon className={cn('h-6 w-6', integration.status === 'connected' ? 'text-trustguard-green' : 'text-gray-500')} />
                    </div>
                    <div>
                      <div className="flex items-center gap-2">
                        <p className="font-bold text-white">{integration.name}</p>
                        <Badge variant={integration.status === 'connected' ? 'success' : 'outline'} size="sm" dot>
                          {integration.status}
                        </Badge>
                      </div>
                      <p className="text-sm text-gray-400">{integration.desc}</p>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    {integration.actions.map((action) => (
                      <Button key={action} variant="ghost" size="sm">{action}</Button>
                    ))}
                  </div>
                </div>
              ))}
            </CardContent>
          </Card>

          <Card variant="elevated" padding="lg">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Server className="h-5 w-5" />
                Detection Providers
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              {[
                { name: 'Reality Defender', status: 'active', latency: '8.2s', accuracy: '96.2%', config: true },
                { name: 'Pindrop', status: 'active', latency: '5.4s', accuracy: '94.8%', config: true },
                { name: 'Hive Moderation', status: 'active', latency: '3.1s', accuracy: '93.5%', config: true },
                { name: 'Sensity', status: 'inactive', latency: '4.8s', accuracy: '95.1%', config: false },
                { name: 'Microsoft Video Auth', status: 'active', latency: '6.2s', accuracy: '92.9%', config: true },
                { name: 'Custom Model Endpoint', status: 'configured', latency: '2.1s', accuracy: 'N/A', config: true },
              ].map((provider) => (
                <div key={provider.name} className="flex items-center justify-between p-4 rounded-xl bg-trustguard-surface border border-trustguard-border">
                  <div className="flex items-center gap-4">
                    <div className={cn('w-3 h-3 rounded-full', provider.status === 'active' ? 'bg-trustguard-green' : provider.status === 'configured' ? 'bg-trustguard-yellow' : 'bg-gray-500')} />
                    <div>
                      <p className="font-bold text-white">{provider.name}</p>
                      <p className="text-sm text-gray-400">Latency: {provider.latency} • Accuracy: {provider.accuracy}</p>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <Badge variant={provider.status === 'active' ? 'success' : provider.status === 'configured' ? 'warning' : 'outline'} size="sm">
                      {provider.status}
                    </Badge>
                    <Button variant="ghost" size="icon" className="p-2" disabled={!provider.config}>
                      <SettingsIcon className="h-4 w-4" />
                    </Button>
                    <Button variant="ghost" size="icon" className="p-2">
                      <Zap className="h-4 w-4" />
                    </Button>
                  </div>
                </div>
              ))}
            </CardContent>
          </Card>
        </TabPanel>

        {/* Billing Tab */}
        <TabPanel value="billing" className="space-y-6">
          <Card variant="elevated" padding="lg">
            <CardHeader className="flex items-center justify-between">
              <CardTitle className="flex items-center gap-2">
                <CreditCard className="h-5 w-5" />
                Current Plan
              </CardTitle>
              <Button variant="outline">Upgrade Plan</Button>
            </CardHeader>
            <CardContent className="space-y-6">
              <div className="p-6 rounded-xl bg-gradient-to-r from-trustguard-teal/20 to-trustguard-yellow/20 border border-trustguard-teal/30">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-trustguard-teal-light text-sm">Current Plan</p>
                    <h3 className="text-3xl font-bold text-white">Professional</h3>
                    <p className="text-gray-400 mt-1">$299/month • Billed monthly</p>
                  </div>
                  <Badge variant="success" className="text-lg px-4 py-2">Active</Badge>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {[
                  { label: 'Investigations/Month', value: '500', limit: '1,000', used: 50 },
                  { label: 'API Calls/Day', value: '10,000', limit: '50,000', used: 20 },
                  { label: 'Team Members', value: '5', limit: '10', used: 50 },
                ].map((metric) => (
                  <div key={metric.label} className="p-4 rounded-xl bg-trustguard-surface border border-trustguard-border">
                    <p className="text-sm text-gray-400">{metric.label}</p>
                    <p className="font-mono text-3xl font-bold text-white mt-1">{metric.value} / {metric.limit}</p>
                    <div className="mt-2 h-2 bg-trustguard-border rounded-full overflow-hidden">
                      <div className="h-full bg-trustguard-teal" style={{ width: `${metric.used}%` }} />
                    </div>
                    <p className="text-xs text-gray-500 mt-1">{metric.used}% used</p>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <Card variant="elevated" padding="lg">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <CreditCard className="h-5 w-5" />
                  Payment Method
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="p-4 rounded-xl bg-trustguard-surface border border-trustguard-border flex items-center justify-between">
                  <div className="flex items-center gap-4">
                    <div className="p-3 rounded-lg bg-trustguard-blue/10">
                      <CreditCard className="h-6 w-6 text-trustguard-blue" />
                    </div>
                    <div>
                      <p className="font-medium text-white">Visa ending in 4242</p>
                      <p className="text-sm text-gray-400">Expires 12/2026</p>
                    </div>
                  </div>
                  <Button variant="ghost" size="icon">
                    <SettingsIcon className="h-4 w-4" />
                  </Button>
                </div>
                <Button variant="outline" className="w-full gap-2">
                  <Plus className="h-4 w-4" />
                  Add Payment Method
                </Button>
              </CardContent>
            </Card>

            <Card variant="elevated" padding="lg">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Download className="h-5 w-5" />
                  Billing History
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                {[
                  { date: '2024-01-01', amount: '$299.00', status: 'paid', invoice: 'INV-2024-001' },
                  { date: '2023-12-01', amount: '$299.00', status: 'paid', invoice: 'INV-2023-012' },
                  { date: '2023-11-01', amount: '$299.00', status: 'paid', invoice: 'INV-2023-011' },
                  { date: '2023-10-01', amount: '$299.00', status: 'paid', invoice: 'INV-2023-010' },
                ].map((bill, i) => (
                  <div key={i} className="flex items-center justify-between p-3 rounded-lg bg-trustguard-surface border border-trustguard-border">
                    <div className="flex items-center gap-4">
                      <div>
                        <p className="font-medium text-white">{bill.invoice}</p>
                        <p className="text-sm text-gray-400">{formatRelativeTime(bill.date)}</p>
                      </div>
                    </div>
                    <div className="flex items-center gap-4">
                      <p className="font-mono text-white">{bill.amount}</p>
                      <Badge variant={bill.status === 'paid' ? 'success' : 'outline'} size="sm">{bill.status}</Badge>
                      <Button variant="ghost" size="icon" className="p-2">
                        <Download className="h-4 w-4" />
                      </Button>
                    </div>
                  </div>
                ))}
              </CardContent>
            </Card>
          </div>
        </TabPanel>

        {/* Team Tab */}
        <TabPanel value="team" className="space-y-6">
          <Card variant="elevated" padding="lg">
            <CardHeader className="flex items-center justify-between">
              <CardTitle className="flex items-center gap-2">
                <Users className="h-5 w-5" />
                Team Members
              </CardTitle>
              <Button className="gap-1">
                <Plus className="h-4 w-4" />
                Invite Member
              </Button>
            </CardHeader>
            <CardContent className="space-y-4">
              {[
                { name: 'Alex Johnson', email: 'alex@trustguard.ai', role: 'Owner', status: 'active', lastActive: 'Just now', avatar: 'AJ' },
                { name: 'Sarah Chen', email: 'sarah@trustguard.ai', role: 'Admin', status: 'active', lastActive: '2 hours ago', avatar: 'SC' },
                { name: 'Mike Rodriguez', email: 'mike@trustguard.ai', role: 'Analyst', status: 'active', lastActive: '1 day ago', avatar: 'MR' },
                { name: 'Emma Wilson', email: 'emma@trustguard.ai', role: 'Analyst', status: 'pending', lastActive: 'Never', avatar: 'EW' },
                { name: 'David Park', email: 'david@trustguard.ai', role: 'Viewer', status: 'active', lastActive: '3 days ago', avatar: 'DP' },
              ].map((member, i) => (
                <div key={i} className="flex items-center justify-between p-4 rounded-xl bg-trustguard-surface border border-trustguard-border">
                  <div className="flex items-center gap-4">
                    <div className="w-10 h-10 rounded-full bg-gradient-to-br from-trustguard-teal to-trustguard-yellow flex items-center justify-center text-sm font-bold text-white">
                      {member.avatar}
                    </div>
                    <div>
                      <p className="font-medium text-white">{member.name}</p>
                      <p className="text-sm text-gray-400">{member.email}</p>
                    </div>
                  </div>
                  <div className="flex items-center gap-4">
                    <Badge variant="outline" size="sm">{member.role}</Badge>
                    <Badge variant={member.status === 'active' ? 'success' : 'warning'} size="sm" dot>{member.status}</Badge>
                    <span className="text-sm text-gray-400 hidden sm:block">{member.lastActive}</span>
                    <Button variant="ghost" size="icon" className="p-2">
                      <SettingsIcon className="h-4 w-4" />
                    </Button>
                  </div>
                </div>
              ))}
            </CardContent>
          </Card>

          <Card variant="elevated" padding="lg">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Shield className="h-5 w-5" />
                Role Permissions
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead>
                    <tr className="border-b border-trustguard-border">
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Permission</th>
                      <th className="px-4 py-3 text-center text-xs font-medium text-gray-400 uppercase tracking-wider">Owner</th>
                      <th className="px-4 py-3 text-center text-xs font-medium text-gray-400 uppercase tracking-wider">Admin</th>
                      <th className="px-4 py-3 text-center text-xs font-medium text-gray-400 uppercase tracking-wider">Analyst</th>
                      <th className="px-4 py-3 text-center text-xs font-medium text-gray-400 uppercase tracking-wider">Viewer</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-trustguard-border">
                    {[
                      'View Investigations',
                      'Create Investigations',
                      'Delete Investigations',
                      'View Pipeline',
                      'Submit Jobs',
                      'Manage Pipeline',
                      'View Red Team',
                      'Run Campaigns',
                      'Manage Findings',
                      'View Team',
                      'Invite Members',
                      'Manage Roles',
                      'View Billing',
                      'Manage Billing',
                      'Manage Integrations',
                      'Manage API Keys',
                      'System Settings',
                    ].map((perm, i) => (
                      <tr key={i} className="hover:bg-trustguard-surface/50">
                        <td className="px-4 py-3 text-sm text-white">{perm}</td>
                        <td className="px-4 py-3 text-center"><CheckCircle className="h-4 w-4 text-trustguard-green mx-auto" /></td>
                        <td className="px-4 py-3 text-center"><CheckCircle className="h-4 w-4 text-trustguard-green mx-auto" /></td>
                        <td className="px-4 py-3 text-center">{['View Investigations','Create Investigations','View Pipeline','Submit Jobs','View Red Team','View Team'].includes(perm) ? <CheckCircle className="h-4 w-4 text-trustguard-green mx-auto" /> : <XCircle className="h-4 w-4 text-gray-500 mx-auto" />}</td>
                        <td className="px-4 py-3 text-center">{['View Investigations','View Pipeline','View Red Team','View Team'].includes(perm) ? <CheckCircle className="h-4 w-4 text-trustguard-green mx-auto" /> : <XCircle className="h-4 w-4 text-gray-500 mx-auto" />}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </CardContent>
          </Card>
        </TabPanel>

        {/* Advanced Tab */}
        <TabPanel value="advanced" className="space-y-6">
          <Card variant="elevated" padding="lg">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Database className="h-5 w-5" />
                Data & Privacy
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-6">
              <div className="space-y-4">
                {[
                  { label: 'Data Retention', desc: 'How long to keep investigation data', options: ['30 days', '90 days', '1 year', '3 years', '7 years', 'Indefinite'] },
                  { label: 'Evidence Retention', desc: 'How long to keep uploaded evidence files', options: ['7 days', '30 days', '90 days', '1 year', 'Indefinite'] },
                  { label: 'Log Retention', desc: 'How long to keep audit and access logs', options: ['30 days', '90 days', '1 year', '3 years', '7 years'] },
                  { label: 'Auto-delete Failed Jobs', desc: 'Automatically remove failed job artifacts', options: ['Immediately', '1 hour', '24 hours', '7 days', 'Never'] },
                ].map((item, i) => (
                  <div key={i} className="p-4 rounded-xl bg-trustguard-surface border border-trustguard-border">
                    <div className="flex items-center justify-between mb-2">
                      <div>
                        <p className="font-medium text-white">{item.label}</p>
                        <p className="text-sm text-gray-400">{item.desc}</p>
                      </div>
                      <Select>
                        <SelectTrigger className="w-48"><SelectValue placeholder="Select" /></SelectTrigger>
                        <SelectContent>
                          {item.options.map(opt => <SelectItem key={opt} value={opt}>{opt}</SelectItem>)}
                        </SelectContent>
                      </Select>
                    </div>
                  </div>
                ))}
              </div>
              <div className="pt-4 border-t border-trustguard-border">
                <Button variant="outline" className="w-full gap-2" onClick={() => handleSave('data')}>
                  <Save className="h-4 w-4" />
                  Save Data Settings
                </Button>
              </div>
            </CardContent>
          </Card>

          <Card variant="elevated" padding="lg">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Server className="h-5 w-5" />
                API & Webhooks
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-6">
              <div>
                <h4 className="font-medium text-white mb-4">Webhook Endpoints</h4>
                <div className="space-y-3">
                  {[
                    { url: 'https://api.trustguard.ai/webhooks/investigations', events: ['investigation.completed', 'investigation.failed'], status: 'active' },
                    { url: 'https://company.slack.com/services/hooks/investigations', events: ['investigation.completed'], status: 'active' },
                    { url: 'https://pagerduty.company.com/integrations/trustguard', events: ['investigation.failed', 'redteam.critical_finding'], status: 'inactive' },
                  ].map((webhook, i) => (
                    <div key={i} className="p-4 rounded-xl bg-trustguard-surface border border-trustguard-border flex items-center justify-between">
                      <div className="flex-1">
                        <p className="font-mono text-sm text-white truncate">{webhook.url}</p>
                        <p className="text-xs text-gray-400 mt-1">{webhook.events.join(', ')}</p>
                      </div>
                      <div className="flex items-center gap-3">
                        <Badge variant={webhook.status === 'active' ? 'success' : 'outline'} size="sm">{webhook.status}</Badge>
                        <Button variant="ghost" size="icon" className="p-2"><SettingsIcon className="h-4 w-4" /></Button>
                        <Button variant="ghost" size="icon" className="p-2 text-trustguard-red"><Trash2 className="h-4 w-4" /></Button>
                      </div>
                    </div>
                  ))}
                </div>
                <Button variant="outline" className="mt-4 gap-1">
                  <Plus className="h-4 w-4" />
                  Add Webhook
                </Button>
              </div>

              <div className="pt-4 border-t border-trustguard-border">
                <h4 className="font-medium text-white mb-4">Rate Limits</h4>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  {[
                    { label: 'API Requests/min', value: '600' },
                    { label: 'Investigation Creates/min', value: '30' },
                    { label: 'Job Submissions/min', value: '100' },
                  ].map((limit) => (
                    <div key={limit.label} className="p-4 rounded-xl bg-trustguard-surface border border-trustguard-border">
                      <p className="text-sm text-gray-400">{limit.label}</p>
                      <Input value={limit.value} className="mt-1 font-mono text-lg" />
                    </div>
                  ))}
                </div>
              </div>
            </CardContent>
          </Card>

          <Card variant="elevated" padding="lg" className="border-trustguard-red/30">
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-trustguard-red">
                <AlertTriangle className="h-5 w-5" />
                Danger Zone
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="p-4 rounded-xl bg-trustguard-red/10 border border-trustguard-red/20">
                <h4 className="font-medium text-trustguard-red mb-2">Delete All Data</h4>
                <p className="text-sm text-gray-400 mb-4">This will permanently delete all investigations, evidence, jobs, and team data. This action cannot be undone.</p>
                <Button variant="outline" className="border-trustguard-red text-trustguard-red hover:bg-trustguard-red hover:text-white gap-2">
                  <Trash2 className="h-4 w-4" />
                  Delete All Data
                </Button>
              </div>
              <div className="p-4 rounded-xl bg-trustguard-yellow/10 border border-trustguard-yellow/20">
                <h4 className="font-medium text-trustguard-yellow mb-2">Export All Data</h4>
                <p className="text-sm text-gray-400 mb-4">Download a complete archive of all your data including investigations, evidence, logs, and settings.</p>
                <Button variant="outline" className="border-trustguard-yellow text-trustguard-yellow hover:bg-trustguard-yellow hover:text-white gap-2">
                  <Download className="h-4 w-4" />
                  Export Data
                </Button>
              </div>
            </CardContent>
          </Card>
        </TabPanel>
      </Tabs>
    </div>
  )
}
