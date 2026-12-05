import { createContext, useContext } from 'react';
import type { ReactNode } from 'react';
import { BG } from './bg';

// One deck, two languages. English strings are the keys; bg.ts maps them to Bulgarian.
// A string with no entry shows in English and is reported once in the console,
// so an edit to the English text shows up as a missing translation rather than a stale one.

export type Lang = 'en' | 'bg';

const LangContext = createContext<Lang>('en');

export function LangProvider({ lang, children }: { lang: Lang; children: ReactNode }) {
  return <LangContext.Provider value={lang}>{children}</LangContext.Provider>;
}

const reported = new Set<string>();

export function translate(lang: Lang, s: string): string {
  if (lang === 'en') return s;
  const tr = BG[s];
  if (tr === undefined && !reported.has(s)) {
    reported.add(s);
    console.warn('[annie-scaffold] missing Bulgarian translation:', s);
  }
  return tr ?? s;
}

export const useLang = () => useContext(LangContext);

export function useT() {
  const lang = useContext(LangContext);
  return (s: string) => translate(lang, s);
}
