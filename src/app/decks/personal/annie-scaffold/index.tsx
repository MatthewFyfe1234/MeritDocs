import { OverviewSlide } from './slides/OverviewSlide';
import { StorySlide } from './slides/StorySlide';
import { SymptomSlide } from './slides/SymptomSlide';
import { MealsSlide } from './slides/MealsSlide';
import { ThyroidSlide } from './slides/ThyroidSlide';
import { TriedSlide } from './slides/TriedSlide';
import { StrategiesSlide } from './slides/StrategiesSlide';

// System tables, SpectrumSlide and SequencingSlide are out of the deck for now.
// Bring a system back with <SystemSlide system="..." /> if tests confirm something there.

export const deck = {
  title: 'Annie: Strategy Scaffold',
  exportFilename: 'Annie-Strategy-Scaffold.pdf',
  slides: [
    <StorySlide key="story" />,
    <OverviewSlide key="overview" />,
    <SymptomSlide key="symptoms" />,
    <MealsSlide key="meals" />,
    <ThyroidSlide key="thyroid" />,
    <TriedSlide key="tried" />,
    <StrategiesSlide key="strategies" />,
  ],
};
