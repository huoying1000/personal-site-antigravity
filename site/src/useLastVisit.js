import { useCallback, useState } from 'react';

export const LAST_VISIT_KEY = 'ds17:last-visit:v1';

function storage() {
  try {
    if (typeof window === 'undefined' || !window.localStorage) return null;
    return window.localStorage;
  } catch {
    return null;
  }
}

function validVisit(raw, validIds) {
  if (!raw || typeof raw !== 'object') return null;
  const { storyId, page, at } = raw;
  if (typeof storyId !== 'string' || !validIds.has(storyId)) return null;
  if (!Number.isInteger(page) || page < 0) return null;
  if (typeof at !== 'number' || !Number.isFinite(at)) return null;
  return { storyId, page, at };
}

export function readLastVisit(validIds) {
  const store = storage();
  if (!store) return null;
  try {
    const visit = validVisit(JSON.parse(store.getItem(LAST_VISIT_KEY) || 'null'), validIds);
    if (!visit) store.removeItem(LAST_VISIT_KEY);
    return visit;
  } catch {
    return null;
  }
}

export function writeLastVisit(validIds, { storyId, page }) {
  const store = storage();
  if (!store || !validIds.has(storyId) || !Number.isInteger(page) || page < 0) return null;
  const visit = { storyId, page, at: Date.now() };
  try {
    store.setItem(LAST_VISIT_KEY, JSON.stringify(visit));
    return visit;
  } catch {
    return null;
  }
}

export function clearLastVisit() {
  const store = storage();
  if (!store) return;
  try { store.removeItem(LAST_VISIT_KEY); } catch { /* private mode */ }
}

export default function useLastVisit(validIds) {
  const [lastVisit, setLastVisit] = useState(() => readLastVisit(validIds));
  const remember = useCallback(({ storyId, page }) => {
    const visit = writeLastVisit(validIds, { storyId, page });
    if (visit) setLastVisit(visit);
  }, [validIds]);
  const clear = useCallback(() => {
    clearLastVisit();
    setLastVisit(null);
  }, []);
  return { lastVisit, remember, clear };
}
