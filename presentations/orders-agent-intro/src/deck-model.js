export const slides = [
  {
    id: "slide-01",
    title: "Our animal friends need help",
    message: "Where is my order?",
    chips: [],
    image: "/images/slide-01.png",
    alt: "Otter, Owl, Panda, and Fox wait in a shopping-agent queue with receipts and order slips beside parcels and a barcode scanner, while a weather-symbol thought bubble floats above the shopping agent.",
  },
  {
    id: "slide-02",
    title: "The agent is trying its best",
    message: "Seattle will be rainy today!",
    chips: [],
    image: "/images/slide-02.png",
    alt: "Panda shows an order receipt to the shopping agent, which cheerfully answers with a rain cloud and umbrella.",
  },
  {
    id: "slide-03",
    title: "Forecast: 100% frustration",
    message: "The orders are still unresolved.",
    chips: [],
    image: "/images/slide-03.png",
    alt: "The line of animal shoppers points at unresolved-order slips and looks visibly frustrated with the confused shopping agent.",
  },
  {
    id: "slide-04",
    title: "Calling all Agent Experts",
    message: "Build an agent that can find and inspect orders.",
    chips: ["instruction", "list_orders", "get_order"],
    image: "/images/slide-04.png",
    alt: "The tired, frustrated animal shoppers clutch receipts at the stalled shopping counter but turn toward the help beacon with cautious hope.",
  },
  {
    id: "slide-05",
    title: "Will you answer the call?",
    message: "Help your animal friends find their orders.",
    chips: [],
    image: "/images/slide-05.png",
    alt: "The animal shoppers look toward the learner from their order-help line and ask for help resolving their orders.",
  },
  {
    id: "slide-06",
    title: "Help is on the way",
    message: "The ADK Squad has arrived.",
    chips: [],
    image: "/images/slide-06.png",
    alt: "One ADK field engineer arrives in a teal, coral, and mustard service van marked with an original ADK shield.",
  },
  {
    id: "slide-07",
    title: "New tools unlocked",
    message: "The agent can now list and inspect orders.",
    chips: ["list_orders", "get_order"],
    image: "/images/slide-07.png",
    alt: "The ADK engineer gives the shopping agent list_orders and get_order tool cards with a laptop while the animals watch.",
  },
  {
    id: "slide-08",
    title: "Orders resolved!",
    message: "Thank you, ADK Squad!",
    chips: [],
    image: "/images/slide-08.png",
    alt: "The upgraded shopping agent checks orders and hands the correct parcels to the celebrating animal shoppers as the ADK engineer waves.",
  },
];

export function getSlideIndexFromHash(hash) {
  const match = /^#([1-8])$/.exec(hash ?? "");
  return match ? Number(match[1]) - 1 : 0;
}

export function getSlideHash(index) {
  return `#${Math.min(Math.max(index, 0), slides.length - 1) + 1}`;
}

export function getCanonicalSlideHash(hash) {
  return getSlideHash(getSlideIndexFromHash(hash));
}

export function createDeckState(initialHash) {
  return { currentIndex: getSlideIndexFromHash(initialHash), overviewOpen: false };
}

export function reduceDeckState(state, action) {
  switch (action.type) {
    case "NEXT":
      return { ...state, currentIndex: Math.min(state.currentIndex + 1, slides.length - 1) };
    case "PREVIOUS":
      return { ...state, currentIndex: Math.max(state.currentIndex - 1, 0) };
    case "HOME":
      return { ...state, currentIndex: 0 };
    case "END":
      return { ...state, currentIndex: slides.length - 1 };
    case "SET_INDEX":
      return Number.isInteger(action.index) && action.index >= 0 && action.index < slides.length
        ? { ...state, currentIndex: action.index }
        : state;
    case "OPEN_OVERVIEW":
      return { ...state, overviewOpen: true };
    case "CLOSE_OVERVIEW":
      return { ...state, overviewOpen: false };
    case "TOGGLE_OVERVIEW":
      return { ...state, overviewOpen: !state.overviewOpen };
    case "SELECT_OVERVIEW":
      return Number.isInteger(action.index) && action.index >= 0 && action.index < slides.length
        ? { currentIndex: action.index, overviewOpen: false }
        : state;
    default:
      return state;
  }
}
