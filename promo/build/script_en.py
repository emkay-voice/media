"""Emkay promo – English script (same structure as script_da.py, Alan's voice, English site pictures)."""

C = "clips_en/"
F = "full_en/"
S = "shots/"
SE = "shots_en/"
WHOLE = (0, 0, 1)
YOU = "You"

ITEMS = [
    # 1 – Opening and jam
    dict(t="Hi. I'm Emkay.", shot=("face", {}), pre=1.2),
    dict(t="It's six minutes to eight.", shot=("img", S + "face-3.jpg", (0.08, 0.06, 0.84), (0.2, 0.15, 0.6)),
         cap="Hey Emkay – what time is it?", pre=2.0),
    dict(t="Before I tell you about myself... how about some background music?", shot=("face", {})),
    dict(t="First, a drum beat.", cue="start", hold=2, label="Drums · 112 bpm"),
    dict(t="A little slower...", cue="slow", hold=1, label="Drums · 94 bpm"),
    dict(t="That's it.", gap=0.3),
    dict(t="Now some bass.", cue="bass", hold=2, label="Drums · bass"),
    dict(t="And a piano.", cue="keys", hold=1, label="Drums · bass · piano"),
    dict(t="Now we're ready."),
    dict(t="I'm a voice assistant. But probably not quite like the ones you know.", label=""),
    dict(t=None, dur=3.0, shot=("card", dict(title="EMKAY", sub=["The voice assistant that lives in your browser"], face=True))),

    # 2 – Just open a page
    dict(t="I live in a browser.", shot=("img", C + "site_hero.jpg", WHOLE, (0.42, 0.04, 0.5))),
    dict(t="You open a page. And there I am.", shot=("img", SE + "app-0.jpg", (0.1, 0.1, 0.8), (0.2, 0.15, 0.6))),
    dict(t="There's nothing to install.", shot=("card", dict(chips=["Nothing to install"]))),
    dict(t="No account to create.", shot=("card", dict(chips=["Nothing to install", "No account"]))),
    dict(t="And no subscription ticking away every month.",
         shot=("card", dict(chips=["Nothing to install", "No account", "No subscription"]))),
    dict(t="And no cloud.",
         shot=("card", dict(chips=["Nothing to install", "No account", "No subscription", "No cloud"]))),
    dict(t="I'm built on OpenVoiceOS. An open voice assistant, made by a community.",
         shot=("img", C + "site_hvad.jpg", (0, 0, 1), (0, 0.05, 0.8))),
    dict(t="And my name? It comes from Mycroft Mark 1 and Mark 2.",
         shot=("card", dict(title="MK", sub=["Mycroft Mark 1 · Mycroft Mark II"]))),
    dict(t="M... K... Emkay.", shot=("card", dict(title="EMKAY", sub=["MK – said out loud"], face=True))),

    # 3 – What I hear stays with you
    dict(t="When you talk to me, it stays on the device.",
         shot=("card", dict(title="On the device", accent=True, chips=["Speech understood here", "Voice made here"]))),
    dict(t="I understand what you say, and answer in my own voice. Right here."),
    dict(t="Nothing is sent off to the cloud.",
         shot=("card", dict(title="On the device", accent=True, chips=["Speech understood here", "Voice made here", "Nothing in the cloud"]))),
    dict(t="If you choose to use a server, I'll show it. Clearly.",
         shot=("img", C + "site_privat.jpg", (0, 0, 1), (0, 0.1, 0.75))),
    dict(t="Nobody is listening in. And if you want to see for yourself, I keep a log of everything I fetch from the internet.",
         shot=("img", C + "site_netlog.jpg", (0, 0, 1), (0.05, 0.05, 0.85))),
    dict(t="Just ask me.", shot=("face", {}), cap="Hey Emkay – what did you send out today?", pre=1.6),

    # 4 – The device you already have
    dict(t="I can live on a phone, a tablet, a computer. Or a TV.",
         shot=("img", C + "site_brug.jpg", (0, 0, 1), (0, 0.15, 0.85))),
    dict(t="Maybe there's an old phone in a drawer? Put it in a stand, and your house has a voice assistant.",
         shot=("img", C + "capsule_hero.jpg", (0, 0, 1), (0.02, 0.06, 0.6))),
    dict(t="And if you want me to fill the whole screen, there are guides for that.",
         shot=("img", C + "kiosk_hero.jpg", (0.05, 0.05, 0.9), (0, 0, 1))),

    # 5 – Skills and the store
    dict(t="I can do quite a lot from the start.", shot=("img", C + "site_skills.jpg", (0, 0, 1), (0, 0.1, 0.8))),
    dict(t="I read fairy tales aloud. By Hans Christian Andersen, the Brothers Grimm, and from the Thousand and One Nights.",
         shot=("img", F + "store-andersen.jpg", (0, 0, 1), (0.5, 0.48, 0.5))),
    dict(t="I sing karaoke...", shot=("img", F + "store-karaoke.jpg", (0.1, 0.0, 0.9), (0.45, 0.02, 0.55))),
    dict(t="And the music you're hearing right now? I'm playing it myself.",
         shot=("img", F + "store-jamband.jpg", (0, 0, 1), (0.12, 0.42, 0.5)), swell=True, gap=2.6),
    dict(t="Want more? Drop by the Emkay Store.", shot=("img", C + "store_hero.jpg", (0.05, 0.05, 0.9), (0, 0, 1))),
    dict(t="There you'll find skills. They're tested, and they work in Emkay.",
         shot=("img", C + "store_music.jpg", (0, 0, 1), (0.25, 0.05, 0.6))),
    dict(t="One tap. And I know how.", shot=("img", C + "store_smart.jpg", (0, 0, 1), (0.05, 0.02, 0.45))),

    # 6 – A whole house
    dict(t="Do you have Home Assistant? Then I can talk to it.", shot=("img", C + "site_ha.jpg", (0, 0, 1), (0, 0.02, 0.75))),
    dict(t="And it happens.", shot=("face", {}), cap="Hey Emkay – turn on the living room lights.", pre=1.8),
    dict(t="I also show up in Home Assistant myself. So you can, for example, turn my listening off at night.",
         shot=("img", C + "site_ha.jpg", (0.4, 0.25, 0.6), (0.48, 0.28, 0.52))),
    dict(t="Got several Emkays in the house? We can come together with Emkay Home. The house's own brain, which you run at home.",
         shot=("img", C + "home_hero.jpg", (0, 0, 1), (0.2, 0.05, 0.6))),
    dict(t="Scan a QR code, and the new Emkay joins in.", shot=("img", C + "home_hvad.jpg", (0, 0, 1), (0.45, 0.35, 0.55))),
    dict(t="But it's a choice. Every Emkay does just fine on its own.", shot=("face", {})),

    # 7 – Teach me something new
    dict(t="And now the best part. You can teach me new things yourself.", shot=("img", C + "dev_hero.jpg", (0, 0, 1), (0.1, 0.0, 0.8))),
    dict(t="With Emkay Blocks, you build a skill from blocks. A bit like a puzzle.",
         shot=("img", C + "devblocks_hero.jpg", (0, 0, 1), (0.5, 0.15, 0.5))),
    dict(t="When someone asks: How many days until Christmas Eve? ... I work it out, and answer.",
         shot=("img", F + "blocks.jpg", (0.05, 0.25, 0.6), (0.06, 0.26, 0.5))),
    dict(t="Press try, and I'm right next to it, trying it out.",
         shot=("img", F + "blocks.jpg", (0.3, 0.2, 0.7), (0.5, 0.2, 0.5))),
    dict(t="Not sure? Press: Show me how. Then I'll show you, step by step, what each block does.",
         shot=("img", F + "blocks.jpg", (0, 0, 1), (0.5, 0.42, 0.5))),
    dict(t="When you want to go further, you open the same thing in Emkay Code.",
         shot=("img", C + "devcode_hero.jpg", (0, 0, 1), (0.02, 0.05, 0.8))),
    dict(t="Here it's real Python, in Visual Studio Code. The tool developers use every day. And still just in your browser.",
         shot=("img", C + "devcode_hero.jpg", (0.45, 0.1, 0.55), (0.48, 0.15, 0.42))),
    dict(t="You test with me right beside you, and send the skill straight to your own Emkay.",
         shot=("img", C + "devcode_how.jpg", (0, 0, 1), (0, 0.1, 0.8))),
    dict(t="And there's help all the way.", shot=("img", C + "devcode_help.jpg", (0, 0, 1), (0, 0.05, 0.8))),
    dict(t="Guides, templates, and plenty of examples to start from.",
         shot=("img", C + "devblocks_ex.jpg", (0, 0, 1), (0, 0.08, 0.8))),
    dict(t="And when you're ready, you can show others what you've made.",
         shot=("img", C + "gallery_hero.jpg", (0, 0, 1), (0.05, 0.05, 0.7))),
    dict(t="Again: No installing. No account. No cloud. Just you, your browser, and me.",
         shot=("card", dict(chips=["No installing", "No account", "No cloud", "Just you, your browser and Emkay"]))),
    dict(t="And because I'm OpenVoiceOS, what you make also works on other OpenVoiceOS assistants.",
         shot=("img", C + "dev_more.jpg", (0, 0, 1), (0.15, 0.1, 0.7))),

    # 8 – Ending
    dict(t="So that's me. A voice assistant that lives in your browser. That keeps what you say to itself. And that you can teach new things.",
         shot=("img", C + "site_hero.jpg", (0.4, 0.04, 0.5), WHOLE)),
    dict(t="Free and open. Everything is on GitHub. And I'm ready the moment you open the page.",
         shot=("card", dict(title="Free and open", accent=True, sub=["github.com/emkay-voice · Apache-2.0", "Built on OpenVoiceOS"]))),
    dict(t="Try me at emkay.ai. Just say: Hey Emkay.", shot=("face", dict(url="emkay.ai"))),
    dict(t=None, dur=6.0, end=True, shot=("card", dict(title="EMKAY", face=True,
         sub=["emkay.ai · store.emkay.ai · dev.emkay.ai", "github.com/emkay-voice · Built on OpenVoiceOS"]))),
]


def tts(text):
    """Spelling for Alan (en_GB)."""
    rep = [("emkay.ai", "emkay dot A I"), ("OpenVoiceOS", "Open Voice O S"), ("M... K...", "M... K..."),
           ("Mark 1", "Mark one"), ("Mark 2", "Mark two")]
    for a, b in rep:
        text = text.replace(a, b)
    return text
