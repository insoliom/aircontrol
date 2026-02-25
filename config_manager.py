import os
import json

CONFIG_FOLDER = "configs"


class ConfigManager:

    @staticmethod
    def ensure_folder():
        if not os.path.exists(CONFIG_FOLDER):
            os.makedirs(CONFIG_FOLDER)

    @staticmethod
    def list_profiles():
        ConfigManager.ensure_folder()
        return [
            f.replace(".json", "")
            for f in os.listdir(CONFIG_FOLDER)
            if f.endswith(".json")
        ]

    @staticmethod
    def load(profile_name):
        path = os.path.join(CONFIG_FOLDER, profile_name + ".json")
        with open(path, "r") as f:
            return json.load(f)

    @staticmethod
    def save(profile_name, config):
        path = os.path.join(CONFIG_FOLDER, profile_name + ".json")
        with open(path, "w") as f:
            json.dump(config, f, indent=4)

    @staticmethod
    def load_default():
        return ConfigManager.load("default")