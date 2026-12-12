'use client'

import { useState, useEffect, useCallback } from 'react'
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { Tabs, TabsList, TabsTrigger, TabsContent } from '@/components/ui/Tabs'
import { Badge } from '@/components/ui/Badge'
import { cn, formatRelativeTime } from '@/lib/utils'
import {
  Users,
  MessageSquare,
  Gavel,
  TrendingUp,
  AlertTriangle,
  CheckCircle,
  XCircle,
  Clock,
  Plus,
  Send,
  Brain,
  Shield,
  FileText,
  Search,
  Filter,
  Download,
  Settings,
  Mic,
  MicOff,
} from 'lucide-react'
import { useBoardroom } from '@/hooks/useBoardroom'

export default function BoardroomPage() {
  const {
    sessions,
    activeSession,
    agents,
    loading,
    error,
    createSession,
    joinSession,
    leaveSession,
    sendMessage,
    startDeliberation,
    endDeliberation,
    vote,
    getSession,
  } = useBoardroom()

  const [activeTab, setActiveTab] = useState<string>('sessions')
  const [newSessionTopic, setNewSessionTopic] = useState('')
  const [newMessage, setNewMessage] = useState('')
  const [searchQuery, setSearchQuery] = useState('')
  const [isRecording, setIsRecording] = useState(false)

  const handleCreateSession = useCallback(async () => {
    if (!newSessionTopic.trim()) return
    await createSession(newSessionTopic)
    setNewSessionTopic('')
  }, [newSessionTopic, createSession])

  const handleSendMessage = useCallback(async () => {
    if (!newMessage.trim() || !activeSession) return
    await sendMessage(activeSession.id, newMessage)
    setNewMessage('')
  }, [newMessage, activeSession, sendMessage])

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSendMessage()
    }
  }

  return (
    <div className="p-4 md:p-6 space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-white">Boardroom</h1>
          <p className="text-trustguard-teal-light mt-1">Strategic advisory sessions and agent deliberations</p>
        </div>
        <Button onClick={handleCreateSession} disabled={!newSessionTopic.trim() || loading} className="gap-2">
          <Plus className="h-4 w-4" />
          New Session
        </Button>
      </div>

      {/* New Session Input */}
      <Card variant="outlined" padding="md">
        <div className="flex items-center gap-4">
          <Input
            placeholder="Enter session topic..."
            value={newSessionTopic}
            onChange={(e) => setNewSessionTopic(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && handleCreateSession()}
            className="flex-1 max-w-md"
          />
          <Button onClick={handleCreateSession} disabled={!newSessionTopic.trim() || loading} className="gap-2">
            <Plus className="h-4 w-4" />
            Create
          </Button>
        </div>
      </Card>

      {/* Tabs */}
      <Tabs value={activeTab} onValueChange={setActiveTab}>
        <TabsList className="grid grid-cols-3">
          <TabsTrigger value="sessions">
            <MessageSquare className="h-4 w-4 mr-1" /> Sessions
          </TabsTrigger>
          <TabsTrigger value="agents">
            <Brain className="h-4 w-4 mr-1" /> Agents
          </TabsTrigger>
          <TabsTrigger value="analytics">
            <TrendingUp className="h-4 w-4 mr-1" /> Analytics
          </TabsTrigger>
        </TabsList>

        {/* Sessions Tab */}
        <TabsContent value="sessions" className="space-y-4 mt-4">
          {loading ? (
            <div className="p-8 text-center text-gray-500">Loading sessions...</div>
          ) : sessions.length === 0 ? (
            <Card variant="elevated" padding="lg">
              <div className="text-center py-12">
                <MessageSquare className="h-12 w-12 text-gray-500 mx-auto mb-4" />
                <h3 className="text-lg font-medium text-white mb-2">No active sessions</h3>
                <p className="text-gray-400 mb-6">Create a new boardroom session to start strategic deliberations</p>
              </div>
            </Card>
          ) : (
            <div className="space-y-3">
              {sessions.map((session) => (
                <Card key={session.id} variant="elevated" padding="md">
                  <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
                    <div className="flex items-center gap-4">
                      <div className={cn('p-3 rounded-xl', session.status === 'active' ? 'bg-trustguard-green/10 border border-trustguard-green/20' : 'bg-trustguard-yellow/10 border border-trustguard-yellow/20')}>
                        <div className={cn('w-3 h-3 rounded-full', session.status === 'active' ? 'bg-trustguard-green animate-pulse' : 'bg-trustguard-yellow')} />
                      </div>
                      <div>
                        <h4 className="font-semibold text-white">{session.topic}</h4>
                        <p className="text-sm text-gray-400">
                          {session.participants?.length || 0} participants • {formatRelativeTime(session.created_at)}
                        </p>
                      </div>
                    </div>
                    <div className="flex items-center gap-2">
                      <Badge variant={session.status === 'active' ? 'success' : 'outline'} className="gap-1" dot>
                        {session.status === 'active' && <span className="w-2 h-2 rounded-full bg-trustguard-green animate-pulse" />}
                        {session.status}
                      </Badge>
                      {session.status === 'active' && activeSession?.id !== session.id ? (
                        <Button variant="outline" size="sm" onClick={() => joinSession(session.id)} className="gap-1">
                          <Users className="h-3 w-3" />
                          Join
                        </Button>
                      ) : activeSession?.id === session.id ? (
                        <Button variant="ghost" size="sm" onClick={() => leaveSession()} className="gap-1 text-trustguard-red">
                          <XCircle className="h-3 w-3" />
                          Leave
                        </Button>
                      ) : (
                        <Badge variant="outline" size="sm">Ended</Badge>
                      )}
                    </div>
                  </div>
                </Card>
              ))}
            </div>
          )}

          {/* Active Session Chat */}
          {activeSession && (
            <Card variant="elevated" padding="none">
              <CardHeader className="border-b border-trustguard-border px-4 py-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    <Gavel className="h-5 w-5 text-trustguard-teal" />
                    <div>
                      <CardTitle className="text-white">{activeSession.topic}</CardTitle>
                      <p className="text-sm text-gray-400">
                        {activeSession.participants?.length || 0} participants • Session ID: {activeSession.id.slice(0, 8)}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <Badge variant="success" className="gap-1" dot>
                      <span className="w-2 h-2 rounded-full bg-trustguard-green animate-pulse" />
                      Live
                    </Badge>
                    <Button variant="ghost" size="icon" onClick={() => leaveSession()}>
                      <XCircle className="h-4 w-4" />
                    </Button>
                  </div>
                </div>
              </CardHeader>
              <CardContent className="p-0">
                {/* Messages */}
                <div className="h-[400px] overflow-y-auto p-4 space-y-4" id="messages-container">
                  {activeSession.messages?.map((msg: any) => (
                    <div key={msg.id} className={cn('flex gap-3', msg.is_self && 'flex-row-reverse')}>
                      <div className={cn('w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0', msg.is_self ? 'bg-trustguard-teal' : 'bg-trustguard-purple')}>
                        {msg.agent_emoji || <Brain className="h-4 w-4 text-white" />}
                      </div>
                      <div className={cn('max-w-[70%]', msg.is_self ? 'text-right' : 'text-left')}>
                        <div className={cn('rounded-2xl px-4 py-2', msg.is_self ? 'bg-trustguard-teal text-trustguard-bg' : 'bg-trustguard-surface border border-trustguard-border text-white')}>
                          <p className="text-sm font-medium mb-1">{msg.agent_name || msg.user_name}</p>
                          <p className="text-sm">{msg.content}</p>
                        </div>
                        <p className="text-xs text-gray-500 mt-1">{formatRelativeTime(msg.timestamp)}</p>
                      </div>
                    </div>
                  ))}
                  <div id="messages-end" />
                </div>

                {/* Message Input */}
                <div className="border-t border-trustguard-border p-4">
                  <div className="flex items-center gap-3">
                    <Button variant="ghost" size="icon" className="text-gray-400 hover:text-trustguard-teal">
                      <Mic className="h-5 w-5" />
                    </Button>
                    <Input
                      placeholder="Type a message or ask the boardroom..."
                      value={newMessage}
                      onChange={(e) => setNewMessage(e.target.value)}
                      onKeyPress={handleKeyPress}
                      className="flex-1"
                    />
                    <Button onClick={handleSendMessage} disabled={!newMessage.trim() || loading} className="gap-2">
                      <Send className="h-4 w-4" />
                      Send
                    </Button>
                  </div>
                </div>
              </CardContent>
            </Card>
          )}
        </TabsContent>

        {/* Agents Tab */}
        <TabsContent value="agents" className="space-y-4 mt-4">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {agents.map((agent) => (
              <Card key={agent.id} variant="elevated" padding="md">
                <div className="flex items-start gap-4">
                  <div className={cn('w-12 h-12 rounded-xl flex items-center justify-center text-2xl', agent.color)}>
                    {agent.emoji}
                  </div>
                  <div className="flex-1 min-w-0">
                    <h4 className="font-semibold text-white truncate">{agent.name}</h4>
                    <p className="text-sm text-gray-400">{agent.role}</p>
                    <div className="flex items-center gap-2 mt-2">
                      <Badge variant="outline" size="sm">{agent.department}</Badge>
                      <Badge variant={agent.status === 'working' ? 'info' : 'outline'} size="sm" className="gap-1" dot>
                        {agent.status === 'working' && <span className="w-2 h-2 rounded-full bg-trustguard-yellow animate-pulse" />}
                        {agent.status}
                      </Badge>
                    </div>
                    <div className="flex flex-wrap gap-1 mt-2">
                      {agent.capabilities?.slice(0, 3).map((cap: string) => (
                        <Badge key={cap} variant="outline" size="sm" className="text-xs">{cap}</Badge>
                      ))}
                    </div>
                  </div>
                </div>
              </Card>
            ))}
          </div>
        </TabsContent>

        {/* Analytics Tab */}
        <TabsContent value="analytics" className="space-y-4 mt-4">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            <Card variant="elevated" padding="md">
              <CardContent className="flex items-center gap-3">
                <div className="p-3 rounded-xl bg-trustguard-teal/10 border border-trustguard-teal/20">
                  <MessageSquare className="h-5 w-5 text-trustguard-teal" />
                </div>
                <div>
                  <p className="text-xs text-gray-400">Total Sessions</p>
                  <p className="font-mono text-2xl font-bold text-white">{sessions.length}</p>
                </div>
              </CardContent>
            </Card>
            <Card variant="elevated" padding="md">
              <CardContent className="flex items-center gap-3">
                <div className="p-3 rounded-xl bg-trustguard-green/10 border border-trustguard-green/20">
                  <CheckCircle className="h-5 w-5 text-trustguard-green" />
                </div>
                <div>
                  <p className="text-xs text-gray-400">Active Sessions</p>
                  <p className="font-mono text-2xl font-bold text-white">
                    {sessions.filter(s => s.status === 'active').length}
                  </p>
                </div>
              </CardContent>
            </Card>
            <Card variant="elevated" padding="md">
              <CardContent className="flex items-center gap-3">
                <div className="p-3 rounded-xl bg-trustguard-purple/10 border border-trustguard-purple/20">
                  <Brain className="h-5 w-5 text-trustguard-purple" />
                </div>
                <div>
                  <p className="text-xs text-gray-400">Registered Agents</p>
                  <p className="font-mono text-2xl font-bold text-white">{agents.length}</p>
                </div>
              </CardContent>
            </Card>
            <Card variant="elevated" padding="md">
              <CardContent className="flex items-center gap-3">
                <div className="p-3 rounded-xl bg-trustguard-yellow/10 border border-trustguard-yellow/20">
                  <TrendingUp className="h-5 w-5 text-trustguard-yellow" />
                </div>
                <div>
                  <p className="text-xs text-gray-400">Avg. Session Duration</p>
                  <p className="font-mono text-2xl font-bold text-white">12m 34s</p>
                </div>
              </CardContent>
            </Card>
          </div>

          <Card variant="elevated" padding="md">
            <CardHeader>
              <CardTitle className="text-white">Recent Activity</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {sessions.slice(0, 5).map((session) => (
                  <div key={session.id} className="flex items-center justify-between p-3 rounded-lg bg-trustguard-surface/50">
                    <div className="flex items-center gap-3">
                      <div className={cn('p-2 rounded-lg', session.status === 'active' ? 'bg-trustguard-green/10' : 'bg-trustguard-gray/10')}>
                        <MessageSquare className={cn('h-4 w-4', session.status === 'active' ? 'text-trustguard-green' : 'text-gray-400')} />
                      </div>
                      <div>
                        <p className="font-medium text-white">{session.topic}</p>
                        <p className="text-sm text-gray-400">{session.participants?.length || 0} participants • {formatRelativeTime(session.created_at)}</p>
                      </div>
                    </div>
                    <Badge variant={session.status === 'active' ? 'success' : 'outline'} size="sm">
                      {session.status}
                    </Badge>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  )
}