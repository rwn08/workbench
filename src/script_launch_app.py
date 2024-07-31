from script_ssh_command import ScriptSshCommand


class ScriptLaunchApp(ScriptSshCommand):
    """
    Uses AS to launch an app by id (e.g. "pointer.cherry.team.nex.luminous")
    """

    def __init__(self, appid: str = "", **kwargs):
        """

        @param appid: The Llama appid, e.g. pointer.cherry.team.nex.luminous
        @param kwargs:
        """
        self.appid = appid
        # Literal ssh shell call is:
        # 'curl -d "" http://127.0.0.1:9001/as/apps/action/launch?appId=pointer.cherry.team.nex.luminous 2>/dev/null'

        template = 'curl -d "" http://127.0.0.1:9001/as/apps/action/launch?appId=<appid> 2>/dev/null'
        call = template.replace("<appid>", appid)
        kwargs["call"] = call
        super().__init__(**kwargs)

    @staticmethod
    def serialise_dict():
        result = {"appid": None}
        result.update(ScriptSshCommand.serialise_dict())
        del result["call"]
        return result

    def is_valid(self):
        if self.appid:
            return True
        return False
