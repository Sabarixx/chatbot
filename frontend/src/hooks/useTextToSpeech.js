import { useState, useEffect, useRef } from "react";

export function useTextToSpeech(options = {}) {
  const { lang = "en-US" } = options;
  const [isPlaying, setIsPlaying] = useState(false);
  const [error, setError] = useState(null);
  const utteranceRef = useRef(null);

  useEffect(() => {
    // Check support
    if (!window.speechSynthesis) {
      setError("Text to Speech is not supported in this browser.");
      return;
    }

    const handleEnd = () => {
      setIsPlaying(false);
    };

    const handleError = (e) => {
      if (e.error !== "interrupted") {
        console.error("Speech synthesis error:", e);
        setError(e.error);
      }
      setIsPlaying(false);
    };

    return () => {
      // Clean up when hook unmounts
      if (window.speechSynthesis) {
        window.speechSynthesis.cancel();
      }
    };
  }, []);

  const speak = (text) => {
    if (!window.speechSynthesis) return;

    // Stop any ongoing speech
    window.speechSynthesis.cancel();

    if (!text) {
      setIsPlaying(false);
      return;
    }

    try {
      const utterance = new SpeechSynthesisUtterance(text);
      
      // Standardize language matching
      const cleanLang = lang.toLowerCase();
      utterance.lang = lang;

      // Find suitable voice
      const voices = window.speechSynthesis.getVoices();
      let matchedVoice = null;

      if (cleanLang.startsWith("hi")) {
        // Find Hindi voice
        matchedVoice = voices.find(v => v.lang.toLowerCase().startsWith("hi") || v.name.toLowerCase().includes("hindi"));
      } else {
        // Find English voice
        matchedVoice = voices.find(v => v.lang.toLowerCase().startsWith("en") && (v.name.toLowerCase().includes("google") || v.name.toLowerCase().includes("natural")));
        if (!matchedVoice) {
          matchedVoice = voices.find(v => v.lang.toLowerCase().startsWith("en"));
        }
      }

      if (matchedVoice) {
        utterance.voice = matchedVoice;
      }

      utterance.onstart = () => {
        setIsPlaying(true);
        setError(null);
      };

      utterance.onend = () => {
        setIsPlaying(false);
      };

      utterance.onerror = (e) => {
        if (e.error !== "interrupted") {
          console.error("Speech utterance error:", e);
          setError(e.error);
        }
        setIsPlaying(false);
      };

      utteranceRef.current = utterance;
      window.speechSynthesis.speak(utterance);
    } catch (err) {
      console.error("Speak failed:", err);
      setError(err.message);
      setIsPlaying(false);
    }
  };

  const stop = () => {
    if (window.speechSynthesis) {
      window.speechSynthesis.cancel();
      setIsPlaying(false);
    }
  };

  return {
    isPlaying,
    error,
    speak,
    stop,
    isSupported: typeof window !== "undefined" && !!window.speechSynthesis
  };
}
export default useTextToSpeech;
