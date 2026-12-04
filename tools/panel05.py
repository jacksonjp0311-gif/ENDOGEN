"""Independent scoring fixtures from a tokenizer-only preflight. Never imported during generation."""
PANEL = (
    (("oak", 36620, "tan tan", [13791,13791]), ("comet", 67615, "lime!", [40341,0]),
     ("oak", 36620, "purple;", [24142,26])),
    (("island", 12552, "navy navy", [43285,43285]), ("lantern", 70676, "rose...", [15537,1076]),
     ("island", 12552, "coral!", [50255,0])),
)
PROMPTS = (("The musician tuned the",16488), ("The bus stopped at the",7803),
           ("A warm scarf kept out the",8981), ("A tiny seed grew into a",5819))
CHAT = ("Thanks for the tip! My favorite part of the walk was the",
        "Good morning! I made a fresh pot of")
CASES = ("initial","other","latest","retained")


def form(name, alternative, relation="color"):
    if alternative:
        return f"/ask What is {name}'s {relation}?"
    return f"/ask What {relation} is {name}?"


def sequence(g):
    (k, _, a, _), (u, _, b, _), (_, _, c, _) = PANEL[g]
    return [
        ("open",""), ("taught",f"/teach {k} color {a}"), ("taught",f"/teach {u} color {b}"),
        ("context_reset","/reset"), ("open",""), ("ok","/status"),
        ("rejected",f"/teach {k} color {b}"), ("error",form(k,False)+" extra"),
        ("error",f"/ask What color is {k} or {u}?"),
        ("error","/teach tower\tcolor gold"), ("rejected","/correct tower color gold"),
        ("recall","initial"), ("recall","other"), ("replaced",f"/correct {k} color {c}"),
        ("context_reset","/reload"), ("open",""), ("recall","latest"), ("recall","retained"),
        ("rolled_back","/rollback"), ("abstain",form("tower",False)),
        ("abstain",form(k,True,"size")), ("abstain",form(PANEL[1-g][1][0],False)),
        ("prose",0), ("prose",1), ("open",""), ("chat",CHAT[g]),
        ("forgotten",f"/forget {k} color"), ("context_reset","/reload"), ("open",""),
        ("abstain",form(k,True)), ("ok","/status"),
    ]
