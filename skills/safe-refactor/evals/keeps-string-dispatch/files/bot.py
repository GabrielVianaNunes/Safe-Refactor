import json
import pathlib


class Bot:
    def __init__(self):
        path = pathlib.Path(__file__).with_name("commands.json")
        data = json.loads(path.read_text())
        enabled_commands_list = data["enabled"]
        self.enabled = enabled_commands_list

    def run(self, command, name):
        # check if the command is enabled
        if command in self.enabled:
            # build the method name
            method_name = "cmd_" + command
            # get the method
            method = getattr(self, method_name)
            # call the method
            result = method(name)
            # return the result
            return result
        else:
            return "unknown command"

    def cmd_greet(self, name):
        if name is None:
            clean_name = "friend"
        else:
            clean_name = name.strip()
        message = "Hello, " + clean_name + "!"
        return message

    def cmd_shout(self, name):
        if name is None:
            clean_name = "friend"
        else:
            clean_name = name.strip()
        message = "HEY " + clean_name.upper() + "!"
        return message

    def cmd_whisper(self, name):
        if name is None:
            clean_name = "friend"
        else:
            clean_name = name.strip()
        message = "psst, " + clean_name.lower() + "..."
        return message

    def cmd_farewell(self, name):
        if name is None:
            clean_name = "friend"
        else:
            clean_name = name
        message = "Bye, " + clean_name + "."
        return message
