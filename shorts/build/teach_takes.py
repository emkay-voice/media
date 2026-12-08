PKGS = ["ovos-skill-math-teacher", "ovos-skill-reading-teacher", "ovos-skill-language-teacher",
        "ovos-skill-code-teacher", "ovos-skill-copyright-teacher", "git+https://github.com/emkay-voice/ovos-skill-religion-teacher",
        "ovos-skill-rights-teacher", "ovos-skill-brain-teacher", "ovos-skill-ai-teacher"]
D = 50
TAKES = {
"da-DK": {
  "hw":   [["wait", 1], ["say", "hvordan regner man 47 plus 38", 40, "full"], ["say", "stop", 3]],
  "frac": [["wait", 1], ["say", "vis mig eksempler på brøker som figurer", 30, "full"], ["say", "stop", 3]],
  "clock":[["wait", 1], ["say", "vis mig eksempler på aflæse klokken", 30, "full"], ["say", "stop", 3]],
  "read": [["wait", 1], ["say", "kør en læsedemo", D, "full"], ["say", "stop", 3]],
  "lang": [["wait", 1], ["say", "lær mig engelsk", 40, "full"], ["say", "stop", 3]],
  "code": [["wait", 1], ["say", "kør programmeringslærerens demo", D, "full"], ["say", "stop", 3]],
  "copy": [["wait", 1], ["say", "kør en demo af ophavsretslæreren", D, "full"], ["say", "stop", 3]],
  "rel":  [["wait", 1], ["say", "kør en demo af religionslæreren", D, "full"], ["say", "stop", 3]],
  "rights":[["wait", 1], ["say", "kør en demo af rettighedslæreren", D, "full"], ["say", "stop", 3]],
  "brain":[["wait", 1], ["say", "kør en demo af hjernelæreren", D, "full"], ["say", "stop", 3]],
  "ai":   [["wait", 1], ["say", "kør en demo af ai læreren", D, "full"], ["say", "stop", 3]],
  "panel":[["wait", 1], ["tap", "#menu-button"], ["wait", 1.5], ["tap", "#menu-panel"], ["wait", 6],
           ["pnav", "/math-teacher", 5], ["pscroll", 600, 3], ["wait", 2]],
},
"en-US": {
  "hw":   [["wait", 1], ["say", "how do you work out 47 plus 38", 40, "full"], ["say", "stop", 3]],
  "frac": [["wait", 1], ["say", "run the math demo for fraction shapes", 30, "full"], ["say", "stop", 3]],
  "clock":[["wait", 1], ["say", "run the math demo for telling the time", 30, "full"], ["say", "stop", 3]],
  "read": [["wait", 1], ["say", "run the reading demo", D, "full"], ["say", "stop", 3]],
  "lang": [["wait", 1], ["say", "teach me danish", 40, "full"], ["say", "stop", 3]],
  "code": [["wait", 1], ["say", "run the code teacher demo", D, "full"], ["say", "stop", 3]],
  "copy": [["wait", 1], ["say", "show me all the copyright examples", D, "full"], ["say", "stop", 3]],
  "rel":  [["wait", 1], ["say", "run a demo of the religion teacher", D, "full"], ["say", "stop", 3]],
  "rights":[["wait", 1], ["say", "run the rights teacher demo", D, "full"], ["say", "stop", 3]],
  "brain":[["wait", 1], ["say", "run a demo of the brain teacher", D, "full"], ["say", "stop", 3]],
  "ai":   [["wait", 1], ["say", "run a demo of the ai teacher", D, "full"], ["say", "stop", 3]],
  "panel":[["wait", 1], ["tap", "#menu-button"], ["wait", 1.5], ["tap", "#menu-panel"], ["wait", 6],
           ["pnav", "/math-teacher", 5], ["pscroll", 600, 3], ["wait", 2]],
},
}
REDO = {
"da-DK": {
  "hw":   [["wait", 1], ["say", "hvordan regner man 47 plus 38", 12], ["say", "vis mig hvordan", 40, "full"], ["say", "stop", 3]],
  "lang": [["wait", 1], ["say", "lær mig engelsk", 8], ["say", "sofie", 12], ["say", "ja", 30, "full"], ["say", "stop", 3]],
  "rel":  [["wait", 1], ["say", "vis mig alle eksempler fra religionslæreren", 70, "full"], ["say", "stop", 3]],
  "rights":[["wait", 1], ["say", "vis mig alle eksempler fra rettighedslæreren", 150, "full"], ["say", "stop", 3]],
  "math": [["wait", 1], ["say", "gennemgå alle matematikemner", 560, "full"], ["say", "stop", 3]],
},
"en-US": {
  "hw":   [["wait", 1], ["say", "how do you work out 47 plus 38", 12], ["say", "show me how", 40, "full"], ["say", "stop", 3]],
  "lang": [["wait", 1], ["say", "teach me danish", 8], ["say", "sophie", 12], ["say", "yes", 30, "full"], ["say", "stop", 3]],
  "rel":  [["wait", 1], ["say", "show me all the examples from the religion teacher", 70, "full"], ["say", "stop", 3]],
  "rights":[["wait", 1], ["say", "show me all the examples from the rights teacher", 150, "full"], ["say", "stop", 3]],
  "math": [["wait", 1], ["say", "run the math demo", 560, "full"], ["say", "stop", 3]],
},
}
REDO2 = {
"da-DK": {
  "lang": [["wait", 1], ["say", "lær mig engelsk", 8], ["say", "sofie", 10], ["say", "tredje klasse", 12], ["say", "ja", 30, "full"], ["say", "stop", 3]],
  "rel":  [["wait", 1], ["say", "kør en demo af religionslæreren", 70, "full"], ["say", "stop", 3]],
},
}
EN = {"en-US": {
  "hw":   [["wait", 1], ["say", "how do you work out 47 plus 38", 12], ["say", "show me how", 40, "full"], ["say", "stop", 3]],
  "read": [["wait", 1], ["say", "run the reading demo", 55, "full"], ["say", "stop", 3]],
  "lang": [["wait", 1], ["say", "teach me danish", 8], ["say", "sophie", 10], ["say", "third grade", 12], ["say", "yes", 32, "full"], ["say", "stop", 3]],
  "code": [["wait", 1], ["say", "run the code teacher demo", 50, "full"], ["say", "stop", 3]],
  "copy": [["wait", 1], ["say", "show me all the copyright examples", 50, "full"], ["say", "stop", 3]],
  "rel":  [["wait", 1], ["say", "run a demo of the religion teacher", 40, "full"], ["say", "stop", 3]],
  "rights":[["wait", 1], ["say", "run the rights teacher demo", 140, "full"], ["say", "stop", 3]],
  "brain":[["wait", 1], ["say", "run a demo of the brain teacher", 40, "full"], ["say", "stop", 3]],
  "ai":   [["wait", 1], ["say", "run a demo of the ai teacher", 55, "full"], ["say", "stop", 3]],
  "panel":[["wait", 1], ["tap", "#menu-button"], ["wait", 1.5], ["tap", "#menu-panel"], ["wait", 6],
           ["pnav", "/math-teacher", 5], ["pscroll", 600, 3], ["wait", 2]],
  "math": [["wait", 1], ["say", "run the math demo", 400, "full"], ["say", "stop", 3]],
}}
EN2 = {"en-US": {
  "lang": [["wait", 1], ["say", "i want to learn danish", 8], ["say", "sophie", 10], ["say", "third grade", 12], ["say", "yes", 32, "full"], ["say", "stop", 3]],
}}
EN3 = {"en-US": {
  "math": [["wait", 1], ["say", "run the math demo", 415, "full"], ["say", "stop", 3]],
}}
