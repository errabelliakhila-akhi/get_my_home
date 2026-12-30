// Small helpers for things remembered only in this browser.
export function read(key, fallback) {
  try {
    return JSON.parse(localStorage.getItem(key)) ?? fallback
  } catch {
    return fallback
  }
}

export const write = (key, value) => localStorage.setItem(key, JSON.stringify(value))
