"""
WebSocket handlers with authentication and subscriptions for TrustGuard AI.
Supports real-time agent communication, dashboard updates, and event streaming.
"""
import json
import logging
from typing import Optional, Set
from datetime import datetime

from fastapi import WebSocket, WebSocketDisconnect, Query, Depends, HTTPException, status
from fastapi.security import APIKeyQuery

from app.core.config import settings
from app.core.message_bus import MessageBus, Message, MessageType, get_message_bus
from app.core.security import decode_token
from app.core.security import TokenData

logger = logging.getLogger(__name__)

# API key query parameter for WebSocket auth
api_key_query = APIKeyQuery(name="token", auto_error=False)


class ConnectionManager:
    """
    Manages WebSocket connections with authentication and subscriptions.

    Features:
    - JWT-based authentication
    - Per-connection subscription management
    - Agent-specific and global message routing
    - Connection lifecycle management
    - Heartbeat/ping-pong for connection health
    """

    def __init__(self, message_bus: MessageBus):
        self.message_bus = message_bus
        self.active_connections: dict[str, WebSocket] = {}  # connection_id -> WebSocket
        self.connection_metadata: dict[str, dict] = {}  # connection_id -> metadata
        self.user_connections: dict[str, Set[str]] = {}  # user_id -> set of connection_ids
        self.organization_connections: dict[str, Set[str]] = {}  # org_id -> set of connection_ids
        self._heartbeat_task: Optional[asyncio.Task] = None

    async def connect(
        self,
        websocket: WebSocket,
        token: Optional[str] = None,
    ) -> tuple[str, dict]:
        """
        Accept WebSocket connection and authenticate.
        Returns connection_id and user metadata.
        """
        await websocket.accept()

        connection_id = f"ws_{datetime.utcnow().timestamp()}_{id(websocket)}"

        # Authenticate if token provided
        user_data = {}
        if token:
            try:
                token_data: TokenData = decode_token(token)
                user_data = {
                    "user_id": token_data.sub,
                    "organization_id": token_data.org_id,
                    "roles": token_data.roles,
                    "permissions": token_data.permissions,
                }
            except Exception as e:
                logger.warning(f"WebSocket auth failed: {e}")
                # Continue as anonymous
                user_data = {"user_id": "anonymous", "roles": []}
        else:
            user_data = {"user_id": "anonymous", "roles": []}

        # Store connection
        self.active_connections[connection_id] = websocket
        self.connection_metadata[connection_id] = {
            **user_data,
            "connected_at": datetime.utcnow().isoformat(),
            "subscriptions": set(),
            "agent_subscriptions": set(),
        }

        # Track by user and organization
        user_id = user_data.get("user_id")
        if user_id and user_id != "anonymous":
            if user_id not in self.user_connections:
                self.user_connections[user_id] = set()
            self.user_connections[user_id].add(connection_id)

        org_id = user_data.get("organization_id")
        if org_id:
            if org_id not in self.organization_connections:
                self.organization_connections[org_id] = set()
            self.organization_connections[org_id].add(connection_id)

        # Register with message bus
        self.message_bus.add_ws(websocket)

        logger.info(f"WebSocket connected: {connection_id} (user: {user_id})")
        return connection_id, user_data

    async def disconnect(self, connection_id: str):
        """Disconnect and cleanup WebSocket connection."""
        websocket = self.active_connections.pop(connection_id, None)
        metadata = self.connection_metadata.pop(connection_id, None)

        if websocket:
            self.message_bus.remove_ws(websocket)
            try:
                await websocket.close()
            except Exception:
                pass

        if metadata:
            user_id = metadata.get("user_id")
            org_id = metadata.get("organization_id")

            if user_id and user_id != "anonymous":
                self.user_connections.get(user_id, set()).discard(connection_id)
                if not self.user_connections.get(user_id):
                    self.user_connections.pop(user_id, None)

            if org_id:
                self.organization_connections.get(org_id, set()).discard(connection_id)
                if not self.organization_connections.get(org_id):
                    self.organization_connections.pop(org_id, None)

        logger.info(f"WebSocket disconnected: {connection_id}")

    async def send_personal_message(self, connection_id: str, message: dict):
        """Send message to a specific connection."""
        websocket = self.active_connections.get(connection_id)
        if websocket:
            try:
                await websocket.send_json(message)
            except Exception as e:
                logger.error(f"Failed to send to {connection_id}: {e}")
                await self.disconnect(connection_id)

    async def broadcast_to_user(self, user_id: str, message: dict):
        """Broadcast message to all connections of a user."""
        connection_ids = self.user_connections.get(user_id, set())
        for conn_id in connection_ids.copy():
            await self.send_personal_message(conn_id, message)

    async def broadcast_to_organization(self, organization_id: str, message: dict):
        """Broadcast message to all connections in an organization."""
        connection_ids = self.organization_connections.get(organization_id, set())
        for conn_id in connection_ids.copy():
            await self.send_personal_message(conn_id, message)

    async def broadcast_to_all(self, message: dict):
        """Broadcast message to all connected clients."""
        for conn_id in list(self.active_connections.keys()):
            await self.send_personal_message(conn_id, message)

    async def subscribe(self, connection_id: str, topic: str):
        """Subscribe a connection to a topic."""
        metadata = self.connection_metadata.get(connection_id)
        if metadata:
            metadata["subscriptions"].add(topic)

    async def unsubscribe(self, connection_id: str, topic: str):
        """Unsubscribe a connection from a topic."""
        metadata = self.connection_metadata.get(connection_id)
        if metadata:
            metadata["subscriptions"].discard(topic)

    async def subscribe_agent(self, connection_id: str, agent_id: str):
        """Subscribe a connection to agent-specific messages."""
        metadata = self.connection_metadata.get(connection_id)
        if metadata:
            metadata["agent_subscriptions"].add(agent_id)
            # Also register with message bus for agent-specific routing
            websocket = self.active_connections.get(connection_id)
            if websocket:
                self.message_bus.add_ws(websocket, agent_id)

    async def unsubscribe_agent(self, connection_id: str, agent_id: str):
        """Unsubscribe a connection from agent-specific messages."""
        metadata = self.connection_metadata.get(connection_id)
        if metadata:
            metadata["agent_subscriptions"].discard(agent_id)
            websocket = self.active_connections.get(connection_id)
            if websocket:
                self.message_bus.remove_ws(websocket, agent_id)

    def get_connection_info(self, connection_id: str) -> Optional[dict]:
        """Get connection metadata."""
        return self.connection_metadata.get(connection_id)

    def get_active_count(self) -> int:
        """Get total active connection count."""
        return len(self.active_connections)

    async def start_heartbeat(self):
        """Start heartbeat task to keep connections alive."""
        if self._heartbeat_task is None or self._heartbeat_task.done():
            self._heartbeat_task = asyncio.create_task(self._heartbeat_loop())

    async def stop_heartbeat(self):
        """Stop heartbeat task."""
        if self._heartbeat_task and not self._heartbeat_task.done():
            self._heartbeat_task.cancel()
            try:
                await self._heartbeat_task
            except asyncio.CancelledError:
                pass

    async def _heartbeat_loop(self):
        """Send periodic ping to all connections."""
        while True:
            try:
                await asyncio.sleep(settings.WS_HEARTBEAT_INTERVAL)
                ping_message = {
                    "type": "ping",
                    "timestamp": datetime.utcnow().isoformat(),
                }
                await self.broadcast_to_all(ping_message)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Heartbeat error: {e}")


