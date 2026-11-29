"""Emkay promo – Danish script. Each item is one line Emkay says (or a silent beat).

Keys:
  t      text shown as subtitle (and spoken, after tts() spelling fixes)
  shot   starts a new picture: ("img", file, from_rect, to_rect) | ("face", opts) | ("card", opts)
         rects are (x, y, w) as fractions of the image width/height; height follows 16:9
  cap    a speech bubble with what the *user* says, shown for the whole item
  pre    seconds of quiet before the line (e.g. to read the bubble)
  gap    seconds after the line (default 0.75)
  cue    music change after this line, on the next bar: start | slow | bass | keys
  hold   bars to let the music play after the cue before the next line
  label  small jam label on the face screen
  swell  let the music up after this line
  dur    silent item length (when t is None)
"""

C = "clips2/"
F = "full/"
S = "shots/"
WHOLE = (0, 0, 1)

ITEMS = [
    # 1 – Åbning og jam
    dict(t="Hej. Jeg hedder Emkay.", shot=("face", {}), pre=1.2),
    dict(t="Klokken er seks minutter i otte.", shot=("img", S + "face-3.jpg", (0.08, 0.06, 0.84), (0.2, 0.15, 0.6)),
         cap="Hey Emkay – hvad er klokken?", pre=2.0),
    dict(t="Før jeg fortæller om mig selv... skal vi ikke have lidt baggrundsmusik?", shot=("face", {})),
    dict(t="Først en trommerytme.", cue="start", hold=2, label="Trommer · 112 bpm"),
    dict(t="Lidt langsommere...", cue="slow", hold=1, label="Trommer · 94 bpm"),
    dict(t="Sådan.", gap=0.3),
    dict(t="Og så en bas.", cue="bass", hold=2, label="Trommer · bas"),
    dict(t="Og et klaver.", cue="keys", hold=1, label="Trommer · bas · klaver"),
    dict(t="Nu er vi klar."),
    dict(t="Jeg er en taleassistent. Men nok ikke helt som dem, du kender.", label=""),
    dict(t=None, dur=3.0, shot=("card", dict(title="EMKAY", sub=["Taleassistenten, der bor i din browser"], face=True))),

    # 2 – Bare åbn en side
    dict(t="Jeg bor i en browser.", shot=("img", C + "site_hero.jpg", WHOLE, (0.42, 0.04, 0.5))),
    dict(t="Du åbner en side. Og så er jeg der.", shot=("img", S + "app-0.jpg", (0.1, 0.1, 0.8), (0.2, 0.15, 0.6))),
    dict(t="Der er ikke noget at installere.", shot=("card", dict(chips=["Intet at installere"]))),
    dict(t="Ingen konto at oprette.", shot=("card", dict(chips=["Intet at installere", "Ingen konto"]))),
    dict(t="Og intet abonnement, der løber hver måned.",
         shot=("card", dict(chips=["Intet at installere", "Ingen konto", "Intet abonnement"]))),
    dict(t="Og ingen sky.",
         shot=("card", dict(chips=["Intet at installere", "Ingen konto", "Intet abonnement", "Ingen sky"]))),
    dict(t="Jeg er bygget på OpenVoiceOS. En åben taleassistent, lavet af et fællesskab.",
         shot=("img", C + "site_hvad.jpg", (0, 0, 1), (0, 0.05, 0.8))),
    dict(t="Og mit navn? Det kommer fra Mycroft Mark 1 og Mark 2.",
         shot=("card", dict(title="MK", sub=["Mycroft Mark 1 · Mycroft Mark II"]))),
    dict(t="M... K... Emkay.", shot=("card", dict(title="EMKAY", sub=["MK – sagt højt"], face=True))),

    # 3 – Det jeg hører, bliver hos dig
    dict(t="Når du taler til mig, bliver det på enheden.",
         shot=("card", dict(title="På enheden", accent=True, chips=["Tale forstås her", "Stemmen laves her"]))),
    dict(t="Jeg forstår det, du siger, og svarer med min egen stemme. Lige her."),
    dict(t="Der bliver ikke sendt noget ud i skyen.",
         shot=("card", dict(title="På enheden", accent=True, chips=["Tale forstås her", "Stemmen laves her", "Intet i skyen"]))),
    dict(t="Vælger du selv at bruge en server, så viser jeg det. Tydeligt.",
         shot=("img", C + "site_privat.jpg", (0, 0, 1), (0, 0.1, 0.75))),
    dict(t="Ingen lytter med. Og vil du se det med egne øjne, holder jeg en log over alt, hvad jeg henter på nettet.",
         shot=("img", C + "site_netlog.jpg", (0, 0, 1), (0.05, 0.05, 0.85))),
    dict(t="Du kan bare spørge mig.", shot=("face", {}), cap="Hey Emkay – hvad har du sendt ud i dag?", pre=1.6),

    # 4 – Den enhed, du allerede har
    dict(t="Jeg kan bo på en telefon, en tablet, en computer. Eller et fjernsyn.",
         shot=("img", C + "site_brug.jpg", (0, 0, 1), (0, 0.15, 0.85))),
    dict(t="Måske ligger der en gammel telefon i skuffen? Sæt den i en holder, så har dit hus en taleassistent.",
         shot=("img", C + "capsule_hero.jpg", (0, 0, 1), (0.02, 0.06, 0.6))),
    dict(t="Og vil du have mig til at fylde hele skærmen, er der guides til det.",
         shot=("img", C + "kiosk_hero.jpg", (0.05, 0.05, 0.9), (0, 0, 1))),

    # 5 – Skills og storen
    dict(t="Jeg kan en hel del fra start.", shot=("img", C + "site_skills.jpg", (0, 0, 1), (0, 0.1, 0.8))),
    dict(t="Jeg læser eventyr op. Af H.C. Andersen, Brødrene Grimm og fra Tusind og én nat.",
         shot=("img", F + "store-andersen.jpg", (0, 0, 1), (0.5, 0.48, 0.5))),
    dict(t="Jeg synger karaoke...", shot=("img", F + "store-karaoke.jpg", (0.1, 0.0, 0.9), (0.45, 0.02, 0.55))),
    dict(t="Og musikken, du hører lige nu? Den spiller jeg selv.",
         shot=("img", F + "store-jamband.jpg", (0, 0, 1), (0.12, 0.42, 0.5)), swell=True, gap=2.6),
    dict(t="Vil du have mere, så kig forbi Emkay Store.", shot=("img", C + "store_hero.jpg", (0.05, 0.05, 0.9), (0, 0, 1))),
    dict(t="Der finder du færdigheder. Vi kalder dem skills. De er testet, og de virker i Emkay.",
         shot=("img", C + "store_music.jpg", (0, 0, 1), (0.25, 0.05, 0.6))),
    dict(t="Ét tryk. Og så kan jeg dem.", shot=("img", C + "store_smart.jpg", (0, 0, 1), (0.05, 0.02, 0.45))),

    # 6 – Et helt hus
    dict(t="Har du Home Assistant? Så kan jeg tale med det.", shot=("img", C + "site_ha.jpg", (0, 0, 1), (0, 0.02, 0.75))),
    dict(t="Og så sker det.", shot=("face", {}), cap="Hey Emkay – tænd lyset i stuen.", pre=1.8),
    dict(t="Jeg dukker også selv op i Home Assistant. Så kan du for eksempel slå min lytning fra om natten.",
         shot=("img", C + "site_ha.jpg", (0.4, 0.25, 0.6), (0.48, 0.28, 0.52))),
    dict(t="Har du flere Emkays i huset, kan vi samles med Emkay Home. Husets egen hjerne, som du selv kører derhjemme.",
         shot=("img", C + "home_hero.jpg", (0, 0, 1), (0.2, 0.05, 0.6))),
    dict(t="Scan en QR-kode, så er den nye Emkay med.", shot=("img", C + "home_hvad.jpg", (0, 0, 1), (0.45, 0.35, 0.55))),
    dict(t="Men det er et valg. Hver Emkay klarer sig fint på egen hånd.", shot=("face", {})),

    # 7 – Lær mig noget nyt
    dict(t="Og så det bedste. Du kan selv lære mig nye ting.", shot=("img", C + "dev_hero.jpg", (0, 0, 1), (0.1, 0.0, 0.8))),
    dict(t="Med Emkay Blocks bygger du en skill med klodser. Lidt som et puslespil.",
         shot=("img", C + "devblocks_hero.jpg", (0, 0, 1), (0.5, 0.15, 0.5))),
    dict(t="Når nogen spørger: Hvor mange dage er der til jul? ... så regner jeg det ud, og svarer.",
         shot=("img", F + "blocks.jpg", (0.05, 0.28, 0.6), (0.06, 0.28, 0.5))),
    dict(t="Tryk på start, så står jeg lige ved siden af og prøver det.",
         shot=("img", F + "blocks.jpg", (0.3, 0.2, 0.7), (0.5, 0.2, 0.5))),
    dict(t="Er du i tvivl, så tryk: Vis mig hvordan. Så viser jeg dig, skridt for skridt, hvad hver klods gør.",
         shot=("img", F + "blocks.jpg", (0, 0, 1), (0.05, 0.05, 0.75))),
    dict(t="Når du vil videre, åbner du det samme i Emkay Code.", shot=("img", C + "devcode_hero.jpg", (0, 0, 1), (0.02, 0.05, 0.8))),
    dict(t="Her er det rigtig Python, i Visual Studio Code. Det værktøj, udviklere bruger hver dag. Og stadig bare i din browser.",
         shot=("img", C + "devcode_hero.jpg", (0.45, 0.1, 0.55), (0.48, 0.15, 0.42))),
    dict(t="Du tester med mig ved siden af, og sender skillen direkte til din egen Emkay.",
         shot=("img", C + "devcode_how.jpg", (0, 0, 1), (0, 0.1, 0.8))),
    dict(t="Og hele vejen er der hjælp.", shot=("img", C + "devcode_help.jpg", (0, 0, 1), (0, 0.05, 0.8))),
    dict(t="Guides, skabeloner og en hel del eksempler, du kan tage udgangspunkt i.",
         shot=("img", C + "devblocks_ex.jpg", (0, 0, 1), (0, 0.08, 0.8))),
    dict(t="Og når du er klar, kan du vise andre, hvad du har lavet.",
         shot=("img", C + "gallery_hero.jpg", (0, 0, 1), (0.05, 0.05, 0.7))),
    dict(t="Igen: Ingen installation. Ingen konto. Ingen sky. Bare dig, din browser og mig.",
         shot=("card", dict(chips=["Ingen installation", "Ingen konto", "Ingen sky", "Bare dig, din browser og Emkay"]))),
    dict(t="Og fordi jeg er OpenVoiceOS, virker det, du laver, også på andre OpenVoiceOS-assistenter.",
         shot=("img", C + "dev_more.jpg", (0, 0, 1), (0.15, 0.1, 0.7))),

    # 8 – Afslutning
    dict(t="Så det var mig. En taleassistent, der bor i din browser. Som holder på det, du siger. Og som du selv kan lære nye ting.",
         shot=("img", C + "site_hero.jpg", (0.4, 0.04, 0.5), WHOLE)),
    dict(t="Frit og åbent. Alting ligger på GitHub. Og jeg er klar, så snart du åbner siden.",
         shot=("card", dict(title="Frit og åbent", accent=True, sub=["github.com/emkay-voice · Apache-2.0", "Bygget på OpenVoiceOS"]))),
    dict(t="Prøv mig på emkay.ai. Sig bare: Hey Emkay.", shot=("face", dict(url="emkay.ai"))),
    dict(t=None, dur=6.0, end=True, shot=("card", dict(title="EMKAY", face=True,
         sub=["emkay.ai · store.emkay.ai · dev.emkay.ai", "github.com/emkay-voice · Bygget på OpenVoiceOS"]))),
]


def tts(text):
    """Spelling for the Danish Piper voice."""
    rep = [("Emkay Store", "Em kæi Stoor"), ("emkay.ai", "em kæi punktum a i"), ("Emkays", "Em kæier"), ("Emkay", "Em kæi"),
           ("Hey", "Hai"), ("M... K...", "Em... Kæi..."), ("OpenVoiceOS-assistenter", "Åpen Vojs O Es assistenter"),
           ("OpenVoiceOS", "Åpen Vojs O Es"), ("H.C. Andersen", "Hå Se Andersen"), ("Mycroft", "Majkroft"),
           ("server", "sørver"), ("Emkay Store", "Em kæi Stoor"), ("GitHub", "Git hub"),
           ("Python", "Pyton"), ("QR-kode", "QR kode")]
    for a, b in rep:
        text = text.replace(a, b)
    return text
