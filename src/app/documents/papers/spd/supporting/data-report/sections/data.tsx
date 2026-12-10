import { Cite, Figure } from '@/components/paper';
import { toneStyle } from '../checklist';
import { GAPS } from '../dataset';

/** A source whose report is still to follow, in the table. */
const toFollow = toneStyle.red;
const nowrap = { whiteSpace: 'nowrap' } as const;

export function Data() {
  return (
    <>
      <h2>The data</h2>
      <h3>Sources</h3>
      <Figure table caption="The sources at a glance. Master process and selection: the ways set out in Sections 3.1 and 3.2; time: Section 2.2. *DSLIB IT and DSLIB construction: names used here for the subsets of DSLIB's software and construction projects used, as their reports explain.">
      {/* Ten columns: narrower cell padding than the paper's default, so the table fits the page width */}
      <style>{'.paper-sources th, .paper-sources td { padding-left: 1mm; padding-right: 1mm; }'}</style>
      <table className="paper-sources">
        <thead>
          <tr>
            <th>Source</th><th>Domain</th><th>Kind</th><th>Project unit</th><th>Projects</th><th>Steps</th><th>Agents</th>
            <th>Master process</th><th>Selection</th><th>Time</th>
          </tr>
        </thead>
        <tbody>
          <tr><td style={nowrap}>DSLIB IT* <Cite id="batselier2015" /></td><td>software delivery</td><td>production</td><td>solution</td><td>16</td><td>19</td><td>167</td><td>M3</td><td>S1</td><td>T2</td></tr>
          <tr><td style={nowrap}>DSLIB construction* <Cite id="batselier2015" /></td><td>building</td><td>production</td><td>house or package</td><td>24</td><td>36</td><td>none recorded</td><td>M3</td><td>S1</td><td>T2</td></tr>
          <tr style={toFollow}><td style={nowrap}>MIMIC-IV <Cite id={['johnson2024mimic', 'johnson2023mimic']} /></td><td>hospital care</td><td>remediation</td><td>admission</td><td>10,000</td><td>130</td><td>3,336</td><td>M2</td><td>S1</td><td>T2</td></tr>
          <tr><td>Moodle (TAWOS) <Cite id="tawosi2022" /></td><td>software issues</td><td>remediation</td><td>issue</td><td>16,400</td><td>4</td><td>236</td><td>M1, M4</td><td>S1</td><td>T3</td></tr>
          <tr style={toFollow}><td>Loans (BPIC 2012) <Cite id="vandongen2012" /></td><td>loan processing</td><td>remediation</td><td>application</td><td>9,606</td><td>5</td><td>56</td><td>M1, M4</td><td>S1</td><td>T3</td></tr>
          <tr style={toFollow}><td>Courts (SCALES) <Cite id="schwartz2024" /></td><td>federal civil cases</td><td>remediation</td><td>case</td><td>14,958</td><td>10</td><td>5,935</td><td>M2, M4</td><td>S1</td><td>T2</td></tr>
          <tr style={toFollow}><td>SF buildings (DBI) <Cite id="datasf-permits" /></td><td>building permits</td><td>production</td><td>permit</td><td>27,874</td><td>6</td><td>3,730</td><td>M2</td><td>S1</td><td>T2</td></tr>
          <tr><td>Machine shop (Levy) <Cite id="levy2014" /></td><td>batch manufacturing</td><td>production</td><td>work order</td><td>225</td><td>10</td><td>49</td><td>M4</td><td>S1</td><td>T1</td></tr>
          <tr style={toFollow}><td style={nowrap}>Tablets <Cite id="zagar2022" /></td><td>pharmaceutical manufacturing</td><td>production</td><td>batch</td><td>936</td><td>2</td><td>none recorded</td><td>M2</td><td>S3</td><td>T2</td></tr>
          <tr style={toFollow}><td style={nowrap}>Mines (MSHA) <Cite id="msha-data" /></td><td>mine safety</td><td>remediation</td><td>inspection</td><td>36,709</td><td>4</td><td>9,474</td><td>M2</td><td>S2</td><td>T1, T2</td></tr>
          <tr style={toFollow}><td style={nowrap}>Mapping (HOT) <Cite id="hot-tasking" /></td><td>mapping</td><td>production</td><td>task</td><td>2,486</td><td>2</td><td>1,063</td><td>M1</td><td>S3</td><td>T3</td></tr>
          <tr style={toFollow}><td>Outbreaks (WAHIS) <Cite id="woah-wahis" /></td><td>outbreak response</td><td>remediation</td><td>outbreak</td><td>10,756</td><td>13</td><td>90</td><td>M2</td><td>S1</td><td>T2</td></tr>
          <tr style={toFollow}><td style={nowrap}>Pickups (LaDe) <Cite id="wu2023lade" /></td><td>parcel pickup</td><td>remediation</td><td>package</td><td>31,391</td><td>1</td><td>162</td><td>M1</td><td>S3</td><td>T2</td></tr>
          <tr><td style={nowrap}>Blueprint proofs <Cite id="etp-blueprints" /></td><td>mathematical formalisation</td><td>production</td><td>task</td><td>467</td><td>4</td><td>93</td><td>M1</td><td>S1</td><td>T3, T4</td></tr>
        </tbody>
      </table>
      </Figure>
      <p>
        This draft report uses red to differentiate results that are validated from those that are not. A source is
        validated once its results have been manually checked and its report written. The unvalidated sources have
        been explored and prospected with the use of large language models, but their results have not yet been
        manually checked or reported on, and the findings rest on the validated sources.
      </p>
      <h3>Record quality</h3>
      <p>
        Where time is the metric forecast, it is forecast as each source records it, and how closely its records
        reflect the work depends on which of four ways it takes, one or more:
      </p>
      <ul>
        <li>
          <strong>T1, work.</strong> The time spent working on a step: the machine shop&rsquo;s reported hours, and
          the mines&rsquo; inspection hours beside their elapsed days.
        </li>
        <li><strong>T2, elapsed.</strong> A step&rsquo;s span from start to end, any waiting within it included. Most sources.</li>
        <li>
          <strong>T3, work and waiting apart.</strong> Work, waiting and elapsed time recorded separately: Moodle, the
          loans, the mapping and the blueprint proofs.
        </li>
        <li>
          <strong>T4, read from outputs.</strong> The time inferred from what a step delivered: the blueprint
          proofs&rsquo; effort from their commits.
        </li>
      </ul>
      <p>
        Work (T1) is the form timing data ideally takes: the time a step&rsquo;s agents spend on it. Elapsed time mixes the
        work with the calendar and the queue, so a job begun at 4pm on a Friday and finished at 10am on the Monday
        reads as three days, though it may have taken a few hours. A schedule is built from the work on each step and
        the calendars and queues it runs through, which belong to the project, not the step. Each report states which
        form its source takes, and what it assumes where the source blurs them.
      </p>
      <h3>What the sources do not record</h3>
      <p>
        Each source lacks some of what the model would use. The gaps are coded here for the sources&rsquo; reports
        to cite; each report also gives examples of the descriptors it lacks.
      </p>
      <ul>
        {(Object.entries(GAPS) as [string, readonly [string, string]][]).map(([id, [name, text]]) => (
          <li key={id}><strong>{id}, {name}.</strong> {text}</li>
        ))}
      </ul>
      <h3>Preparation</h3>
      <p>
        In some sources the data was cut, always in whole project units, to keep only work that repeats. The project
        units kept from each source were never chosen by how well they forecast. No value was synthesised: clear synonyms
        and variations in names were aligned, like items grouped, units converted, and timings and attributions derived from recorded values by stated
        rules, as each source&rsquo;s report sets out.
      </p>
    </>
  );
}
