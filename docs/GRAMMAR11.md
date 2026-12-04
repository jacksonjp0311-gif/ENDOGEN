# How to control ENDOGEN

Use a private test stream with made-up facts. Each turn starts with an empty model context. Name one complete binding every time. There is no transcript, pending edit, multi-step dialogue plan or background learning.

## Inspect a request first

Run `python -m endogen.preview` from the checkout or `endogen-preview` after installation. The preview uses only the Python standard library. It echoes synthetic inputs as canonical commands. Add `--json` for one record per line.

```text
/scope on
Remember that the venue of project stone is school.
I'm sending invitations for project stone. Which venue should I list?
Name a wedding venue. One word.
Which venue should I list?
/quit
```

Expect a change request for `/teach stone venue school`, a contextual query for `/query stone venue`, a chat bypass and a request for clarification. Only the scope switch is simulated. Even a valid change preview saves nothing. The live session separately checks message restrictions, tokenizer, capacity, presence, data integrity and every ordinal. A preview cannot predict whether the bank has a value or Qwen will express it correctly.

## Choose a mode

| Input | Memory boundary |
|---|---|
| `/scope`, `/scope on`, `/scope off` | Inspect or change this session's opt-in. Startup defaults to off. Reset retains the mode. Restart clears it. |
| Ordinary text with scope off | Raw completion. A sentence that looks like a teaching directive has no effect on memory. |
| Ordinary text with scope on | Match the grammar below. Recognized ambiguity asks for clarification. Ordinary unrelated text goes to single-turn chat. |
| `/chat TEXT` or `/complete TEXT` | Explicit bypass in either mode. Use `/chat` to ask about a general fact even when subject names overlap. |
| Explicit commands | Always available. Scope off does **not** disable explicit writes. |

Use printable ASCII on one line. Chat accepts 1–52 message tokens, at most 512 characters, without angle brackets or `[PAD`. Use `--tokens` from 1 to 16 for ordinary generation. A length stop can leave a partial response. Memory values have their own structural stop.

## Conversation with scope on

A subject is `my favorite FIELD` or `the FIELD of project NAME`. Personal preferences use key `favorite`. Project names cannot be `favorite`. The conversational parser lowercases names and fields. The live model requires each field and key to be alphabetic and a single unreserved token with leading space. Both addresses and values are tokenizer dependent.

| Intent | Supported forms and examples |
|---|---|
| Create | `Remember that SUBJECT is VALUE.` A duplicate is rejected even if the value differs. |
| Change | `Update SUBJECT to VALUE.` or `Correct SUBJECT to VALUE.` The binding must exist. |
| Delete | `Forget SUBJECT.` Removes the binding and the stream's undo snapshot. |
| Direct preference | `What is my favorite meal?`, `Which meal do I prefer?`, `What meal do I like best?`, `Which meal do I usually pick?`, `Remind me of my favorite meal.` |
| Direct project | `What is the venue of project stone?`, `What color did I save for project cloud?`, `Where is the meeting for project stone?`, `Tell me the contact for project sun.` |
| Use a preference | `Suggest a tea I would like.`, `Recommend a movie I might enjoy.`, `Which book would suit me?`, `I am ordering a meal. What would you recommend for me?` |
| Use a project detail | `Where should we meet for project stone?`, `Who should I contact for project sun?`, `When should we meet for project sun?`, `What color should I use for project cloud?`, `I need a title for project stone. What should I use?` |

Suggestion fields are snack, drink, meal, dessert, book, movie, song, color, game, fruit and tea. Ordering is limited to dessert, snack, meal, drink, tea or fruit. The project “I need” form accepts color, venue, title or theme. See the exact phrase sets in [scope](../endogen/scope08.py), [context](../endogen/context09.py), [intent](../endogen/intent10.py) and [uncertain changes](../endogen/intent11.py).

Use 1–4 value tokens including punctuation. Conversational values permit alphanumeric words separated by spaces or hyphens and an optional final `!`, `;` or `...`. One period can end the directive. Some words and marker tokens are reserved. Give one definite value. Clarification does not arm a pending action. The uncertainty filter recognizes a finite list of phrases and may miss other hedges or reject a literal name. Use slash commands for literal test data. Answers describe user assertions and can be false.

## Explicit alternatives

- Create with `/teach KEY FIELD VALUE`. Change with `/replace KEY FIELD VALUE`, `/correct KEY FIELD VALUE` or `/revise KEY FIELD = VALUE`. Slash commands take literal values.
- Read with `/query KEY FIELD` or one of the [six marked question forms](../README.md#run-locally). Capitalization matters for marked questions.
- Use `/forget KEY FIELD` for logical deletion and `/rollback` for one retained predecessor. Read the [recovery procedure](STATE11.md) first. Numerical representations provide no encryption. Logical deletion cannot guarantee secure erasure.
- Use `/status` to see occupancy, `/reset` or `/reload` to reopen the stream, and `/help` or `/quit` for help or exit. Batch runs signal a rejected or ambiguous request with nonzero exit status.
