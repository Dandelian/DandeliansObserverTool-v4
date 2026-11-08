import requests
import os
import configreader_new as configreader
import json
import logging
logger = logging.getLogger(__name__)

configName="ReplayApi"
config = {
    'webtrace':False
}

config = configreader.initializeConfig(configName, config)

def send(ip, path, data):
    try:
        response = requests.post('https://' + ip + ':2999/replay/' + path, json=data, verify=os.path.join(configreader.configPath.strip("config.json"), 'riotgames.pem'))
        if config['webtrace']: logger.info("Sent:" + json.dumps(data))
    except requests.exceptions.RequestException as e:  # This is the correct syntax
        logger.info("API Access Failed")

def get(ip, path, data=None, differentSectionShit=None): # different section is only used if it is not about replay, bsp champ select oder so
    try:
        section = 'replay'
        if differentSectionShit: 
            section=differentSectionShit
        print('https://' + ip + ':2999/' + section + '/' + path)
        response = requests.get('https://' + ip + ':2999/' + section + '/' + path, verify=os.path.join(configreader.configPath.strip("config.json"), 'riotgames.pem'))
        responseJson = response.json()
        if config['webtrace']: logger.info("Recv:" + response.__str__())
        if data == None:
            return responseJson
        elif data in responseJson:
            return responseJson[data]
    except requests.exceptions.RequestException as e:  # This is the correct syntax
        logger.info("Replay API Request Failed")

def createSSLverification():
    if not os.path.exists(configreader.configPath): # if the folder dosnt't exist it will be created
        os.mkdir(configreader.configPath)

    pemPath = os.path.join(configreader.configPath.strip("config.json"), "riotgames.pem")
    if not os.path.isfile(pemPath):
        url = "https://static.developer.riotgames.com/docs/lol/riotgames.pem"
        r = requests.get(url)
        if r.status_code == 200:
            with open(pemPath, 'wb') as f:
                f.write(r.content)
                f.close()
                logger.info("Created SSL Certificate")
        else: logger.info("SSL Verification File Download failed.")