import asyncio

# Global connection manager instance
connection_manager: Optional[ConnectionManager] = None


async def get_connection_manager() -> ConnectionManager:
    """Get the global connection manager instance."""
    global connection_manager
    if connection_manager is None:
        message_bus = await get_message_bus()
        connection_manager = ConnectionManager(message_bus)
        await connection_manager.start_heartbeat()
    return connection_manager


async def authenticate_websocket(
    websocket: WebSocket,
    token: Optional[str] = Depends(api_key_query),
) -> dict:
    """
    Authenticate WebSocket connection.
    Returns user data or raises WebSocketDisconnect.
    """
    if token:
        try:
            token_data: TokenData = decode_token(token)
            return {
                "user_id": token_data.sub,
                "organization_id": token_data.org_id,
                "roles": token_data.roles,
                "permissions": token_data.permissions,
            }
        except Exception:
            # Invalid token - continue as anonymous for public channels
            pass
    return {"user_id": "anonymous", "roles": [], "permissions": []}


async def websocket_endpoint(
    websocket: WebSocket,
    token: Optional[str] = Query(None),
):
    """
    Main WebSocket endpoint with authentication and message handling.

    Supported message types from client:
    - subscribe: Subscribe to topic/agent
    - unsubscribe: Unsubscribe from topic/agent
    - ping: Heartbeat response
    - get_history: Request message history
    - agent_command: Send command to agent
    """
    # Extract token from query params (FastAPI WebSocket doesn't auto-parse Query)
    if token is None or hasattr(token, '__class__') and token.__class__.__name__ == 'Query':
        token = websocket.query_params.get('token')
    
    manager = await get_connection_manager()

    # Connect and authenticate
    connection_id, user_data = await manager.connect(websocket, token)

    try:
        # Send welcome message with connection info
        await websocket.send_json({
            "type": "connected",
            "connection_id": connection_id,
            "user": user_data,
            "server_time": datetime.utcnow().isoformat(),
            "supported_topics": [
                "agents",
                "investigations",
                "marketing",
                "boardroom",
                "tasks",
                "skills",
                "system",
            ],
        })

        # Send initial agent states if subscribed to agents
        # (In practice, agents would register themselves)

        while True:
            # Receive message from client
            data = await websocket.receive_json()

            # Handle different message types
            msg_type = data.get("type")

            if msg_type == "subscribe":
                topic = data.get("topic")
                agent_id = data.get("agent_id")
                if topic:
                    await manager.subscribe(connection_id, topic)
                    await websocket.send_json({
                        "type": "subscribed",
                        "topic": topic,
                    })
                if agent_id:
                    await manager.subscribe_agent(connection_id, agent_id)
                    await websocket.send_json({
                        "type": "agent_subscribed",
                        "agent_id": agent_id,
                    })

            elif msg_type == "unsubscribe":
                topic = data.get("topic")
                agent_id = data.get("agent_id")
                if topic:
                    await manager.unsubscribe(connection_id, topic)
                    await websocket.send_json({
                        "type": "unsubscribed",
                        "topic": topic,
                    })
                if agent_id:
                    await manager.unsubscribe_agent(connection_id, agent_id)
                    await websocket.send_json({
                        "type": "agent_unsubscribed",
                        "agent_id": agent_id,
                    })

            elif msg_type == "ping":
                # Respond with pong
                await websocket.send_json({
                    "type": "pong",
                    "timestamp": datetime.utcnow().isoformat(),
                })

            elif msg_type == "get_history":
                # Get message history from message bus
                limit = min(data.get("limit", 100), 500)
                topic = data.get("topic")
                agent_id = data.get("agent_id")

                if agent_id:
                    history = await manager.message_bus.get_agent_messages(agent_id, limit)
                else:
                    history = manager.message_bus.get_history(limit)

                await websocket.send_json({
                    "type": "history",
                    "messages": history,
                })

            elif msg_type == "agent_command":
                # Send command to specific agent via message bus
                # This would be used by dashboard to control agents
                target_agent = data.get("agent_id")
                command = data.get("command")
                payload = data.get("payload", {})

                if target_agent and command:
                    message = Message(
                        type=MessageType.TASK_START,
                        from_agent=f"dashboard_{user_data.get('user_id', 'unknown')}",
                        to_agent=target_agent,
                        payload={"command": command, **payload},
                    )
                    await manager.message_bus.publish(message)
                    await websocket.send_json({
                        "type": "command_sent",
                        "agent_id": target_agent,
                        "command": command,
                    })
                else:
                    await websocket.send_json({
                        "type": "error",
                        "message": "agent_id and command required",
                    })

            elif msg_type == "get_agents":
                # Get list of active agents (would come from agent registry)
                # For now return empty - agents register themselves
                await websocket.send_json({
                    "type": "agents_list",
                    "agents": [],
                })

            # Boardroom message handlers
            elif msg_type in ("create_session", "join_session", "leave_session", "send_message", "start_deliberation", "end_deliberation", "vote", "get_session", "list_sessions"):
                # Forward boardroom messages to message bus for processing by boardroom agents
                message = Message(
                    type=MessageType.BOARDROOM_EVENT,
                    from_agent=f"dashboard_{user_data.get('user_id', 'unknown')}",
                    to_agent="boardroom",
                    payload={"action": msg_type, **data.get("payload", {})},
                )
                await manager.message_bus.publish(message)
                # Acknowledge receipt
                await websocket.send_json({
                    "type": "boardroom_ack",
                    "action": msg_type,
                    "status": "queued",
                })

            else:
                await websocket.send_json({
                    "type": "error",
                    "message": f"Unknown message type: {msg_type}",
                })

    except WebSocketDisconnect:
        pass
    except Exception as e:
        logger.error(f"WebSocket error for {connection_id}: {e}")
        try:
            await websocket.send_json({
                "type": "error",
                "message": str(e),
            })
        except Exception:
            pass
    finally:
        await manager.disconnect(connection_id)


