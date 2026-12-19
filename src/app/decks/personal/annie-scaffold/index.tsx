import { OverviewSlide } from './slides/OverviewSlide';
import { StorySlide } from './slides/StorySlide';
import { StomachSlide } from './slides/StomachSlide';
import { SymptomSlide } from './slides/SymptomSlide';
import { MealsSlide } from './slides/MealsSlide';
import { ThyroidSlide } from './slides/ThyroidSlide';
import { TriedSlide } from './slides/TriedSlide';
import { StrategiesSlide } from './slides/StrategiesSlide';
import { InvestigationsSlide } from './slides/InvestigationsSlide';
import { TestsSlide } from './slides/TestsSlide';
import { LangProvider } from './i18n';
import type { Lang } from './i18n';

// System tables, SpectrumSlide and SequencingSlide are out of the deck for now.
// Bring a system back with <SystemSlide system="..." /> if tests confirm something there.
// Both languages render the same slides; bg.ts holds the Bulgarian text.

const slides = (lang: Lang) => [
  ['stomach', <StomachSlide />],
  ['story', <StorySlide />],
  ['meals', <MealsSlide />],
  ['symptoms', <SymptomSlide />],
  ['tests', <TestsSlide />],
  ['tried', <TriedSlide />],
  ['overview', <OverviewSlide />],
  ['investigations', <InvestigationsSlide />],
  ['strategies', <StrategiesSlide />],
  // Appendix
  ['thyroid', <ThyroidSlide />],
].map(([key, slide]) => <LangProvider key={key as string} lang={lang}>{slide}</LangProvider>);

export const deck = {
  title: 'Annie: Strategy Scaffold',
  exportFilename: 'Annie-Strategy-Scaffold.pdf',
  slides: slides('en'),
};

export const deckBg = {
  title: 'Ани: стратегическа рамка',
  exportFilename: 'Ani-Strategicheska-Ramka.pdf',
  slides: slides('bg'),
};
