/* Verb Conjugator — pronunciation via the browser's built-in speech
   synthesis. Honestly labelled everywhere as the device voice ("voz del
   dispositivo" / "voix de l'appareil" / "voz do dispositivo"): there is no
   recorded audio and no server. If the device has no matching voice, the
   utterance is still attempted with the language tag and the browser
   decides what to do — failures are never hidden behind fake audio. */
(function () {
  "use strict";

  /* First installed voice whose language tag starts with the wanted code
     ("es" matches "es-ES", "es-MX", ...). Null when none matches. */
  function pickVoice(voices, lang) {
    if (!voices || !lang) return null;
    var want = String(lang).toLowerCase();
    for (var i = 0; i < voices.length; i++) {
      var vl = (voices[i].lang || "").toLowerCase();
      if (vl === want || vl.indexOf(want + "-") === 0) return voices[i];
    }
    return null;
  }

  function speak(text, lang) {
    if (typeof window === "undefined" || !("speechSynthesis" in window)) return false;
    if (!text) return false;
    try {
      var u = new SpeechSynthesisUtterance(String(text));
      u.lang = lang || "en";
      var v = pickVoice(window.speechSynthesis.getVoices(), u.lang);
      if (v) u.voice = v;
      window.speechSynthesis.cancel();
      window.speechSynthesis.speak(u);
      return true;
    } catch (err) { return false; }
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = { pickVoice: pickVoice };
  }
  if (typeof document === "undefined") return;
  document.addEventListener("click", function (ev) {
    var t = ev.target;
    var b = t && t.closest ? t.closest("[data-speak]") : null;
    if (!b) return;
    speak(b.getAttribute("data-speak"),
          b.getAttribute("data-lang") || document.documentElement.lang || "en");
  });
})();
