from script_ssh_command import ScriptSshCommand


class ScriptLaunchApp(ScriptSshCommand):
    """
    Uses AS to launch an app by id (e.g. "pointer.cherry.team.nex.luminous")
    """

    def __init__(self, appid, **kwargs):
        """

        @param appid: The Llama appid, e.g. pointer.cherry.team.nex.luminous
        @param kwargs:
        """
        # Literal ssh shell call is:
        # 'curl -d "" http://127.0.0.1:9001/as/apps/action/launch?appId=pointer.cherry.team.nex.luminous 2>/dev/null'
        call = 'curl -d "" http://127.0.0.1:9001/as/apps/action/launch?appId=pointer.cherry.team.nex.luminous 2>/dev/null'.replace(
            "<appid>", appid)
        super().__init__(call, **kwargs)

    @staticmethod
    def serialise_dict():
        result = ScriptSshCommand.serialise_dict()
        result.update({
            "appid": None
        })
        return result
