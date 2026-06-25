import os
import copy
import json
import argparse
import datetime

from dotenv import load_dotenv, find_dotenv

from modules.game import create_game, get_game
from modules import utils
from start import SimulateServer

from data.school_config import SCHOOL_PERSONAS, MAZE_PATH, ASSETS_ROOT, get_agent_config_path

# Use our school personas
personas = SCHOOL_PERSONAS

# Override get_config to use school paths
def get_config(start_time="20240901-07:00", stride=30, agents=None):
    if agents is None:
        agents = personas
    with open("data/config.json", "r", encoding="utf-8") as f:
        json_data = json.load(f)
        agent_config = json_data["agent"]
    
    config = {
        "stride": stride,
        "time": {"start": start_time},
        "maze": {"path": MAZE_PATH},
        "agent_base": agent_config,
        "agents": {},
    }
    for a in agents:
        config["agents"][a] = {
            "config_path": get_agent_config_path(a),
        }
    return config

# get_config_from_log needs adjustment for school assets
def get_config_from_log(checkpoints_folder):
    files = sorted(os.listdir(checkpoints_folder))
    
    json_files = list()
    for file_name in files:
        if file_name.endswith(".json") and file_name != "conversation.json":
            json_files.append(os.path.join(checkpoints_folder, file_name))
    
    if len(json_files) < 1:
        return None
    
    with open(json_files[-1], "r", encoding="utf-8") as f:
        config = json.load(f)
    
    start_time = datetime.datetime.strptime(config["time"], "%Y%m%d-%H:%M")
    start_time += datetime.timedelta(minutes=config["stride"])
    config["time"] = {"start": start_time.strftime("%Y%m%d-%H:%M")}
    agents = config["agents"]
    for a in agents:
        config["agents"][a]["config_path"] = get_agent_config_path(a)
    
    return config

load_dotenv(find_dotenv())

parser = argparse.ArgumentParser(description="console for school simulation")
parser.add_argument("--name", type=str, default="", help="The simulation name")
parser.add_argument("--start", type=str, default="20240901-07:00", help="The starting time of the simulated school")
parser.add_argument("--resume", action="store_true", help="Resume running the simulation")
parser.add_argument("--step", type=int, default=10, help="The simulate step")
parser.add_argument("--stride", type=int, default=30, help="The step stride in minute")
parser.add_argument("--verbose", type=str, default="debug", help="The verbose level")
parser.add_argument("--log", type=str, default="", help="Name of the log file")
args = parser.parse_args()

if __name__ == "__main__":
    checkpoints_path = "results/checkpoints"
    
    name = args.name
    if len(name) < 1:
        name = input("Please enter a simulation name (e.g. sim-test): ")
    
    resume = args.resume
    if resume:
        while not os.path.exists(f"{checkpoints_path}/{name}"):
            name = input(f"'{name}' doesn't exists, please re-enter the simulation name: ")
    else:
        while os.path.exists(f"{checkpoints_path}/{name}"):
            name = input(f"The name '{name}' already exists, please enter a new name: ")
    
    checkpoints_folder = f"{checkpoints_path}/{name}"
    
    start_time = args.start
    if resume:
        sim_config = get_config_from_log(checkpoints_folder)
        if sim_config is None:
            print("No checkpoint file found to resume running.")
            exit(0)
        start_step = sim_config["step"]
    else:
        sim_config = get_config(start_time, args.stride, personas)
        start_step = 0
    
    static_root = "frontend/static"
    
    server = SimulateServer(name, static_root, checkpoints_folder, sim_config, start_step, args.verbose, args.log)
    server.simulate(args.step, args.stride)