# Additional endpoints for specific use cases

async def investigation_websocket(
    websocket: WebSocket,
    investigation_id: str,
    token: Optional[str] = Query(None),
):
    """
    WebSocket endpoint for real-time investigation updates.
    Subscribes to investigation-specific events.
    """
    manager = await get_connection_manager()
    connection_id, user_data = await manager.connect(websocket, token)

    # Subscribe to investigation topic
    await manager.subscribe(connection_id, f"investigation:{investigation_id}")

    try:
        await websocket.send_json({
            "type": "connected",
            "investigation_id": investigation_id,
            "connection_id": connection_id,
        })

        while True:
            data = await websocket.receive_json()
            # Handle investigation-specific messages
            if data.get("type") == "ping":
                await websocket.send_json({"type": "pong"})
            # Could add more investigation-specific commands here

    except WebSocketDisconnect:
        pass
    except Exception as e:
        logger.error(f"Investigation WS error: {e}")
    finally:
        await manager.disconnect(connection_id)


async def agent_websocket(
    websocket: WebSocket,
    agent_id: str,
    token: Optional[str] = Query(None),
):
    """
    WebSocket endpoint for agent-specific communication.
    Allows dashboard to communicate with a specific agent.
    """
    manager = await get_connection_manager()
    connection_id, user_data = await manager.connect(websocket, token)

    # Subscribe to agent
    await manager.subscribe_agent(connection_id, agent_id)

    try:
        await websocket.send_json({
            "type": "connected",
            "agent_id": agent_id,
            "connection_id": connection_id,
        })

        while True:
            data = await websocket.receive_json()

            if data.get("type") == "ping":
                await websocket.send_json({"type": "pong"})
            elif data.get("type") == "command":
                # Forward command to agent via message bus
                command = data.get("command")
                payload = data.get("payload", {})

                message = Message(
                    type=MessageType.TASK_START,
                    from_agent=f"dashboard_{user_data.get('user_id', 'unknown')}",
                    to_agent=agent_id,
                    payload={"command": command, **payload},
                )
                await manager.message_bus.publish(message)

    except WebSocketDisconnect:
        pass
    except Exception as e:
        logger.error(f"Agent WS error: {e}")
    finally:
        await manager.disconnect(connection_id)