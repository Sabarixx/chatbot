import React from "react";

export function VoiceInputButton({ lang = "en-US", onTranscript }) {
  const [isListening, setIsListening] = React.useState(false);
  const [isSupported, setIsSupported] = React.useState(true);
  const recognitionRef = React.useRef(null);

  React.useEffect(() => {
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SR) { setIsSupported(false); return; }

    const rec = new SR();
    rec.continuous = false;
    rec.interimResults = false;
    rec.lang = lang;

    rec.onstart = () => setIsListening(true);
    rec.onend = () => setIsListening(false);
    rec.onerror = () => setIsListening(false);
    rec.onresult = (e) => {
      const text = e.results[0][0].transcript;
      if (onTranscript && text) onTranscript(text);
    };

    recognitionRef.current = rec;
  }, [lang]);

  // Update lang dynamically
  React.useEffect(() => {
    if (recognitionRef.current) recognitionRef.current.lang = lang;
  }, [lang]);

  const toggle = () => {
    if (!recognitionRef.current) return;
    if (isListening) {
      recognitionRef.current.stop();
    } else {
      try {
        recognitionRef.current.start();
      } catch (_) { }
    }
  };

  return (
    <button
      type="button"
      id="voice-btn"
      className={`voice-btn${isListening ? " listening" : ""}`}
      onClick={toggle}
      disabled={!isSupported}
      title={
        !isSupported
          ? "Voice not supported in this browser"
          : isListening
            ? "Stop listening"
            : "Speak your question"
      }
    >
      {isListening ? (
        <div className="waveform" aria-label="Listening">
          <div className="wb" />
          <div className="wb" />
          <div className="wb" />
          <div className="wb" />
          <div className="wb" />
        </div>
      ) : (
        /* Microphone icon */
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" width="18" height="18" aria-hidden="true">
          <path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z" />
          <path d="M19 10a1 1 0 0 0-2 0 5 5 0 0 1-10 0 1 1 0 0 0-2 0 7 7 0 0 0 6 6.92V21a1 1 0 1 0 2 0v-4.08A7 7 0 0 0 19 10Z" />
        </svg>
      )}
    </button>
  );
}

export default VoiceInputButton;
