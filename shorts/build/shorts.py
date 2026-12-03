"""The shorts: what each one shows and says, in English and Danish.

A segment:
  hook   Emkay's face talking, a big title on top
  face   Emkay's face talking (listen: seconds he listens instead)
  take   the real Emkay, recorded (takes/<lang>/<take>): from/to are seconds or [step, +seconds] of the
         recording; emkay: True voices what Emkay said there, in his voice, at the time he said it, and
         shows what was asked in a bubble; else `say` is told over it (sped up to fit, at most `speed`)
  page   a web page, recorded the same way, with `say` over it
  clip   a part of one of the demo videos in media/demos, a portrait window gliding across it
  langs  the face saying hello in many languages, in each language's own voice
Every short ends with END: the face, emkay.ai and two lines.
"""

END = {"kind": "end", "min": 3.2, "lines": {
    "en": ["Free and open · in your browser", "Your voice stays on your device"],
    "da": ["Frit og åbent · i din browser", "Din stemme bliver på din enhed"]}}

ORDER = ["hey-emkay", "ask", "coach", "dance", "music", "geo", "sing", "jam", "stories", "privacy",
         "languages", "panel", "store", "home", "blocks", "code"]

FUNK = ("funk", ["drums", "bass", "guitar", "brass"], "saints")

