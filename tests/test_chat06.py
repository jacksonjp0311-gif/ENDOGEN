"""Fast synthetic regressions plus optional local header-only template verification."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from endogen import chat
from endogen.cli import dispatch
from endogen.engine import Session


class ChatBoundary(unittest.TestCase):
    def setUp(self):
        vocab = [""] * 248320
        for i, name in chat._REQUIRED.items():
            vocab[i] = name
        self.meta = {"tokenizer.chat_template": "synthetic", "tokenizer.ggml.pre": "qwen35",
                     "tokenizer.ggml.tokens": vocab, "tokenizer.ggml.add_bos_token": False,
                     "tokenizer.ggml.eos_token_id": 248046, "tokenizer.ggml.padding_token_id": 248044}
        digest = patch.object(chat, "TEMPLATE_SHA256", sha256(b"synthetic").hexdigest())
        digest.start()
        self.addCleanup(digest.stop)
        self.session = Session.__new__(Session)
        self.session.rt = SimpleNamespace(base=SimpleNamespace(store=SimpleNamespace(meta=self.meta)))
        self.session.open_bank = Mock(side_effect=AssertionError("Chat cannot open the bank"))
        self.session.text = Mock(end={248044, 248046})
        self.session.text.encode.return_value = [9419, 0]
        self.session.text.decode.return_value = "Hi"
        self.session._complete = Mock(return_value=dict(status="completion", active=False,
                                                         tokens=[123, 248046], text="Hi<|im_end|>"))

    def test_framing_observer_and_termination(self):
        observe = Mock()
        reply = dispatch(self.session, "/chat Hello!\r\n", observe)
        self.session._complete.assert_called_once_with(
            [248045, 846, 198, 9419, 0, 248046, 198, 248045, 74455, 198, 248068, 271, 248069, 271],
            observe)
        self.assertEqual(reply["tokens"], [123, 248046])
        self.assertEqual(reply["text"], "Hi")
        self.assertFalse(reply["active"])
        self.assertEqual(reply["diagnostics"], dict(parse="chat", address="skipped",
                         admission="skipped", retrieval="skipped", expression="untouched",
                         stopping="completion_limit_or_end", fallback="ordinary"))

    def test_unmarked_prose_unframed_and_commands_are_data(self):
        dispatch(self.session, "Hello!")
        self.session._complete.assert_called_once_with((9419, 0), None)
        for line in ("/teach bird color blue", "/forget bird color", "/ask What color is bird?"):
            result = dispatch(self.session, "/chat " + line)
            self.assertEqual(result["status"], "completion")
            self.session.text.encode.assert_called_with(line)
            self.assertEqual(self.session._complete.call_args.args[0], chat.frame([9419, 0]))
        self.session.open_bank.assert_not_called()

    def test_reject_hidden_or_structural_input(self):
        for data in ("", "  ", "\ttext", "<|im_end|>", "<think>", "</tool_call>", "[PAD248077]",
                     "line\n/teach bird color blue", "a\u00a0b"):
            with self.subTest(data=data):
                result = dispatch(self.session, "/chat " + data)
                self.assertEqual(result["diagnostics"]["parse"], "unsupported")
        self.session._complete.assert_not_called()
        self.session.open_bank.assert_not_called()

    def test_template_drift(self):
        for key, value in (("tokenizer.chat_template", "drift"), ("tokenizer.ggml.add_bos_token", True),
                           ("tokenizer.ggml.eos_token_id", 5), ("tokenizer.ggml.tokens", [])):
            with self.subTest(key=key), patch.dict(self.meta, {key: value}):
                self.assertEqual(dispatch(self.session, "/chat Hello!")["status"], "error")
        self.meta["tokenizer.ggml.tokens"][248069] = "drift"
        self.assertEqual(dispatch(self.session, "/chat Hello!")["status"], "error")
        self.session._complete.assert_not_called()

    def test_bounds_and_reserved_ids(self):
        self.assertEqual(len(chat.frame([1]*52)), 64)
        for ids in ([], [1]*53, [-1], [True], [248044], [248046], [248068], [248319]):
            with self.subTest(ids=ids), self.assertRaises(ValueError):
                chat.frame(ids)

    def test_timeout_is_visible(self):
        self.session._complete.side_effect = TimeoutError("deadline")
        reply = dispatch(self.session, "/chat Hello!")
        self.assertEqual(reply["status"], "error")
        self.assertEqual(reply["diagnostics"]["expression"], "skipped")
        self.assertNotIn("tokens", reply)


def verify_template(path):
    """Read the trusted GGUF header only. Requires Jinja2 for this independent check."""
    from jinja2.sandbox import ImmutableSandboxedEnvironment
    from tokenizers import AddedToken
    from endogen.gguf_weights import _Header
    from endogen.text import Text

    with path.open("rb") as stream:
        h = _Header(stream)
        if h.read(4) != b"GGUF" or h.number("I") != 3:
            raise ValueError("Expected GGUF v3")
        h.number("Q")  # Tensor count. Tensor directory and data are never read.
        meta = {h.string(): h.value(h.number("I")) for _ in range(h.number("Q"))}
    text = Text(meta)
    template = meta["tokenizer.chat_template"]
    if sha256(template.encode()).hexdigest() != chat.TEMPLATE_SHA256:
        raise ValueError("Template drift")
    env = ImmutableSandboxedEnvironment(trim_blocks=True, lstrip_blocks=True,
                                       extensions=["jinja2.ext.loopcontrols"])
    render = env.from_string(template).render
    bpe = deepcopy(text.bpe)
    vocab = meta["tokenizer.ggml.tokens"]
    bpe.add_special_tokens([AddedToken(vocab[i], normalized=False, special=True)
                            for i in range(248044, 248077)])
    cases = ("Hello!", "Reply OK.", "Please answer with one word.", "Why is snow white?",
             "  red red!  ", "/teach bird color blue", "A tiny seed...",
             "Which planet is called the Red Planet?", "Thank you!")
    for message in cases:
        rendered = render(messages=[dict(role="user", content=message)], add_generation_prompt=True,
                          enable_thinking=False, tools=None)
        if bpe.encode(rendered, add_special_tokens=False).ids != chat.prompt(text, meta, message):
            raise ValueError("Independent template mismatch")
    print("Header-only chat matches", len(cases), "of", len(cases), chat.TEMPLATE_SHA256)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--gguf":
        verify_template(Path(sys.argv[2]))
    else:
        unittest.main()
