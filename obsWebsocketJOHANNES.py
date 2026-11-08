import websocket
import base64
import hashlib
import json
import os
import configreader_new as configreader
import time
import threading
import replayApi
import logging
logger = logging.getLogger(__name__)

configPath = os.path.expanduser("~\\Documents\\DandeliansController\\") 
configName = "OBSWebsocketJOHANNES"
config = {
    'websocketHost':'', # is enabled if a host address is set
    'websocketPort':'',
    'websocketPassword':'',
    'txtsource': '',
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
    #changes text in given source in OBS
    def changeText(self, inputName, text):
        return self.request(id="changeText", type="SetInputSettings", data={"inputName": inputName, "inputSettings": {"text":text}})

    #this should replace the other send func
    def request(self, id, type, data):
        payload = {"op": 6, "d": {"requestId": id, "requestType": type, "requestData": data}}
        try:
            self.ws.send(json.dumps(payload))
            message=json.loads(self.ws.recv())
            while(message['op'] != 7):
                #logger.info("Message skip",message)
                message=json.loads(self.ws.recv())
            while(message['d']['requestId'] != id):
                #logger.info("Message skip",message)
                message=json.loads(self.ws.recv())
            #logger.info("Message correct",message)
            return message
        except: 
            logger.info("bruh no websocket oder so")
            self.authenticated = False

    #
    # aaaaaalsoooo...
    # diese funktionen hier lesen die ingame zeit aus und schreiben die in ein OBS Textfeld (welches über OBSwebsocketJOHANNES connected wird)
    # kann in config mit param johannes deaktiviert/aktiviert werden
    #
    def johannes(self):
        igtime = replayApi.get('127.0.0.1', 'playback', 'time')
        if igtime != None:
            igtime = (int)(igtime)
            m = 0
            while igtime > 60:
                igtime = igtime - 60
                m = m + 1
            if igtime < 10:
                res = (str)(m) + ":0" + (str)(igtime)
            else:
                res = (str)(m) + ":" + (str)(igtime)
            self.changeText(config['txtsource'], res)

    def johannesseinthread(self):
        while True:
            if self.authenticated:
                self.johannes()
            else:
                self.establishConnection()
            
            time.sleep(0.5)

    #this should be deleted
    def send(self, args):
        self.ws.send(args)

    def recv(self):
        return self.ws.recv()

    def establishConnection(self):
        path = "ws://" + config['websocketHost'] + ":" + config['websocketPort']

        if config['websocketHost'] != "":
            while not self.authenticated:
                try:
                    self.ws.connect(path)
                    self._auth()
                except:
                    time.sleep(5)
        else:
            logger.info(">>>No Websocket configured")
        
    def __init__(self):
        global config
        config = configreader.initializeConfig(configName, config)
        self.establishConnection()

        if self.authenticated:
            self.thread = threading.Thread(target=self.johannesseinthread)
            self.thread.start()