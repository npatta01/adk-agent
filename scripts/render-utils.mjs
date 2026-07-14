export function captureUrl(baseUrl, index) {
  return `${baseUrl.replace(/\/$/, "")}/?capture=1#${index + 1}`;
}

export function outputName(index) {
  return `slide-${String(index + 1).padStart(2, "0")}.png`;
}
