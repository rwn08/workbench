from script_ssh_command import ScriptSshCommand
from process_utils import Result
from ui.property_sheet import IDescribableProperties, PropertyDescriptorTable, PropertyDescriptor


class ScriptLaunchApp(ScriptSshCommand, IDescribableProperties):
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

        # template = 'curl -d "" http://127.0.0.1:9001/as/apps/action/launch?appId=<appid> 2>/dev/null'
        # call = template.replace("<appid>", appid)
        self.update_call()

        kwargs["call"] = self.call
        super().__init__(**kwargs)

    def update_call(self):
        template = 'curl -d "" http://127.0.0.1:9001/as/apps/action/launch?appId=<appid> 2>/dev/null'
        self.call = template.replace("<appid>", self.appid)

    def play(self) -> Result:
        """
        Runs the command over SSH and returns the Result object.
        """
        self.update_call()

        return super().play()


    def to_value(self):
        return f"{self.appid}"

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

    @classmethod
    def get_apps_generator(cls, prop_item):
        result = ["Airplay", "DiscoveryPlus", "DisneyPlus", "Netflix", "NexBowling", "NexGalax", "NexStarzzle",
                  "NexTennis", "NexTumboBots", "ParamountPlus", "Vevo", "YouTube", "amazon.music", "apple.tv",
                  "cherry.com.sky.minerush", "com.bskyb.bbcbridge", "com.bskyb.bbcwebapp", "com.bskyb.epgui",
                  "com.bskyb.help", "com.bskyb.sports", "com.sky.all4", "com.sky.cherry-onboarding", "com.sky.dvbapp",
                  "com.sky.golfpass", "com.sky.gonzo.lite", "com.sky.itv", "com.sky.my-sky", "com.sky.my5",
                  "com.sky.qkids", "com.sky.radioplayer", "com.sky.reset-pin", "com.sky.santatracker",
                  "com.sky.sports.hub", "com.sky.sports.lng.hub.test", "com.sky.sports.seamless",
                  "com.sky.sports.three", "com.sky.store.tv", "com.sky.stv", "com.sky.trials.app",
                  "com.sky.trials.odta", "com.sky.watchtogether", "com.sky.weather", "com.sky.weather.trials",
                  "com.spotify.Spotify.TVv2", "cug.trials.app", "dazn", "fiit.tv", "global.player", "hayu", "iPlayer",
                  "juglr", "mvmnt", "play.works", "pointer.cherry.amazon.luna",
                  "pointer.cherry.com.aardman.morph.cherry", "pointer.cherry.com.blacknut.client",
                  "pointer.cherry.com.halfbrick.fruitninjasky", "pointer.cherry.com.halfbrick.fruitninjasky.demo",
                  "pointer.cherry.com.marmalade.monopoly", "pointer.cherry.com.nvidia.geforcenow",
                  "pointer.cherry.com.qkids.discjump", "pointer.cherry.com.qkids.foodhop",
                  "pointer.cherry.com.sky.cherry.beepbeepbop", "pointer.cherry.com.sky.skylivebtpairing",
                  "pointer.cherry.com.sky.skyworlds", "pointer.cherry.com.stingray.karaoke.tv",
                  "pointer.cherry.com.withutraining.tv", "pointer.cherry.team.nex.arcadexp",
                  "pointer.cherry.team.nex.basketball", "pointer.cherry.team.nex.gokeeper",
                  "pointer.cherry.team.nex.legoninjago", "pointer.cherry.team.nex.luminous",
                  "pointer.cherry.team.nex.miniacs", "pointer.cherry.team.nex.party", "pointer.cherry.team.nex.peppa",
                  "pointer.cherry.team.nex.plane", "pointer.cherry.team.nex.starri",
                  "pointer.cherry.team.nex.starri.retails_demo", "pointer.cherry.team.nex.whackamole",
                  "pointer.cherry.uk.co.inductible.sandwichstacker", "pointer.cherry.uk.co.inductible.tunneljam",
                  "pointer.cherry.uk.sky.iaai.playexperience", "pointer.cherry.uk.sky.iaai.videobooth.prod",
                  "pointer.cherry.uk.sky.iaai.videocollection", "pointer.cherry.us.zoom.tv", "prime.video", "roxi",
                  "tntsports", "uktv", "xumo", ]
        return result

    @classmethod
    def describe_properties(cls, property_table: PropertyDescriptorTable):
        super().describe_properties(property_table)
        props = [
            PropertyDescriptor("appid", force_type=list, style="highlight",
                               options_generator=cls.get_apps_generator, options_filter=True,
                               tip_text="The app id to launch. The dropdown is pre-populated with known apps. You may enter ANY app id even if not listed.")
        ]
        property_table.add(cls, props)
