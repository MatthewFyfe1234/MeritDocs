import type { Source } from './helpers';
import { dslibIt } from './dslib-it';
import { dslibConstruction } from './dslib-construction';
import { machineShop } from './machine-shop';
import { moodle } from './moodle';
import { msha } from './msha';
import {
  blueprintProofs, bpic2012, courts, generic, hot, lade, mimic, sfBuildings, tablets, wahis,
} from './to-follow';

// In SPD2's order and with its names, so a dataset reads the same in the app, the home page and the reports.
export const sources: Source[] = [
  generic, dslibIt, dslibConstruction, mimic, moodle, bpic2012, courts, sfBuildings, msha, hot, wahis, lade,
  machineShop, tablets, blueprintProofs,
];
