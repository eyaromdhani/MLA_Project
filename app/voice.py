"""Voice of Rosa: the browser reads the answer aloud (free, no Gemini request).

A voice installed on the computer is used first. If there is none for the language, the browser can use an online voice."""
import re

import streamlit as st

HTML = '<button id="play" type="button"></button>'

CSS = """
button {
  border: 1px solid var(--st-border-color); border-radius: 999px; padding: 4px 14px; cursor: pointer;
  background: #ffffff; color: var(--st-text-color); font-family: var(--st-font); font-size: 0.85rem;
}
button:hover, button.on { border-color: var(--st-primary-color); color: var(--st-primary-color); }
button:focus-visible { outline: 2px solid var(--st-primary-color); outline-offset: 2px; }
"""

JS = """
const synth = window.speechSynthesis
const FAVORITES = ["julie", "hortense", "denise", "zira", "jenny", "aria", "samantha", "amelie", "google"]

function pickVoice(lang) {
  const voices = synth.getVoices().filter(v => v.lang.toLowerCase().startsWith(lang))
  const rank = v => {
    const i = FAVORITES.findIndex(name => v.name.toLowerCase().includes(name))
    return (v.localService ? 0 : 100) + (i < 0 ? 50 : i)
  }
  return voices.sort((a, b) => rank(a) - rank(b))[0] || null
}

export default function (component) {
  const { data, parentElement } = component
  const button = parentElement.querySelector("#play")
  if (!button) return
  const shared = (window.rosaVoice ??= { id: null, turn: 0, done: new Set() })

  if (!synth) { button.textContent = "Voice not available in this browser"; button.disabled = true; return }

  const draw = () => {
    const on = shared.id === data.id
    button.textContent = on ? "\\u25A0 Stop" : "\\u25B6 Listen"
    button.classList.toggle("on", on)
  }
  const stop = () => { shared.turn++; shared.id = null; synth.cancel(); shared.draw?.(); draw() }

  const speak = () => {
    stop()
    const turn = shared.turn
    shared.id = data.id
    shared.draw = draw
    shared.stop = stop
    draw()
    const voice = pickVoice(data.lang)
    const end = () => { if (shared.turn === turn) { shared.id = null; draw() } }
    data.sentences.forEach((text, i) => {
      const part = new SpeechSynthesisUtterance(text)
      part.lang = data.lang === "fr" ? "fr-FR" : "en-US"
      if (voice) part.voice = voice
      if (i === data.sentences.length - 1) part.onend = end
      part.onerror = end
      synth.speak(part)
    })
  }

  // Rosa stops talking when the microphone is used, otherwise it would record her voice
  if (!shared.listening) {
    shared.listening = true
    document.addEventListener("click", event => {
      if (event.target.closest?.('[aria-label="Start recording"]')) shared.stop?.()
    }, true)
  }

  button.onclick = () => (shared.id === data.id ? stop() : speak())
  draw()

  // A new answer is read once, only when the voice is on
  const isNew = !shared.done.has(data.id)
  shared.done.add(data.id)
  if (data.auto && isNew) {
    if (synth.getVoices().length) speak()
    else {
      let started = false
      const start = () => { if (!started) { started = true; speak() } }
      synth.addEventListener("voiceschanged", start, { once: true })
      setTimeout(start, 1000)
    }
  }
  if (data.mute && shared.id === data.id) stop()

  return () => { if (shared.id === data.id) stop() }
}
"""

_player = st.components.v2.component("rosa_voice", html=HTML, css=CSS, js=JS)
FRENCH = set("le la les un une des du et est sont dans pour que qui ce cette avec sur pas plus nous vous je il elle au aux".split())
ENGLISH = set("the a an and is are in for that which this with on not more we you i it she he to of by".split())


def language(text):
    words = re.findall(r"[a-zà-ÿ]+", text.lower())
    return "fr" if sum(w in FRENCH for w in words) >= sum(w in ENGLISH for w in words) else "en"


def spoken(text, lang):
    """Removes the Markdown signs and cuts the text into sentences, so that long answers are read to the end."""
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"^\s*(#+|[-*•]|\d+\.)\s+", "", text, flags=re.M)
    text = re.sub(r"[*`#]+", "", text)
    text = re.sub(r"[_|]+", " ", text)
    if lang == "fr":
        text = re.sub(r"(?<=\d)\.(?=\d)", ",", text)
        text = re.sub(r"\bANN\b", "réseau de neurones", text)
    text = re.sub(r"\bBI-RADS\b", "bi rads", text)
    parts = re.split(r"(?<=[.!?:;])\s+|\n+", text)
    return [re.sub(r"\s+", " ", p).strip() for p in parts if re.search(r"\w", p)]


def player(text, message_id, auto, mute):
    lang = language(text)
    _player(key=f"voice_{message_id}", height="content",
            data={"id": message_id, "sentences": spoken(text, lang), "lang": lang, "auto": auto, "mute": mute})
