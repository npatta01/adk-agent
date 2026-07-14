export function clampIndex(index, count) {
  if (!Number.isFinite(index) || count < 1) return 0;
  return Math.min(Math.max(Math.trunc(index), 0), count - 1);
}

export function indexFromHash(hash, count) {
  const match = /^#(\d+)$/.exec(hash ?? "");
  if (!match) return 0;
  return clampIndex(Number(match[1]) - 1, count);
}

export function hashForIndex(index) {
  return `#${Math.trunc(index) + 1}`;
}

export function horizontalTarget(index, delta, rootIndices) {
  const currentRoot = rootIndices.findLastIndex((rootIndex) => rootIndex <= index);
  if (currentRoot < 0) return index;
  const targetRoot = currentRoot + Math.sign(delta);
  if (targetRoot < 0 || targetRoot >= rootIndices.length) return index;
  return rootIndices[targetRoot];
}

export function verticalTarget(index, delta, dividerIndices, count) {
  const chapter = dividerIndices.findLastIndex((dividerIndex) => dividerIndex <= index);
  if (chapter < 0) return index;
  const start = dividerIndices[chapter];
  const end = (dividerIndices[chapter + 1] ?? count) - 1;
  return Math.min(Math.max(index + Math.sign(delta), start), end);
}

export function deckReducer(state, action) {
  switch (action.type) {
    case "horizontal": {
      const index = horizontalTarget(state.index, action.delta, action.rootIndices);
      return {
        ...state,
        index,
        direction: action.delta < 0 ? "horizontal-backward" : "horizontal-forward",
      };
    }
    case "vertical": {
      const index = verticalTarget(state.index, action.delta, action.dividerIndices, state.count);
      return {
        ...state,
        index,
        direction: action.delta < 0 ? "vertical-backward" : "vertical-forward",
      };
    }
    case "previous":
      return { ...state, index: clampIndex(state.index - 1, state.count), direction: "vertical-backward" };
    case "next":
      return { ...state, index: clampIndex(state.index + 1, state.count), direction: "vertical-forward" };
    case "home":
      return { ...state, index: 0, direction: "horizontal-backward" };
    case "end":
      return { ...state, index: state.count - 1, direction: "horizontal-forward" };
    case "go":
      return {
        ...state,
        index: clampIndex(action.index, state.count),
        direction: action.direction ?? (action.index < state.index ? "horizontal-backward" : "horizontal-forward"),
        overview: false,
      };
    case "toggleOverview":
      return { ...state, overview: !state.overview };
    case "closeOverview":
      return { ...state, overview: false };
    default:
      return state;
  }
}
