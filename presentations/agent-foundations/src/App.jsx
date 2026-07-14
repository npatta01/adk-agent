import React, { useEffect, useMemo, useReducer, useRef } from "react";
import { deckReducer, hashForIndex, horizontalTarget, indexFromHash, verticalTarget } from "./deck.mjs";
import { slideMeta } from "./slides-meta.mjs";
import { ChapterDivider, slideContent } from "./slides.jsx";

const slideLabels = [
  "Primer", "Contents", "LLM", "Key constraint", "Chatbot", "Agent", "Comparison", "Prompt",
  "System prompt", "Context", "Context management", "Tool", "Protocol", "Agent pattern", "ReAct trace", "Skill",
  "Why skills", "Sub-agent", "Sub-agent code", "Comparison", "Google ADK", "LlmAgent", "Session", "Runner",
  "Callbacks", "Callback 1/3", "Callback 2/3", "Callback 3/3", "ADK example", "Wiring", "Takeaways", "Continue",
];

const slideTones = [
  "lime", "cyan", "cyan", "cyan", "amber", "lime", "amber", "amber", "amber", "cyan", "cyan", "amber", "amber", "violet", "lime", "cyan",
  "cyan", "violet", "violet", "cyan", "cyan", "violet", "amber", "lime", "violet", "violet", "violet", "violet", "cyan", "lime", "lime", "amber",
];

const dividerIndices = slideMeta.flatMap((meta, index) => meta.kind === "divider" ? [index] : []);
const horizontalRootIndices = [0, 1, ...dividerIndices];

function toneForMeta(meta) {
  if (meta.kind === "divider") return meta.chapter.tone;
  return meta.tone ?? slideTones[meta.contentIndex ?? 0];
}

function useDeck() {
  const [state, dispatch] = useReducer(deckReducer, {
    index: indexFromHash(window.location.hash, slideMeta.length),
    count: slideMeta.length,
    overview: false,
  });
  const touchStart = useRef(null);

  useEffect(() => {
    const nextHash = hashForIndex(state.index);
    if (window.location.hash !== nextHash) history.replaceState(null, "", nextHash);
    document.title = `${state.index + 1}. ${slideMeta[state.index].title} — AI Agents & Google ADK`;
  }, [state.index]);

  useEffect(() => {
    const onHash = () => dispatch({ type: "go", index: indexFromHash(window.location.hash, slideMeta.length) });
    const onKey = (event) => {
      if (event.target instanceof HTMLInputElement || event.target instanceof HTMLTextAreaElement) return;
      const action = {
        ArrowRight: { type: "horizontal", delta: 1, rootIndices: horizontalRootIndices },
        ArrowLeft: { type: "horizontal", delta: -1, rootIndices: horizontalRootIndices },
        ArrowDown: { type: "vertical", delta: 1, dividerIndices },
        PageDown: { type: "vertical", delta: 1, dividerIndices },
        " ": { type: "vertical", delta: 1, dividerIndices },
        ArrowUp: { type: "vertical", delta: -1, dividerIndices },
        PageUp: { type: "vertical", delta: -1, dividerIndices },
        Home: { type: "home" },
        End: { type: "end" },
        Escape: { type: "closeOverview" },
        o: { type: "toggleOverview" },
        O: { type: "toggleOverview" },
      }[event.key];
      if (!action) return;
      event.preventDefault();
      dispatch(action);
    };
    window.addEventListener("hashchange", onHash);
    window.addEventListener("keydown", onKey);
    return () => {
      window.removeEventListener("hashchange", onHash);
      window.removeEventListener("keydown", onKey);
    };
  }, []);

  const touchHandlers = useMemo(() => ({
    onTouchStart: (event) => { touchStart.current = event.changedTouches[0]?.clientX ?? null; },
    onTouchEnd: (event) => {
      if (touchStart.current === null) return;
      const distance = (event.changedTouches[0]?.clientX ?? touchStart.current) - touchStart.current;
      if (Math.abs(distance) > 48) dispatch({ type: distance < 0 ? "next" : "previous" });
      touchStart.current = null;
    },
  }), []);

  return { state, dispatch, touchHandlers };
}

function Slide({ meta, index, active, children }) {
  const contentIndex = meta.contentIndex ?? 0;
  const tone = toneForMeta(meta);
  const label = meta.kind === "divider" ? `Chapter ${meta.chapter.number}` : meta.label ?? slideLabels[contentIndex];

  return (
    <section
      className={`slide slide-kind-${meta.kind} ${meta.showChapterRail ? "has-chapter-rail" : ""} ${active ? "active" : ""}`}
      data-source={meta.source}
      data-kind={meta.kind}
      data-tone={tone}
      aria-hidden={!active}
      aria-label={`Slide ${index + 1}: ${meta.title}`}
    >
      {meta.kind === "divider" ? (
        <div className="slide-content slide-content-divider">{children}</div>
      ) : (
        <div className="slide-content">
          <header className="slide-header">
            <div className="slide-number">{String(index + 1).padStart(2, "0")} / {slideMeta.length}</div>
            <div className="eyebrow">{label}</div>
            <h1>{meta.title}</h1>
          </header>
          <div className="slide-body">{children}</div>
          <footer><span>AI Agents & Google ADK</span><span>{label}</span></footer>
        </div>
      )}
    </section>
  );
}

