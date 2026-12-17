"""caser - convert text between letter-case styles."""
import json
import os
import re
import tkinter as tk
from tkinter import ttk

NAME = "caser"


def config_dir():
    if os.name == "nt":
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
    else:
        base = os.path.join(os.path.expanduser("~"), ".config")
    path = os.path.join(base, NAME)
    os.makedirs(path, exist_ok=True)
    return path


def split_words(text):
    """Split text into words, breaking on spaces, punctuation, _, - and camelCase humps."""
    text = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", text)
    return re.findall(r"[^\W_]+", text, flags=re.UNICODE)


def to_upper(t):
    return t.upper()


def to_lower(t):
    return t.lower()


SMALL = {"a", "an", "and", "as", "at", "but", "by", "for", "in", "nor", "of", "on", "or", "the", "to", "up"}


def to_title(t):
    words = t.lower().split(" ")
    out = []
    first = True
    for w in words:
        if w and (first or w not in SMALL):
            w = w[0].upper() + w[1:]
        if w:
            first = False
        out.append(w)
    return " ".join(out)


def to_sentence(t):
    t = t.lower()
    return re.sub(r"(^\s*|[.!?]\s+)([a-z])", lambda m: m.group(1) + m.group(2).upper(), t)


def to_camel(t):
    w = [x.lower() for x in split_words(t)]
    return (w[0] + "".join(x.capitalize() for x in w[1:])) if w else ""


def to_snake(t):
    return "_".join(x.lower() for x in split_words(t))


def to_kebab(t):
    return "-".join(x.lower() for x in split_words(t))


STYLES = [
    ("UPPER CASE", to_upper),
    ("lower case", to_lower),
    ("Title Case", to_title),
    ("Sentence case", to_sentence),
    ("camelCase", to_camel),
    ("snake_case", to_snake),
    ("kebab-case", to_kebab),
]


class CaserApp:
    def __init__(self, root):
        self.root = root
        self.path = os.path.join(config_dir(), "state.json")
        self.state = self.load()
        root.title("caser")
        root.minsize(560, 420)
        self.style = tk.StringVar(value=self.state.get("style", STYLES[0][0]))
        self.live = tk.BooleanVar(value=self.state.get("live", True))
        self.status = tk.StringVar(value="Type or paste text, pick a style.")
        self.build()
        self.bind_keys()
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.input.insert("1.0", self.state.get("text", ""))
        self.convert()

    def load(self):
        try:
            with open(self.path, encoding="utf-8") as f:
                data = json.load(f)
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError):
            return {}

    def save(self):
        data = {"style": self.style.get(), "live": self.live.get(),
                "text": self.input.get("1.0", "end-1c")[:20000]}
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(data, f)
        except OSError:
            pass

    def build(self):
        main = ttk.Frame(self.root, padding=10)
        main.pack(fill="both", expand=True)
        ttk.Label(main, text="Input").pack(anchor="w")
        self.input = tk.Text(main, height=7, wrap="word", undo=True)
        self.input.pack(fill="both", expand=True)
        self.input.bind("<<Modified>>", self.on_modified)
        bar = ttk.Frame(main)
        bar.pack(fill="x", pady=6)
        for i, (label, _) in enumerate(STYLES):
            ttk.Radiobutton(bar, text=label, value=label, variable=self.style,
                            command=self.convert).grid(row=i // 4, column=i % 4, sticky="w", padx=6)
        ttk.Label(main, text="Result").pack(anchor="w")
        self.output = tk.Text(main, height=7, wrap="word", state="disabled", background="#f4f4f4")
        self.output.pack(fill="both", expand=True)
        btns = ttk.Frame(main)
        btns.pack(fill="x", pady=6)
        ttk.Button(btns, text="Copy result", command=self.copy).pack(side="left")
        ttk.Button(btns, text="Paste input", command=self.paste).pack(side="left", padx=6)
        ttk.Button(btns, text="Use result as input", command=self.swap).pack(side="left")
        ttk.Button(btns, text="Clear", command=self.clear).pack(side="left", padx=6)
        ttk.Checkbutton(btns, text="Convert as I type", variable=self.live).pack(side="right")
        ttk.Label(main, textvariable=self.status, foreground="#555").pack(anchor="w")

    def bind_keys(self):
        r = self.root
        r.bind("<Control-Return>", lambda e: self.convert())
        r.bind("<Control-Shift-C>", lambda e: self.copy())
        r.bind("<Control-Shift-X>", lambda e: self.clear())
        r.bind("<Control-l>", lambda e: self.clear())
        r.bind("<Control-u>", lambda e: self.swap())
        r.bind("<Control-q>", lambda e: self.close())
        for i, (label, _) in enumerate(STYLES, start=1):
            r.bind("<Alt-Key-%d>" % i, lambda e, l=label: self.pick(l))

    def pick(self, label):
        self.style.set(label)
        self.convert()

    def on_modified(self, _event=None):
        if self.input.edit_modified():
            self.input.edit_modified(False)
            if self.live.get():
                self.convert()

    def convert(self):
        text = self.input.get("1.0", "end-1c")
        func = dict(STYLES).get(self.style.get(), to_upper)
        try:
            result = func(text)
        except Exception as exc:  # keep the UI alive on any odd input
            result = ""
            self.status.set("Could not convert: %s" % exc)
            return
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", result)
        self.output.configure(state="disabled")
        self.status.set("%d characters, %d words" % (len(text), len(text.split())))

    def result_text(self):
        return self.output.get("1.0", "end-1c")

    def copy(self):
        text = self.result_text()
        if not text:
            self.status.set("Nothing to copy yet.")
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.status.set("Copied %d characters to the clipboard." % len(text))

    def paste(self):
        try:
            clip = self.root.clipboard_get()
        except tk.TclError:
            self.status.set("Clipboard is empty.")
            return
        self.input.delete("1.0", "end")
        self.input.insert("1.0", clip)
        self.convert()

    def swap(self):
        text = self.result_text()
        if text:
            self.input.delete("1.0", "end")
            self.input.insert("1.0", text)
            self.convert()

    def clear(self):
        self.input.delete("1.0", "end")
        self.convert()
        self.input.focus_set()

    def close(self):
        self.save()
        self.root.destroy()


def main(_autoclose_ms=None):
    root = tk.Tk()
    CaserApp(root)
    if _autoclose_ms:
        root.after(_autoclose_ms, root.destroy)
    root.mainloop()


if __name__ == "__main__":
    main()
