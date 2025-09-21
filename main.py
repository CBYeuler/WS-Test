from fastapi import FastAPI , WebSocket, WebSocketDisconnect
from typing import List
app = FastAPI()

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self,websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    
    def disconnect(self,websocket: WebSocket):
        self.active_connections.remove(websocket)
    
    async def send_personal_message(self,message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self,message: str):
        for connection in list(self.activae_connections):
            try:
                await connection.send_text(message)
            except WebSocketDisconnect:
                self.disconnect(connection
                            )
                
manager = ConnectionManager()

@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: int):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            await manager.send_personal_message(f"You wrote: {data}", websocket)
            await manager.broadcast(f"Client #{client_id} says: {data}")
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        await manager.broadcast(f"Client #{client_id} left the chat")

# Run the app with: uvicorn main:app --reload