SHORTS = {
"hey-emkay": {
  "music": FUNK, "poster": 1.0,
  "segments": [
    {"kind": "hook", "title": {"en": "A voice assistant in your browser", "da": "En stemmeassistent i din browser"},
     "say": {"en": "Hey! I'm Emkay. A voice assistant that lives in your browser.",
             "da": "Hej! Jeg er Emkay. En stemmeassistent, der bor i din browser."}},
    {"kind": "page", "take": "site", "from": 0, "to": 3,
     "say": {"en": "No app. No account. Just open a web page.", "da": "Ingen app. Ingen konto. Bare åbn en hjemmeside."}},
    {"kind": "take", "take": "ask", "emkay": True, "from": [1, -0.3], "to": [1, 5]},
    {"kind": "take", "take": "coach", "from": {"en": [2, 40], "da": [2, 49]}, "to": {"en": [2, 48], "da": [2, 57]},
     "say": {"en": "I can train with you,", "da": "Jeg kan træne med dig,"}},
    {"kind": "take", "take": "dance", "from": [1, 31], "to": [1, 39],
     "say": {"en": "teach you to dance,", "da": "lære dig at danse,"}},
    {"kind": "take", "take": "music", "from": [2, 8], "to": [2, 16],
     "say": {"en": "play music with you,", "da": "spille musik med dig,"}},
    {"kind": "clip", "src": "demos/emkay-sings.mp4", "start": 60, "dur": 5, "pan": [0.5, 0.5], "crop_h": 1.0,
     "say": {"en": "and sing for you.", "da": "og synge for dig."}},
    {"kind": "take", "take": "menu", "from": [5, 0.3], "to": [6, 3.5],
     "say": {"en": "And I listen right here, on the device. Not in a data centre.",
             "da": "Og jeg lytter lige her, på enheden. Ikke i et datacenter."}},
    {"kind": "hook", "title": {"en": "Try me: emkay.ai", "da": "Prøv mig: emkay.ai"},
     "say": {"en": "Built on OpenVoiceOS. Free, and open source.",
             "da": "Bygget på OpenVoiceOS. Frit, og med åben kildekode."}},
  ]},

"ask": {
  "music": ("pop", ["drums", "bass", "piano"], "twinkle"), "poster": 3.0,
  "segments": [
    {"kind": "hook", "title": {"en": "Ask me anything", "da": "Spørg mig om alt"},
     "say": {"en": "Ask me anything. Watch.", "da": "Spørg mig om alt. Se her."}},
    {"kind": "take", "take": "ask", "emkay": True, "from": [1, -0.3], "to": [1, 5]},
    {"kind": "take", "take": "ask", "emkay": True, "from": [3, -0.3], "to": [3, 4]},
    {"kind": "take", "take": "ask", "emkay": True, "from": [4, -0.3], "to": [4, 5.5]},
    {"kind": "face", "say": {"en": "Facts from Wikipedia and Wikidata, sums, units, and much more. Your voice stays on the device. Only the facts are fetched.",
                             "da": "Fakta fra Wikipedia og Wikidata, regnestykker, enheder og meget mere. Din stemme bliver på enheden. Kun fakta bliver hentet."}},
  ]},

"coach": {
  "music": ("funk", ["drums", "bass", "piano", "brass"], "saints"), "music_level": 1.4, "poster": 8.0,
  "segments": [
    {"kind": "hook", "title": {"en": "Your exercise coach", "da": "Din træningscoach"},
     "say": {"en": "Sitting too long? I'm your exercise coach.", "da": "Sidder du for længe? Jeg er din træningscoach."}},
    {"kind": "take", "take": "coach", "emkay": True, "from": [2, -0.4], "to": [2, 3.6]},
    {"kind": "take", "take": "coach", "emkay": True, "from": {"en": [2, 14.5], "da": [2, 19]},
     "to": {"en": [2, 23], "da": [2, 28.3]}},
    {"kind": "take", "take": "coach", "emkay": True, "from": {"en": [2, 31.3], "da": [2, 38.5]},
     "to": {"en": [2, 48], "da": [2, 57]}},
    {"kind": "face", "say": {"en": "Chair, standing, band or breathing. With music from my band, and I count for you.",
                             "da": "Stol, stående, elastik eller vejrtrækning. Med musik fra mit band, og jeg tæller for dig."}},
  ]},

"dance": {
  "music": ("swing", ["drums", "bass", "piano"], "oh_susanna"), "music_level": 1.3, "poster": 9.0,
  "segments": [
    {"kind": "hook", "title": {"en": "Learn to dance", "da": "Lær at danse"},
     "say": {"en": "Can't dance? I'll teach you.", "da": "Kan du ikke danse? Jeg lærer dig det."}},
    {"kind": "take", "take": "dance", "emkay": True, "from": [1, -0.3], "to": [1, 6]},
    {"kind": "take", "take": "dance", "emkay": True, "from": [1, 24.3], "to": [1, 40.5]},
    {"kind": "face", "say": {"en": "Waltz, swing, line dance and more. The footprints light up on the beat.",
                             "da": "Vals, swing, linedance og meget mere. Fodsporene lyser op i takt."}},
  ]},

"music": {
  "music": ("bossa", ["drums", "bass", "guitar"], "fifth"), "music_level": 1.2, "poster": 9.0,
  "segments": [
    {"kind": "hook", "title": {"en": "Your music teacher", "da": "Din musiklærer"},
     "say": {"en": "Piano, guitar or bass? I'm your music teacher.", "da": "Klaver, guitar eller bas? Jeg er din musiklærer."}},
    {"kind": "take", "take": "music", "emkay": True, "from": [1, -0.3], "to": [1, 5]},
    {"kind": "take", "take": "music", "emkay": True, "from": [2, -0.3], "to": [2, 15]},
    {"kind": "face", "say": {"en": "Scales, chords and songs. I show what to play, and the band plays along.",
                             "da": "Skalaer, akkorder og sange. Jeg viser, hvad du skal spille, og bandet spiller med."}},
  ]},

"geo": {
  "music": ("pop", ["drums", "bass", "piano", "strings"], "london_bridge"), "poster": 6.0,
  "segments": [
    {"kind": "hook", "title": {"en": "Quiz time!", "da": "Quiztid!"},
     "say": {"en": "Do you know your flags? Let's find out.", "da": "Kender du dine flag? Lad os se."}},
    {"kind": "take", "take": "geo", "emkay": True, "from": [1, -0.3], "to": [1, 6]},
    {"kind": "take", "take": "geo", "emkay": True, "from": [2, -0.3], "to": [2, 3.5]},
    {"kind": "take", "take": "ask", "emkay": True, "from": [1, -0.3], "to": [1, 5]},
    {"kind": "take", "take": "ask", "emkay": True, "from": [3, -0.3], "to": [3, 4]},
    {"kind": "face", "say": {"en": "Flags, capitals, maps, maths and more. Learning, just by talking.",
                             "da": "Flag, hovedstæder, kort, matematik og meget mere. Lær noget, bare ved at snakke."}},
  ]},

"sing": {
  "music": None, "poster": 8.0,
  "segments": [
    {"kind": "hook", "title": {"en": "Can Emkay sing?", "da": "Kan Emkay synge?"},
     "say": {"en": "Can I sing? Well… I'm a bit shy.", "da": "Kan jeg synge? Tja… jeg er lidt genert."}},
    {"kind": "clip", "src": "demos/emkay-sings.mp4", "start": 21, "dur": 34, "pan": [0.5, 0.5], "crop_h": 1.0, "dark": False,
     "sound": {"en": ["demos/emkay-sings.mp4", 21], "da": ["demos/emkay-sings.mp4", 21]}},
    {"kind": "face", "say": {"en": "My own songs, in my own voice. And karaoke, when it's your turn.",
                             "da": "Mine egne sange, med min egen stemme. Og karaoke, når det er din tur."}},
  ]},

"jam": {
  "music": None, "poster": 8.0,
  "segments": [
    {"kind": "hook", "title": {"en": "A band you lead with your voice", "da": "Et band, du styrer med stemmen"},
     "say": {"en": "Want a band? Just say so.", "da": "Vil du have et band? Sig det bare."}},
    {"kind": "clip", "src": "demos/emkay-jamband.mp4", "start": 5, "dur": 30, "pan": [0.5, 0.5], "crop_h": 1.0, "dark": False,
     "sound": {"en": ["demos/emkay-jamband.mp4", 5], "da": ["demos/emkay-jamband.mp4", 5]}},
    {"kind": "face", "say": {"en": "Drums, bass, a guitar solo, a break. You call it, the band plays. Nine styles, from reggae to tango.",
                             "da": "Trommer, bas, en guitarsolo, et break. Du bestemmer, bandet spiller. Ni stilarter, fra reggae til tango."}},
  ]},

"stories": {
  "music": ("bossa", ["piano", "strings"], "twinkle"), "music_level": 0.8, "poster": 6.0,
  "segments": [
    {"kind": "hook", "title": {"en": "Fairy tales at bedtime", "da": "Eventyr ved sengetid"},
     "say": {"en": "Bedtime? I'll read you a story.", "da": "Sengetid? Jeg læser en historie for dig."}},
    {"kind": "face", "cy": 760, "title": {"en": "The Ugly Duckling", "da": "Den grimme ælling"}, "title_y": 1180,
     "say": {"en": "It was lovely summer weather in the country, and the golden corn, the green oats, and the haystacks piled up in the meadows looked beautiful.",
             "da": "Der var så dejligt ude på landet; det var sommer, kornet stod gult, havren grøn, høet var rejst i stakke nede i de grønne enge."}},
    {"kind": "page", "take": "andersen", "from": 0, "to": 6,
     "say": {"en": "Andersen, Grimm, A Thousand and One Nights, and your own documents. The stories are fetched from free libraries like Wikisource.",
             "da": "H.C. Andersen, Grimm, Tusind og én nat, og dine egne dokumenter. Historierne hentes fra frie biblioteker som Wikisource."}},
  ]},

"privacy": {
  "music": ("reggae", ["drums", "bass", "organ"], "frere_jacques"), "poster": 4.0,
  "segments": [
    {"kind": "hook", "title": {"en": "Who is listening?", "da": "Hvem lytter med?"},
     "say": {"en": "Who hears what you say? Ask me.", "da": "Hvem hører, hvad du siger? Spørg mig."}},
    {"kind": "take", "take": "privacy", "emkay": True, "from": [1, -0.3], "to": [1, 10], "sentences": 2},
    {"kind": "take", "take": "privacy", "emkay": True, "from": [2, -0.3], "to": [2, 6]},
    {"kind": "take", "take": "menu", "from": [5, 0.3], "to": [6, 3.5],
     "say": {"en": "Hearing, speaking and thinking: on this device. And you can see everything I sent out.",
             "da": "Høre, tale og tænke: på denne enhed. Og du kan se alt, hvad jeg har sendt ud."}},
    {"kind": "take", "take": "privacy", "emkay": True, "from": [4, -0.3], "to": [4, 6], "sentences": 1},
    {"kind": "face", "say": {"en": "Ask me, and I tell you exactly what for. It's you who decides.",
                             "da": "Spørg mig, så fortæller jeg præcis hvorfor. Det er dig, der bestemmer."}},
  ]},

"languages": {
  "music": ("bossa", ["drums", "bass", "guitar"], "fifth"), "poster": 3.0,
  "segments": [
    {"kind": "hook", "title": {"en": "I speak your language", "da": "Jeg taler dit sprog"},
     "say": {"en": "Hi! I speak your language.", "da": "Hej! Jeg taler dit sprog."}},
    {"kind": "langs", "words": [["Hallo!", "de_DE-thorsten-medium"], ["¡Hola!", "es_ES-davefx-medium"],
                                ["Bonjour !", "fr_FR-siwis-medium"], ["Ciao!", "it_IT-paola-medium"],
                                ["Hallo!", "nl_NL-pim-medium"], ["Olá!", "pt_PT-tugão-medium"],
                                ["Oi!", "pt_BR-faber-medium"], ["Hola!", "ca_ES-upc_ona-medium"],
                                ["Kaixo!", "eu_ES-antton-medium"], ["Hej!", "da_DK-talesyntese-medium"],
                                ["Hello!", "en_GB-alan-low"]]},
    {"kind": "face", "say": {"en": "Twelve languages, from Danish to Basque. I hear and speak them right on the device, with voices made for each language.",
                             "da": "Tolv sprog, fra dansk til baskisk. Jeg hører og taler dem direkte på enheden, med stemmer lavet til hvert sprog."}},
    {"kind": "take", "take": "panel", "from": [6, -3], "to": [6, 3], "speed": 1.0,
     "say": {"en": "Pick yours in the control panel.", "da": "Vælg dit i kontrolpanelet."}},
  ]},

"panel": {
  "music": FUNK, "poster": 6.0,
  "segments": [
    {"kind": "hook", "title": {"en": "Make me yours", "da": "Gør mig til din"},
     "say": {"en": "Want to change me? Everything is in the settings.", "da": "Vil du lave mig om? Det hele står i indstillingerne."}},
    {"kind": "take", "take": "menu", "from": [1, 0], "to": [2, 3.5],
     "say": {"en": "Microphone, speaker and screen, right here.", "da": "Mikrofon, højttaler og skærm, lige her."}},
    {"kind": "take", "take": "panel", "from": [6, -3], "to": [8, 4], "speed": 2.0,
     "say": {"en": "And the control panel does the rest: language, voice, wake word, skills, backup.",
             "da": "Og kontrolpanelet klarer resten: sprog, stemme, vækkeord, skills og backup."}},
    {"kind": "take", "take": "panel", "from": [9, 0], "to": [12, 4], "speed": 1.8,
     "say": {"en": "Every skill can have its own page. The coach, the band, privacy.",
             "da": "Hver skill kan have sin egen side. Coachen, bandet, privatliv."}},
  ]},

"store": {
  "music": ("pop", ["drums", "bass", "piano", "guitar"], "oh_susanna"), "poster": 4.0,
  "segments": [
    {"kind": "hook", "title": {"en": "The Emkay store", "da": "Emkays butik"},
     "say": {"en": "Want more skills? Here's my store.", "da": "Vil du have flere skills? Her er min butik."}},
    {"kind": "page", "take": "store", "from": 0, "to": 9,
     "say": {"en": "Every skill is tested on a real Emkay every night. Only the ones that work make it in.",
             "da": "Hver skill bliver testet på en rigtig Emkay hver nat. Kun dem, der virker, kommer med."}},
    {"kind": "page", "take": "store", "from": 10, "to": 17,
     "say": {"en": "Tap Get, and it installs on your Emkay. Or just ask me to install it.",
             "da": "Tryk Hent, så bliver den installeret på din Emkay. Eller bed mig bare om det."}},
  ]},

"home": {
  "music": ("reggae", ["drums", "bass", "organ", "guitar"], "frere_jacques"), "poster": 4.0,
  "segments": [
    {"kind": "hook", "title": {"en": "Emkay Home", "da": "Emkay Home"},
     "say": {"en": "One assistant for the whole house? Meet Emkay Home.", "da": "Én assistent til hele huset? Mød Emkay Home."}},
    {"kind": "page", "take": "home", "from": 0, "to": 6,
     "say": {"en": "One OpenVoiceOS in your house, and every phone and tablet becomes an Emkay that talks to it.",
             "da": "Én OpenVoiceOS i dit hus, og hver telefon og tablet bliver en Emkay, der taler med den."}},
    {"kind": "page", "take": "home", "from": 6, "to": 12,
     "say": {"en": "Lights and heat by voice, locally. IKEA, Hue, Shelly, or Home Assistant.",
             "da": "Lys og varme med stemmen, lokalt. IKEA, Hue, Shelly eller Home Assistant."}},
    {"kind": "face", "say": {"en": "And it all stays in your house. Optional: every Emkay works on its own too.",
                             "da": "Og det hele bliver i dit hus. Helt valgfrit: hver Emkay klarer sig også selv."}},
  ]},

"blocks": {
  "music": ("pop", ["drums", "bass", "piano"], "mary_lamb"), "poster": 5.0,
  "segments": [
    {"kind": "hook", "title": {"en": "Teach me something new", "da": "Lær mig noget nyt"},
     "say": {"en": "Want to teach me something new? Snap it together.", "da": "Vil du lære mig noget nyt? Sæt det sammen af klodser."}},
    {"kind": "clip", "src": "demos/emkay-blocks-show-me-how.mp4", "start": 24, "dur": 11, "show": 7,
     "pan": [0.0, 0.45],
     "say": {"en": "Emkay Blocks: what someone says, what I answer. Like Scratch, for a voice assistant.",
             "da": "Emkay Blocks: hvad nogen siger, hvad jeg svarer. Som Scratch, bare til en stemmeassistent."}},
    {"kind": "clip", "src": "demos/emkay-blocks-show-me-how.mp4", "start": 172, "dur": 12, "show": 7,
     "pan": [0.15, 0.8],
     "say": {"en": "Press Try it, and I run your skill right next to the blocks.",
             "da": "Tryk Prøv det, så kører jeg din skill lige ved siden af klodserne."}},
    {"kind": "page", "take": "blocks", "from": 0, "to": 6,
     "say": {"en": "In your own language. Nothing to install.", "da": "På dit eget sprog. Intet at installere."}},
  ]},

"code": {
  "music": ("funk", ["drums", "bass", "guitar"], "mountain_king"), "poster": 5.0,
  "segments": [
    {"kind": "hook", "title": {"en": "Real code, in your browser", "da": "Rigtig kode, i din browser"},
     "say": {"en": "Ready for real code? Emkay Code.", "da": "Klar til rigtig kode? Emkay Code."}},
    {"kind": "clip", "src": "demos/emkay-dev-show-and-tell.mp4", "start": 145, "dur": 12, "show": 7,
     "pan": [0.15, 0.9],
     "say": {"en": "VS Code in the browser, with me right next to your code.",
             "da": "VS Code i browseren, med mig lige ved siden af din kode."}},
    {"kind": "clip", "src": "demos/emkay-dev-show-and-tell.mp4", "start": 182, "dur": 12, "show": 7,
     "pan": [0.3, 1.0],
     "say": {"en": "Write a skill, test it, and hear me answer. A real OpenVoiceOS skill.",
             "da": "Skriv en skill, test den, og hør mig svare. En rigtig OpenVoiceOS-skill."}},
    {"kind": "page", "take": "code", "from": 0, "to": 6,
     "say": {"en": "No installing, no account, no cloud. All in your browser.",
             "da": "Ingen installation, ingen konto, ingen cloud. Alt i din browser."}},
  ]},
}
