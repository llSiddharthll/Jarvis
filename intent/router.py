class IntentRouter:
    def __init__(self):
        self.commands = {}

    def register_command(self, keyword, command_func):
        self.commands[keyword] = command_func

    def parse(self, text):
        text = text.lower()
        for keyword, func in self.commands.items():
            if keyword in text:
                return func
        return None
