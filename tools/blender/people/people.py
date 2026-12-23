"""Every person as a recipe of body and face targets. male 0-1, age .5 = 25 years, .69 = 50, .85 = 70."""
PEOPLE = {
    "crew": dict(male=.42, age=.60, muscle=.55, weight=.50, race=(.25, .25, .50),
                 face={"head-oval": .3, "cheek-bones-incr": .2, "eye-bag-incr": .35, "eye-scale-decr": .10, "nose-width1-incr": .1},
                 unit={"eye-#-closure": .13, "mouth-corner-puller": .10, "eyebrows-#-inner-up": .12}),
}
