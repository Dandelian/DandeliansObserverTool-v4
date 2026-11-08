import websocket
import base64
import hashlib
import json
import os
import configreader_new as configreader
import time
import threading
import logging
logger = logging.getLogger(__name__)

configPath = os.path.expanduser("~\\Documents\\DandeliansController\\") 
configName = "OBSWebsocket"
config = {
    'websocketHost':'localhost',
    'websocketPort':'4455',
    'websocketPassword':'123456',
    'scene': 'Ingame',
    'ingameCaptureSource': 'Monitoraufnahme',
    'filterName': 'PausescreenFake',
    'fakePauseImageSource':'pausescreen'
}

class OBSWebsocket():
    # connect Websocket            
    ws = websocket.WebSocket()
    authenticated = False

    # WEbsocket authentification
    def _build_auth_string(self, salt, challenge):
        secret = base64.b64encode(
            hashlib.sha256( 
                (config['websocketPassword'] + salt).encode('utf-8')
            ).digest()
        )
        auth = base64.b64encode(
            hashlib.sha256(
                secret + challenge.encode('utf-8')
            ).digest()
        ).decode('utf-8')
        return auth

    def _auth(self):
        message = self.ws.recv()
        result = json.loads(message) 
        server_version = result['d'].get('obsWebSocketVersion')
        auth = self._build_auth_string(result['d']['authentication']['salt'], result['d']['authentication']['challenge'])

        payload = {
            "op": 1,       
            "d": {
                "rpcVersion": 1,
                "authentication": auth, 
                "eventSubscriptions": 1000 
            }
        }
        self.ws.send(json.dumps(payload))
        message = self.ws.recv()
        # Message Identified...or so we assume...probably good to check if this is empty or not.
        result = json.loads(message)
        self.authenticated = True
        logger.info("Websocket connected!")
    

    #
    # websocket actions
    #
    #gets the soruce ID of a given source in a scene
    def getSourceID(self, scene, source):
        #Get ID of  source
        payload =  {"op": 6, "d": {"requestId": "getSourceID", "requestType": "GetSceneItemId", "requestData": {"sceneName": scene, "sourceName": source}}}
        #self.ws.send(json.dumps(payload))
        message = self.request(id="getSourceID", type="GetSceneItemId", data={"sceneName": scene, "sourceName": source})
        #message=json.loads(self.ws.recv())
        #logger.info(message)
        if not message['d']['requestStatus']['result']: logger.info(message['d']['requestStatus']['comment'])
        else:
            id = message['d']['responseData']['sceneItemId']
            return id

    #for artificial pauses when using a spectator delay
    # activates an image in OBS and activates a filter on the ingame scene
    def fakePauseScreen(self, paused):
        payload =  {"op": 6, "d": {"requestId": "fakePauseScreen", "requestType": "SetSourceFilterEnabled", "requestData": {"sceneName": config['scene'], "sourceName": config['ingameCaptureSource'], 'filterName': config['filterName'], 'filterEnabled': paused}}}
        self.send(json.dumps(payload))

        if config['fakePauseImageSource'] != '':
            payload =  {"op": 6, "d": {"requestId": "fakePauseScreenImage", "requestType": "SetSceneItemEnabled", "requestData": {"sceneName": config['scene'], "sceneItemId": self.fakePauseScreenImageID, 'sceneItemEnabled': paused}}}
            self.send(json.dumps(payload))

    #toggles visibility (true or false) of a given source in a scene
    def visibility(self, scene, sourceID, visibility):
        #Enable or disable HideTF Source
        payload =  {"op": 6, "d": {"requestId": "setVisibility", "requestType": "SetSceneItemEnabled", "requestData": {"sceneName": scene, "sceneItemId": sourceID, "sceneItemEnabled": visibility}}}
        self.ws.send(json.dumps(payload))
        message = self.ws.recv()
        #logger.info(message)

    #returns the transformation data of a given source in a scene
    def getTransform(self, scene, sourceID):
        payload =  {"op": 6, "d": {"requestId": "getTransformofbla", "requestType": "GetSceneItemTransform", "requestData": {"sceneName": scene, "sceneItemId": sourceID}}}
        self.ws.send(json.dumps(payload))
        message = json.loads(self.ws.recv())
        if message['d']['requestStatus']['result']:
            #logger.info(message['d']['responseData']['sceneItemTransform']['positionY'])
            return message['d']['responseData']['sceneItemTransform']
        else: 
            logger.info(message['d']['requestStatus']['comment'])

    #changes the y positioon of a given source in a given scene
    def changeTransform(self, scene, sourceID, pos_y):
        payload =  {"op": 6, "d": {"requestId": "changeTransform", "requestType": "SetSceneItemTransform", "requestData": {"sceneName": scene, "sceneItemId": sourceID, "sceneItemTransform":{"positionY": pos_y}}}}
        self.ws.send(json.dumps(payload))
        message = self.ws.recv()
        #logger.info("Changed Y of Scoreboard: " + pos_y)

    #changes text in given source in OBS
    def changeText(self, source, text):
        return self.request(id="changeText", type="SetInputSettings", data={"inputName": source, "inputSettings": {"text":text}})

    # changes an icon in OBS
    def changeIcon(self, inputName, iconPath):
        return self.request(id="changeIcon", type="SetInputSettings", data={'inputName': inputName, 'inputSettings': {'file': iconPath}})

    #this should replace the other send func
    def request(self, id, type, data):
        payload = {"op": 6, "d": {"requestId": id, "requestType": type, "requestData": data}}
        try:
            self.ws.send(json.dumps(payload))
            message=json.loads(self.ws.recv())
            while(message['op'] != 7):
                #logger.info("Message skip " +message)
                message=json.loads(self.ws.recv())
            while(message['d']['requestId'] != id):
                #logger.info("Message skip " +message)
                message=json.loads(self.ws.recv())
            #logger.info("Message correct " + message)
            return message
        except: 
            logger.info("bruh no websocket oder so")
            self.authenticated = False
    
    #this should be deleted
    def send(self, args):
        try:
            self.ws.send(args)
        except:
            logger.info("Websocket went wrong tot")
            self.authenticated = False

    def recv(self):
        return self.ws.recv()

    def establishConnection(self):
        path = "ws://" + config['websocketHost'] + ":" + config['websocketPort']
        try:
            self.ws.connect(path)
            self._auth()
            if config['fakePauseImageSource'] != '': self.fakePauseScreenImageID = self.getSourceID(config['scene'], config['fakePauseImageSource'])
        except:
            None
            #logger.info(">>>Websocket connection failed. Will try again soon...")
        
    def connectionThread(self):
        while True:
            if self.authenticated:
                time.sleep(5)
            else:
                self.establishConnection()

    def __init__(self):
        global config
        config = configreader.initializeConfig(configName, config)
        if config['websocketHost'] != "":
            self.conthread = threading.Thread(target=self.connectionThread, daemon=True)
            self.conthread.start()
        else:
            logger.info(">>No Websocket configured")