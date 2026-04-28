import json
from channels.generic.websocket import AsyncWebsocketConsumer


class AlertConsumer(AsyncWebsocketConsumer):
    """
    Handles a single WebSocket connection from a dashboard browser.
    
    The flow:
    1. Browser opens ws://localhost:8000/ws/alerts/
    2. connect() fires -- we add this connection to the 'alerts' group
    3. When a new threat is saved, Django sends a message to the 'alerts' group
    4. Redis delivers it to ALL consumers in that group (all open dashboards)
    5. Each consumer calls send() to push the alert to its browser
    6. Browser disconnects -> disconnects() fires -> we leave the group
    """
    
    # Every connected browser joins this group name.
    # Sending to this group = seding to ALL connected dashboards.
    GROUP_NAME = 'alerts'
    
    async def connect(self):
        # Join the alerts group
        await self.channel_layer.group_add(
            self.GROUP_NAME,
            self.channel_name   # this specific connection's unique ID
        )
        # Accept the WebSocket connection
        # Without this line connection is rejected
        await self.accept()
        # Send a welcom message so the browser knows it's connected
        await self.send(text_data=json.dumps({
            'type': 'connection_established',
            'message': 'Netwatch live feed connected.'
        }))
    
    async def disconnect(self, close_code):
        # Leave the group when the broswer disconnects or closes the tab
        await self.channel_layer.group_discard(
            self.GROUP_NAME,
            self.channel_name
        )
        
    async def receive(self, text_data):
        # This fires when the BROWSER sends a message to the SERVER.
        # For NetWatch's dashboard, browsers only listen -- they don't send.
        # We handle it anyway for completeness.
        pass
    
    # -- THIS IS THE IMPORTANT ONE ---------------
    # This method is called by the channel layer when someone does:
    #   channel_layer.group_send(GROUP_NAME, {"type": "new_alert", ...})
    # The method name MUST match the "type" field with dots replaced by underscores.
    async def new_alert(self, event):
        """
        Receives a new alert from the channel layer and pushes it
        to the connected browser as JSON.
        """
        await self.send(text_data=json.dumps({
            'type': 'new_alert',
            'alert': event['alert']    # the alert data dict
        }))
        