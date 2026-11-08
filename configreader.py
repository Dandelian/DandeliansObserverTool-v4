import os
import json
import time
from colorama import Fore

configPath = os.path.expanduser("~\\Documents\\DandeliansController\\") 


def writeConfig(configName, config):
    if not os.path.exists(configPath):
        os.mkdir(configPath)
    with open(configPath + configName, "w") as outfile:
        json.dump(config, outfile)
        print(Fore.YELLOW + "Created new Config file at " + configPath + Fore.RESET)

def readConfig(configName):
    if os.path.exists(configPath + configName):
        with open(configPath + configName, 'r') as openfile:
            config = json.load(openfile)
        return config

def checkConfig(c1, c2):
    if len(c1) == len(c2): return True
    print(Fore.RED + "Config has changed" + Fore.RESET)
    return False

def initializeConfig(configName, pConfig):
    config = readConfig(configName)
    if config:
        if not checkConfig(config, pConfig): 
            config = pConfig
            writeConfig(configName, config) 
        for c in config:
            if config[c] == "": print("No", c, "set. Please set in Config file. Config Path:", configPath)
            elif "Key" in c: print("Listening to", c, ":", config[c])
            else: print(c, ": ", config[c])
        return config
    else:
        print("No Config found!")
        time.sleep(5)
        writeConfig(configName, pConfig) 
        return initializeConfig(configName, pConfig)