function NavigationCompass({
  activeTone,
  isDivider,
  currentIndex,
  previousChapter,
  nextChapter,
  previousSlide,
  nextSlide,
  dispatch,
}) {
  const verticalEnabled = previousSlide !== currentIndex || nextSlide !== currentIndex;
  const move = (axis, delta) => dispatch(axis === "horizontal"
    ? { type: axis, delta, rootIndices: horizontalRootIndices }
    : { type: axis, delta, dividerIndices });

  return (
    <nav className="navigation-compass" data-tone={activeTone} aria-label="Two-axis slide navigation">
      <button
        className="compass-up"
        data-direction="up"
        aria-label="Previous slide in section"
        title="Previous slide in section"
        disabled={previousSlide === currentIndex}
        onClick={() => move("vertical", -1)}
      >↑</button>
      <button
        className="compass-left"
        data-direction="left"
        aria-label="Previous section"
        title="Previous section"
        disabled={previousChapter === currentIndex}
        onClick={() => move("horizontal", -1)}
      >←</button>
      <span className="compass-label">{isDivider ? "Enter section" : verticalEnabled ? "Slides" : "Sections"}</span>
      <button
        className="compass-right"
        data-direction="right"
        aria-label="Next section"
        title="Next section"
        disabled={nextChapter === currentIndex}
        onClick={() => move("horizontal", 1)}
      >→</button>
      <button
        className="compass-down"
        data-direction="down"
        aria-label="Next slide in section"
        title="Next slide in section"
        data-emphasized={isDivider && nextSlide !== currentIndex ? "true" : undefined}
        disabled={nextSlide === currentIndex}
        onClick={() => move("vertical", 1)}
      >↓</button>
    </nav>
  );
}

export function App() {
  const { state, dispatch, touchHandlers } = useDeck();
  const progress = ((state.index + 1) / state.count) * 100;
  const captureMode = new URLSearchParams(window.location.search).has("capture");
  const previousChapter = horizontalTarget(state.index, -1, horizontalRootIndices);
  const nextChapter = horizontalTarget(state.index, 1, horizontalRootIndices);
  const previousSlide = verticalTarget(state.index, -1, dividerIndices, state.count);
  const nextSlide = verticalTarget(state.index, 1, dividerIndices, state.count);
  const activeMeta = slideMeta[state.index];

  return (
    <main className={`presentation direction-${state.direction ?? "horizontal-forward"} ${captureMode ? "capture" : ""}`} {...touchHandlers}>
      <a className="skip-link" href="#controls">Skip to controls</a>
      <div className="stage-shell">
        <div className="stage" aria-live="polite">
          {slideMeta.map((meta, index) => (
            <Slide key={meta.source} meta={meta} index={index} active={index === state.index}>
              {meta.kind === "divider" ? <ChapterDivider chapter={meta.chapter} /> : slideContent[meta.contentIndex]}
            </Slide>
          ))}
        </div>
        <NavigationCompass
          activeTone={toneForMeta(activeMeta)}
          isDivider={activeMeta.kind === "divider"}
          currentIndex={state.index}
          previousChapter={previousChapter}
          nextChapter={nextChapter}
          previousSlide={previousSlide}
          nextSlide={nextSlide}
          dispatch={dispatch}
        />
      </div>

      <nav className="controls" id="controls" aria-label="Presentation controls">
        <button onClick={() => dispatch({ type: "horizontal", delta: -1, rootIndices: horizontalRootIndices })} disabled={previousChapter === state.index}>Previous section</button>
        <button onClick={() => dispatch({ type: "vertical", delta: -1, dividerIndices })} disabled={previousSlide === state.index}>Previous slide</button>
        <button onClick={() => dispatch({ type: "toggleOverview" })} aria-expanded={state.overview}>Overview</button>
        <span className="counter" aria-live="polite">{state.index + 1} / {state.count}</span>
        <button onClick={() => dispatch({ type: "vertical", delta: 1, dividerIndices })} disabled={nextSlide === state.index}>Next slide</button>
        <button onClick={() => dispatch({ type: "horizontal", delta: 1, rootIndices: horizontalRootIndices })} disabled={nextChapter === state.index}>Next section</button>
      </nav>
      <div className="progress-track" aria-hidden="true"><div style={{ width: `${progress}%` }} /></div>

      {state.overview ? (
        <div className="overview" role="dialog" aria-modal="true" aria-label="Slide overview">
          <div className="overview-bar"><h2>All slides</h2><button onClick={() => dispatch({ type: "closeOverview" })}>Close</button></div>
          <ol>
            {slideMeta.map((meta, index) => (
              <li key={meta.source}>
                <button className={index === state.index ? "current" : ""} onClick={() => dispatch({ type: "go", index })}>
                  <span>{String(index + 1).padStart(2, "0")}</span><b>{meta.title}</b>
                </button>
              </li>
            ))}
          </ol>
        </div>
      ) : null}
    </main>
  );
}
