import { ChevronLeft, ChevronRight, Grid2X2 } from "lucide-react";
import { useEffect, useReducer, useRef, useState } from "react";
import {
  createDeckState,
  getCanonicalSlideHash,
  getSlideHash,
  getSlideIndexFromHash,
  reduceDeckState,
  slides,
} from "./deck-model.js";
import { SlideVisual } from "./SlideVisual.jsx";

const SWIPE_THRESHOLD = 48;

function useReducedMotion() {
  const [reduced, setReduced] = useState(() => window.matchMedia?.("(prefers-reduced-motion: reduce)").matches ?? false);

  useEffect(() => {
    const query = window.matchMedia?.("(prefers-reduced-motion: reduce)");
    if (!query) return undefined;
    const update = () => setReduced(query.matches);
    update();
    query.addEventListener("change", update);
    return () => query.removeEventListener("change", update);
  }, []);

  return reduced;
}

export function App() {
  const [state, dispatch] = useReducer(reduceDeckState, window.location.hash, createDeckState);
  const reducedMotion = useReducedMotion();
  const captureMode = new URLSearchParams(window.location.search).get("capture") === "1";
  const pointerStart = useRef(null);
  const overviewFirstItem = useRef(null);
  const overviewOpener = useRef(null);
  const wasOverviewOpen = useRef(false);
  const stageRef = useRef(null);

  useEffect(() => {
    const handleKeyDown = (event) => {
      if (event.key === "Escape") {
        dispatch({ type: "CLOSE_OVERVIEW" });
        return;
      }
      const target = event.target instanceof Element ? event.target : null;
      if (target?.closest('a[href], input, select, textarea, [contenteditable]:not([contenteditable="false"])')) return;
      if (target?.closest("button") && (event.key === " " || event.key === "Enter")) return;
      if (event.key.toLowerCase() === "o") {
        event.preventDefault();
        dispatch({ type: "TOGGLE_OVERVIEW" });
        return;
      }
      if (state.overviewOpen) return;
      const action = {
        ArrowRight: "NEXT",
        PageDown: "NEXT",
        " ": "NEXT",
        ArrowLeft: "PREVIOUS",
        PageUp: "PREVIOUS",
        Home: "HOME",
        End: "END",
      }[event.key];
      if (action) {
        event.preventDefault();
        dispatch({ type: action });
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [state.overviewOpen]);

  useEffect(() => {
    if (stageRef.current) stageRef.current.inert = state.overviewOpen;
  }, [state.overviewOpen]);

  useEffect(() => {
    if (state.overviewOpen) overviewFirstItem.current?.focus();
    if (!state.overviewOpen && wasOverviewOpen.current) overviewOpener.current?.focus();
    wasOverviewOpen.current = state.overviewOpen;
  }, [state.overviewOpen]);

  useEffect(() => {
    const onHashChange = () => {
      const canonicalHash = getCanonicalSlideHash(window.location.hash);
      if (window.location.hash !== canonicalHash) window.history.replaceState(window.history.state, "", canonicalHash);
      dispatch({ type: "SET_INDEX", index: getSlideIndexFromHash(canonicalHash) });
    };
    window.addEventListener("hashchange", onHashChange);
    return () => window.removeEventListener("hashchange", onHashChange);
  }, []);

  useEffect(() => {
    const hash = getSlideHash(state.currentIndex);
    if (window.location.hash !== hash) window.history.replaceState(window.history.state, "", hash);
  }, [state.currentIndex]);

  const onPointerDown = (event) => {
    pointerStart.current = event.clientX;
  };

  const onPointerUp = (event) => {
    if (pointerStart.current === null) return;
    const distance = event.clientX - pointerStart.current;
    pointerStart.current = null;
    if (Math.abs(distance) < SWIPE_THRESHOLD) return;
    dispatch({ type: distance < 0 ? "NEXT" : "PREVIOUS" });
  };

  const trapOverviewFocus = (event) => {
    if (event.key !== "Tab") return;
    const entries = [...event.currentTarget.querySelectorAll("button[data-slide-index]")];
    const first = entries[0];
    const last = entries.at(-1);
    if (event.shiftKey && document.activeElement === first) {
      event.preventDefault();
      last.focus();
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault();
      first.focus();
    }
  };

  return (
    <main className="deck" aria-label="MCP, Skills, and Subagents intro deck" data-deck-motion={reducedMotion ? "reduced" : "full"} data-capture-mode={captureMode ? "true" : "false"}>
      <div ref={stageRef} className="deck-stage" aria-hidden={state.overviewOpen ? "true" : undefined}>
        <output className="visually-hidden" aria-live="polite">Slide {state.currentIndex + 1} of {slides.length}</output>
        <progress className="deck-progress" aria-label="Slide progress" value={state.currentIndex + 1} max={slides.length} />

        <div className="slide-stack">
          {slides.map((slide, index) => (
            <section
              key={slide.id}
              id={slide.id}
              className={`slide slide--${index + 1} visual-${slide.visual}`}
              aria-roledescription="slide"
              aria-label={`Slide ${index + 1} of ${slides.length}`}
              data-slide-index={index + 1}
              data-slide-visual={slide.visual}
              data-slide-frame
              hidden={index !== state.currentIndex}
              onPointerDown={index === state.currentIndex ? onPointerDown : undefined}
              onPointerUp={index === state.currentIndex ? onPointerUp : undefined}
            >
              <div className="slide-copy" data-slide-copy>
                <span className="eyebrow">Agent Workshop · {String(index + 1).padStart(2, "0")}</span>
                <h1>{slide.title}</h1>
                <p className="slide-message">{slide.message}</p>
                {slide.chips.length > 0 && (
                  <ul className="concept-chips" aria-label="Key concepts">
                    {slide.chips.map((chip) => <li key={chip}>{chip}</li>)}
                  </ul>
                )}
                <p className="takeaway"><strong>Remember:</strong> {slide.takeaway}</p>
              </div>
              <SlideVisual visual={slide.visual} />
            </section>
          ))}
        </div>

        <div className="tap-zone tap-zone--previous" data-deck-tap-zone="previous" onClick={() => dispatch({ type: "PREVIOUS" })} aria-hidden="true" />
        <div className="tap-zone tap-zone--next" data-deck-tap-zone="next" onClick={() => dispatch({ type: "NEXT" })} aria-hidden="true" />

        <nav className="deck-controls" aria-label="Deck controls">
          <button type="button" aria-label="Previous slide" data-deck-action="previous" onClick={() => dispatch({ type: "PREVIOUS" })}>
            <ChevronLeft aria-hidden="true" size={18} /><span>Previous</span>
          </button>
          <button ref={overviewOpener} type="button" aria-label="Open overview" data-deck-action="overview" onClick={() => dispatch({ type: "OPEN_OVERVIEW" })}>
            <Grid2X2 aria-hidden="true" size={17} /><span>Overview</span>
          </button>
          <span className="slide-count" aria-hidden="true">{state.currentIndex + 1} / {slides.length}</span>
          <button type="button" aria-label="Next slide" data-deck-action="next" onClick={() => dispatch({ type: "NEXT" })}>
            <span>Next</span><ChevronRight aria-hidden="true" size={18} />
          </button>
        </nav>
      </div>

      {state.overviewOpen && (
        <div className="overview-backdrop" data-deck-overview role="dialog" aria-modal="true" aria-label="Slide overview" onKeyDown={trapOverviewFocus}>
          <div className="overview-card">
            <p className="overview-kicker">Choose a concept</p>
            <div className="overview-grid">
              {slides.map((slide, index) => (
                <button
                  key={slide.id}
                  ref={index === 0 ? overviewFirstItem : undefined}
                  type="button"
                  data-slide-index={index}
                  aria-label={`Go to slide ${index + 1}: ${slide.title}`}
                  onClick={() => dispatch({ type: "SELECT_OVERVIEW", index })}
                >
                  <span>{String(index + 1).padStart(2, "0")}</span>{slide.title}
                </button>
              ))}
            </div>
          </div>
        </div>
      )}
    </main>
  );
}
