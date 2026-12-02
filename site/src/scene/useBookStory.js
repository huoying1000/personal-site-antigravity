import { useCallback, useRef, useState } from 'react';
import { beginCue, cancelCue } from '../audio/site-audio.js';

export const BOOK_STORY_ID = 'P110';
const BOOK_ENTRY = 'v11BookStory';

export function useBookStory(reducedMotion) {
  const [state, setState] = useState(null);
  const current = useRef(null);
  const sequence = useRef(0);
  const pageSession = useRef(null);
  const entries = useRef(new Map());

  const commit = useCallback(next => {
    current.current = next;
    setState(next);
  }, []);

  const phase = (book, name, changes = {}) => ({
    ...book, ...changes, phase: name, transitionId: ++sequence.current,
  });

  function showOverview(origin) {
    if (!current.current) commit(phase({ origin, returnTo: 'overview' }, 'overview'));
  }

  function read(origin, sound = false) {
    if (current.current && current.current.phase !== 'overview') return;
    const book = current.current ?? { origin, returnTo: 'home' };
    pageSession.current ??= crypto.randomUUID?.() ?? String(Date.now());
    const entry = ++sequence.current;
    const trail = [BOOK_STORY_ID];
    history.pushState({ [BOOK_ENTRY]: pageSession.current, entry, trail }, '', `#story=${BOOK_STORY_ID}`);
    entries.current.set(entry, { origin: book.origin, returnTo: book.returnTo });
    const cue = sound && !reducedMotion ? beginCue('card') : undefined;
    commit(phase(book, reducedMotion ? 'reading' : 'opening', { entry, trail, cue }));
  }

  function showText() {
    const book = current.current;
    if (book?.phase === 'opening') commit(phase(book, 'reading'));
  }

  function finishReturn(book) {
    if (book.returnTo === 'home' || book.dismiss) {
      commit(null);
    } else {
      commit(phase({ origin: book.origin, returnTo: 'overview' }, 'overview'));
    }
  }

  function settle(intent) {
    const book = current.current;
    if (!book || book.transitionId !== intent.transitionId || book.phase !== intent.phase) return;
    if (book.phase === 'opening') showText();
    if (book.phase === 'returning') {
      if (book.awaitRoute) commit({ ...book, returned: true });
      else finishReturn(book);
    }
  }

  function back(dismiss = false) {
    const book = current.current;
    if (!book) return;
    if (book.phase === 'overview') {
      commit(null);
      return;
    }
    if (book.phase === 'returning') {
      if (dismiss && !book.dismiss) commit({ ...book, dismiss: true });
      return;
    }
    if (book.cue) cancelCue(book.cue);
    const marker = history.state;
    const awaitRoute = marker?.[BOOK_ENTRY] === pageSession.current && marker.entry === book.entry;
    commit(phase(book, 'returning', { awaitRoute, dismiss }));
    if (awaitRoute) history.back();
  }

  function changeTrail(trail) {
    const book = current.current;
    const marker = history.state;
    if (book?.phase !== 'reading' || marker?.[BOOK_ENTRY] !== pageSession.current ||
        marker.entry !== book.entry || !trail.length) return;
    history.replaceState({ ...marker, trail }, '', `#story=${trail.at(-1)}`);
    commit({ ...book, trail });
  }

  const handleLocation = useCallback(storyId => {
    const book = current.current;
    const marker = history.state;
    const previous = marker?.[BOOK_ENTRY] && marker[BOOK_ENTRY] === pageSession.current
      ? entries.current.get(marker.entry) : null;
    if (previous && storyId && Array.isArray(marker.trail) && marker.trail.at(-1) === storyId) {
      if (book?.entry !== marker.entry || book.phase === 'returning') {
        commit(phase(previous, reducedMotion ? 'reading' : 'opening', { entry: marker.entry, trail: marker.trail }));
      }
      return true;
    }
    if (!book) return false;
    if (location.hash !== book.origin.hash) {
      commit(null);
      return false;
    }
    if (book.phase === 'returning') {
      if (book.returned) finishReturn(book);
      else if (book.awaitRoute) commit({ ...book, awaitRoute: false });
    } else if (book.phase !== 'overview') {
      commit(phase(book, 'returning'));
    }
    return true;
  }, [commit, reducedMotion]);

  const sourceHash = useCallback(() => current.current?.origin.hash, []);
  return { state, showOverview, read, showText, settle, back, changeTrail, handleLocation, sourceHash };
}
