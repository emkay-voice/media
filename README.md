# <img src='https://raw.githubusercontent.com/emkay-voice/design/main/icons/media.png' card_color='#000000' width='50' height='50' style='vertical-align:bottom'/> Emkay media

Videos and recordings of [Emkay](https://github.com/emkay-voice/emkay), OpenVoiceOS in your browser,
and how they are made. Shown at **https://emkay.ai/media/** (GitHub Pages; every item has its own link,
e.g. `emkay.ai/media/#promo-da`). The files are played straight from the site – no YouTube, nothing that tracks.

| Folder | What is in it |
| --- | --- |
| `shorts/` | Short 9:16 videos for TikTok, YouTube Shorts and Reels, one thing Emkay can do in each, in English and Danish (`emkay-<name>-<lang>.mp4`, posters in `posters/`), and `build/`: the code that records the real Emkay in a phone-sized window and puts the shorts together |
| `promo/` | The promo film in Danish and English, and `build/`: the code that makes it (script, voice, jam, screenshots, the visage face) |
| `demos/` | Screen recordings of Emkay in use: Emkay Dev, Emkay Blocks' "Show me how", the jam band, Emkay singing, About Emkay (Emkay telling about himself in Danish and English, made by [ovos-skill-about-emkay](https://github.com/emkay-voice/ovos-skill-about-emkay)'s `tools/make_video.py` from the skill's own scenes) – the exercise coach with the jam band, and Emkay Home's brands for Show and tell (the house's control panel with a real openHAB, the manual, the jam band's funk), made by code; `tools/` holds the recording scripts (`tools/exercise-coach/` the coach video's, `tools/home-brands/` the Emkay Home video's) |
| `music/` | Emkay singing (`sings/`), karaoke versions for you to sing (`karaoke/`), jam band demos (`jamband/`) and the songs' lyrics in every language they have (`lyrics/`, made from ovos-skill-karaoke's songbook by `make_lyrics.py`) |
| `diverse/` | Drafts, older takes and samples from along the way – not perfect, but good to have. Not shown on the page |

`index.html` and `texts.js` are the page, built like the other pages on emkay.ai, in Emkay's 12 languages.
To add something: put the file in its folder and add a line to `VIDEOS` or `MUSIC` in `index.html`
(and, for a video, its title and text in `texts.js`).

Keep files under 100 MB (GitHub's limit); the promo films are encoded with
`ffmpeg -c:v libx264 -crf 27 -tune stillimage -c:a aac -b:a 128k -movflags +faststart`.

## About the music

Emkay's own songs (Hey Emkay, Emkay's Swing, Emkay's Tango, Emkay Rock, Offline Island, Goodnight from Emkay)
were written for [ovos-skill-karaoke](https://github.com/emkay-voice/ovos-skill-karaoke). Daisy Bell (1892),
Jingle Bells (1857) and Jerusalem (Blake and Parry, 1916, a nod to Mycroft's singing skill) are in the public domain.
The singing is Emkay's own Piper voice tuned to the melody, played with
[ovos-phal-plugin-midi](https://github.com/emkay-voice/ovos-phal-plugin-midi); the jams are
[ovos-skill-jamband](https://github.com/emkay-voice/ovos-skill-jamband).

## About the tour

`demos/emkay-tour.mp4` is a real Emkay in a browser, recorded while a script typed in its terminal. Emkay speaks
with its own voice. The narrator is [Kokoro](https://github.com/hexgrad/kokoro) (`af_heart`, Apache-2.0). The film on
the space channel is NASA's *The Last Mission to Hubble* (2008).

## About the Emkay Code film

`demos/emkay-code.mp4` follows a real bug in OpenVoiceOS' padatious, and its fix
([OpenVoiceOS/ovos-padatious-pipeline-plugin#226](https://github.com/OpenVoiceOS/ovos-padatious-pipeline-plugin/pull/226)).
A script moved the mouse and typed. The install and the GitHub sign-in are on vscode.dev. The rest is VS Code for the Web on my own machine, with
Emkay Code 0.14.0 before it was out, and the address bar is drawn. The narrator is Kokoro (`af_heart`), as in the tour.

## Questions and ideas

Ask, share an idea or show what you made in [Emkay's discussions](https://github.com/orgs/emkay-voice/discussions) – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/media/issues).

## License

The code (`index.html`, `texts.js`, `promo/build/`, `demos/tools/`, `shorts/build/`) is Apache-2.0, like the rest of emkay-voice.
The videos and recordings are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): use them freely, and
credit "Emkay – emkay.ai". The screenshots in the videos show emkay.ai and Emkay itself; the face is based on
[ovos-visage](https://github.com/OscillateLabsLLC/ovos-visage) (Apache-2.0).
