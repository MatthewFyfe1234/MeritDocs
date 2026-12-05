import { Cite, Figure, M, Rev } from '@/components/paper';
import { MasterMapFigure, PatientMasterFigure, AnaesthesiaForecastFigure, FrameDiagram, AssemblyTimeline, minimalNails } from '../figures';

export function WorkedExamples() {
  return (
    <>
      <h2>Worked examples</h2>
      <p>
        <Rev minor>We work two examples. A timber-frame panel demonstrates derivation, forecasting from a trace of telemetry and manual records, a
        contract offered to eligible agents, and control as the work proceeds. Patient care demonstrates extension
        during execution, an outcome forecast against a dose, and a trace drawn from clinical documentation, in a
        second industry. Both are illustrative fragments of larger masters, their numbers chosen to exercise the
        arithmetic rather than measured.</Rev>
      </p>

      <h3><Rev minor>Timber-frame panel</Rev></h3>
      <p>
        <Rev minor>The master covers a factory-made panel</Rev>, optionally sheathed, delivered across the designer,
        machinist<Rev minor> and</Rev> fabricator skillsets<Rev minor> (Figure 4)</Rev>. The designer <Rev>receives a specification and</Rev> <Rev minor>produces</Rev> a cutting list <Rev minor>for</Rev> the machinist and a fabrication
        drawing <Rev minor>for</Rev> the fabricator. <Rev minor>The</Rev> machinist <Rev minor>produces</Rev> framing members and sheathing <Rev minor>boards for</Rev> the
        fabricator<Rev>, who produces each panel</Rev>. <Rev>Projects 1 and 2 below each deliver one panel, their records forming the trace from which
        Project 3, delivering two, is forecast.</Rev>      </p>

      <Figure caption={<><Rev>The selection for Projects 1 and 2, below, drawn on the master specification and master process for timber-frame panels as in Figure 1. Project 3&rsquo;s selection (not shown) instances the panel twice, one of them with the faded elements.</Rev></>}>
        <MasterMapFigure />
      </Figure>

      <p>
        <Rev>The rest of the example follows the fabricator</Rev>.{' '}
        <Rev>The designer&rsquo;s and machinist&rsquo;s steps would be traced, forecast and contracted similarly.</Rev>
      </p>

      <h4><Rev minor>Project 1: a first panel</Rev></h4>
      <div style={{ display: 'flex', alignItems: 'center', gap: '1.25rem', margin: '1rem 0' }}>
        <div style={{ flex: '1 1 55%' }}>
          <FrameDiagram widthMm={1200} fill />
        </div>
        <p style={{ flex: '1 1 45%', margin: 0 }}>
          This specification, <Rev>1200mm wide with studs at 600mm spacing,</Rev> resolves to 2 rails (horizontal) and 3 studs (vertical), 5 members, <Rev>assembled into the panel in four fixed
          steps (Mark Out, Lay Out, Nail Frame and Stack Panel)</Rev>. <Rev>The stud count is a descriptor derived from
          the width and the spacing (in the spirit of cardinality-based extensions <Cite id="czarnecki2005" />).</Rev>
        </p>
      </div>
      <table>
        <thead><tr><th>Quantity</th><th>Minimal (from spec)</th><th>Recorded</th></tr></thead>
        <tbody>
          <tr><td>Nails</td><td>{minimalNails(1200)} (4 per stud)</td><td>13 (<Rev minor>incl. 1 wasted</Rev>)</td></tr>
          <tr><td>Time</td><td>&mdash;</td><td><Rev>4.9</Rev> min</td></tr>
          <tr><td>Energy<Rev minor> (Nail Frame)</Rev></td><td>&mdash;</td><td><Rev>3.0</Rev> Wh</td></tr>
        </tbody>
      </table>
      <AssemblyTimeline
        T={294}
        nails={[120, 128, 136, 144, 152, 160, 193, 201, 209, 217, 224, 232, 240]}
        steps={[{ label: 'Mark Out', end: 60, rev: true }, { label: 'Lay Out', end: 120, rev: true }, { label: 'Nail Frame', end: 240, measured: true, rev: true }, { label: 'Stack Panel', end: 294, isNew: true }]}
      />
      <p>
        Only <Rev minor>Nail Frame</Rev> signals directly. <Rev minor>In this example, telemetry</Rev> records all 13 nails fired,
        which bounds that step&rsquo;s duration<Rev>, and the foreman notes when the job starts and ends</Rev>.{' '}
        <Rev minor>Mark Out and Lay Out</Rev> emit no signal, so the time <Rev minor>from the job&rsquo;s start to</Rev> the first
        nail is <Rev minor>split evenly between them,</Rev> for want of anything finer<Rev>, so their separate forecasts
        repeat that split until a signal separates them</Rev>. <Rev>Stack Panel runs from the last nail
        to the job&rsquo;s end.</Rev>
      </p>
      <p>
        <Rev>The minimal nails are set by the specification, and the extra nail is what the step consumed beyond
        them, recorded by the tool. A pause in the signals suggests the gun jammed and was cleared. Wood is consumed upstream, and its offcut is recorded at the machinist&rsquo;s Cut
        Framing step.</Rev>
      </p>

      <h4><Rev minor>Project 2: a wider panel</Rev></h4>
      <div style={{ display: 'flex', alignItems: 'center', gap: '1.25rem', margin: '1rem 0' }}>
        <div style={{ flex: '1 1 55%' }}>
          <FrameDiagram widthMm={1800} fill />
        </div>
        <p style={{ flex: '1 1 45%', margin: 0 }}>
          Panel width is the descriptor <Rev minor>that varies</Rev> here. <Rev minor>At 1800mm the rails are longer and an extra stud is added. The process itself is unchanged.</Rev>
        </p>
      </div>
      <table>
        <thead><tr><th>Quantity</th><th>Minimal (from spec)</th><th>Recorded</th><th><Rev minor>Project 1</Rev> scaled to this panel</th></tr></thead>
        <tbody>
          <tr><td>Nails</td><td>{minimalNails(1800)} (4 per stud)</td><td>18 (<Rev minor>incl. 2 wasted</Rev>)</td><td><Rev minor>17.3</Rev></td></tr>
          <tr><td>Time</td><td>&mdash;</td><td><Rev>7.3</Rev> min</td><td><Rev>6.7</Rev> min</td></tr>
          <tr><td>Energy<Rev minor> (Nail Frame)</Rev></td><td>&mdash;</td><td><Rev>4.5</Rev> Wh</td><td><Rev>4.0</Rev> Wh</td></tr>
        </tbody>
      </table>
      <AssemblyTimeline
        T={438}
        nails={[180, 190, 200, 211, 219, 230, 241, 248, 261, 270, 280, 292, 302, 311, 325, 338, 351, 366]}
        steps={[{ label: 'Mark Out', end: 90, rev: true }, { label: 'Lay Out', end: 180, rev: true }, { label: 'Nail Frame', end: 366, measured: true, rev: true }, { label: 'Stack Panel', end: 438, isNew: true }]}
      />
      <p>
        The last column scales <Rev minor>Project 1&rsquo;s</Rev> figures to this panel<Rev>, step by step. Nails scale by
        their minimum. Mark Out, Lay Out and Nail Frame scale by stud count (&times;4/3), the first two from their shared
        times, since their effort tracks the
        number of studs worked rather than their length. Stack Panel scales by width (&times;1.5), since a wider
        panel is heavier to move.</Rev> <Rev>The scaled and recorded values differ by chance, by the scaling resting on one project, and by
        factors it leaves out, such as who did the work or the gun&rsquo;s condition.</Rev> <Rev>Over more panels, a difference that varies with the panel points to where the scaling needs
        revising, as Lay Out might need a fixed addition where the panel is wider than the bench, a categorical descriptor derived
        from the width.</Rev>
      </p>

      <h4><Rev minor>Project 3</Rev>: forecasting the next <Rev minor>panels</Rev></h4>
      <div style={{ display: 'flex', alignItems: 'center', gap: '1.25rem', margin: '1rem 0' }}>
        <div style={{ flex: '1 1 55%' }}>
          <FrameDiagram widthMm={1500} sheathed fill />
          <Rev block><FrameDiagram widthMm={1200} fill /></Rev>
        </div>
        <p style={{ flex: '1 1 45%', margin: 0 }}>
          <Rev>Project 3 frames two panels, instancing the panel node twice: one 1500mm wide and sheathed, the
          other 1200mm wide and unsheathed. The first panel&rsquo;s sheathing necessitates Fix Sheathing, which serves
          that panel alone; each other step serves both, their descriptor values combining. The trace forecasts the
          waste above the specification&rsquo;s minimal materials, and time and energy outright.</Rev>
        </p>
      </div>
      <table>
        <thead><tr><th>Quantity</th><th>Minimal (from spec)</th><th>Forecast basis</th><th>Forecast</th></tr></thead>
        <tbody>
          <tr>
            <td>Nails</td>
            <td><Rev>{minimalNails(1500)} + {minimalNails(1200)} = {minimalNails(1500) + minimalNails(1200)}</Rev> (4 per stud)</td>
            <td>pooled <Rev minor>waste</Rev> rate across <Rev minor>Projects 1 and 2</Rev>: (1+2) / (12+16) &asymp; 10.7%</td>
            <td><Rev>centred &asymp;31 (incl. 3), read above this at <i>r</i> = 0.8</Rev></td>
          </tr>
          <tr>
            <td>Time<Rev minor> (excl. Fix Sheathing)</Rev></td>
            <td>&mdash;</td>
            <td><Rev>Projects 1 and 2, each step scaled to both panels&rsquo; combined descriptors</Rev></td>
            <td>&asymp;<Rev>11.9</Rev> min</td>
          </tr>
          <tr>
            <td>Energy (<Rev minor>Nail Frame</Rev>)</td>
            <td>&mdash;</td>
            <td><Rev>Projects 1 and 2, scaled to 7 studs</Rev></td>
            <td>&asymp;<Rev>7.5</Rev> Wh</td>
          </tr>
          <tr>
            <td><Rev minor>Fix Sheathing</Rev> (time, energy<Rev minor>, nails</Rev>)</td>
            <td>&mdash;</td>
            <td><Rev minor>no records</Rev></td>
            <td><Rev minor>&asymp;4 min, &asymp;60 nails, &asymp;14 Wh (heuristic: 2 min and 30 nails a board, energy at Project 1&rsquo;s rate per nail)</Rev></td>
          </tr>
        </tbody>
      </table>
      <p>
        <Rev>The time and energy forecasts scale each prior panel&rsquo;s steps, as in Project 2, to the two
        panels&rsquo; combined descriptors, 7 studs (4 and 3) and 2700mm of width, their number included: Project
        1&rsquo;s to about 11.4 min and 7.0 Wh, and Project 2&rsquo;s to about 12.5 min and 7.9 Wh, the forecast
        averaging the two.</Rev>
      </p>
      <p>
        The pooled waste rate carries a spread, so <Rev minor>the nail count</Rev> has a distribution in the sense of Figure 3, centred near{' '}
        <Rev minor>31</Rev>. At <i>r</i> = <Rev minor>0.8</Rev><Rev>, a tolerated risk of 20%,</Rev> the forecast reads its <Rev minor>80th</Rev> percentile<Rev>, somewhat above the centre. Two panels cannot establish the
        spread, so the figure is left unstated</Rev>. The
        other rows show only the centre, for brevity. <Rev>The history is kept to two panels so the arithmetic can
        be followed by hand, and is not representative of the history a forecast would draw on in practice.</Rev>
      </p>

      <h4><Rev minor>Project 3&rsquo;s contract</Rev></h4>
      <p>
        The fabricator&rsquo;s job is offered as one contract. <Rev minor>Eligibility requires the fabricator qualification and an exposure floor,</Rev> <Rev>set on
        the panel node at 200m of panel width and checked at each step the panel necessitates. Fix Sheathing has a floor of its own, set on the
        sheathing node at 40 boards fixed, a board covering 1200mm of panel.</Rev>
      </p>
      <table>
        <thead><tr><th>Contract</th><th>Fabricator&rsquo;s job</th></tr></thead>
        <tbody>
          <tr><td>Inputs</td><td>framing members, sheathing <Rev minor>boards</Rev>, fabrication drawing</td></tr>
          <tr><td><Rev minor>Outputs</Rev></td><td><Rev>two panels, one sheathed</Rev></td></tr>
          <tr><td>Forecasts</td><td>&asymp;<Rev>31</Rev> nails, &asymp;<Rev>11.9</Rev> min, &asymp;<Rev>7.5</Rev> Wh (centres), <Rev>excluding Fix Sheathing, which is given heuristically, as Project 3 notes</Rev></td></tr>
        </tbody>
      </table>
      <table>
        <thead>
          <tr><th rowSpan={2}>Step</th><th colSpan={2}><Rev>Agent 1</Rev></th><th colSpan={2}><Rev>Agent 2</Rev></th><th colSpan={2}><Rev>Agent 3</Rev></th></tr>
          <tr><th><Rev>Recorded</Rev></th><th><Rev>Credited</Rev></th><th><Rev>Recorded</Rev></th><th><Rev>Credited</Rev></th><th><Rev>Recorded</Rev></th><th><Rev>Credited</Rev></th></tr>
        </thead>
        <tbody>
          <tr><td><Rev minor>Mark Out</Rev></td><td><Rev>150m</Rev></td><td><Rev>0 &#10007;</Rev></td><td><Rev>120m</Rev></td><td><Rev>100m &#10003;</Rev></td><td><Rev>240m</Rev></td><td><Rev>0 &#10003;</Rev></td></tr>
          <tr><td><Rev minor>Lay Out</Rev></td><td><Rev>150m</Rev></td><td><Rev>0 &#10007;</Rev></td><td><Rev>120m</Rev></td><td><Rev>100m &#10003;</Rev></td><td><Rev>240m</Rev></td><td><Rev>0 &#10003;</Rev></td></tr>
          <tr><td><Rev minor>Nail Frame</Rev></td><td><Rev>150m</Rev></td><td><Rev>0 &#10007;</Rev></td><td><Rev>120m</Rev></td><td><Rev>100m &#10003;</Rev></td><td><Rev>240m</Rev></td><td><Rev>0 &#10003;</Rev></td></tr>
          <tr><td><Rev minor>Fix Sheathing</Rev></td><td><Rev>0</Rev></td><td><Rev>50 boards &#10003;</Rev></td><td><Rev>0</Rev></td><td><Rev>109 boards &#10003;</Rev></td><td><Rev>0</Rev></td><td><Rev>60 boards &#10003;</Rev></td></tr>
          <tr><td><Rev>Stack Panel</Rev></td><td><Rev>150m</Rev></td><td><Rev>0 &#10007;</Rev></td><td><Rev>120m</Rev></td><td><Rev>100m &#10003;</Rev></td><td><Rev>240m</Rev></td><td><Rev>0 &#10003;</Rev></td></tr>
          <tr><td><Rev><strong>Eligible</strong></Rev></td><td colSpan={2}><Rev>no</Rev></td><td colSpan={2}><Rev>yes</Rev></td><td colSpan={2}><Rev>yes</Rev></td></tr>
        </tbody>
      </table>
      <p>
        <Rev>Agents 2 and 3 are eligible: Agent 1 has sheathed enough but framed too few panels, Agent 2 clears the
        panel floor only with exposure credited from a previous role, and Agent 3 clears it on recorded panels
        alone. All three agents&rsquo; sheathing predates the trace and is credited, so Fix Sheathing has no records
        to forecast from. The contract is offered to Agents 2 and 3, its forecasts read at <M>{"r"}</M>, the panels
        shown standing for their wider records, and Agent 2 claims it first.</Rev>
      </p>

      <Rev block>
        <h4>Project 3 in progress</h4>
        <p>
          Agent 2 takes the contract. Once Mark Out and Lay Out are recorded, their times stand in for their
          forecasts, and the uncertainty in the job&rsquo;s time is that of the steps still to run. Progress within a
          step is read from the work itself. Three of the second panel&rsquo;s five framing members laid out puts Lay
          Out three-fifths of the way through its inputs, though not necessarily through its effort, and the nail gun
          records each nail it fires against the 31 forecast. Members and nails both tracking their expected use give
          more confidence than either alone. About a share <M>{"1 - r"}</M> of well-forecast steps run over by
          design, so one step&rsquo;s overrun signals little, and the job&rsquo;s forecast at <M>{"t"}</M>, from its
          recorded and remaining steps, shows whether the contract is at risk. Fix Sheathing gains its first records,
          from which later projects&rsquo; forecasts can be read in place of the heuristic.
        </p>
      </Rev>

      <h3>Patient care</h3>
      <p>
        <Rev minor>The master covers, in principle,</Rev> the whole of clinical practice, rooted at the patient, <Rev minor>of
        which Figures 5 to 7 show a fragment around a single case</Rev>. <Rev minor>When a patient arrives at the emergency department, the triage nurse</Rev> <Rev>creates a specification for the
        patient, recording their age and weight. Establishing that the complaint is abdominal, the nurse selects the
        abdominal region beneath the patient and records the site and severity of the pain as its descriptors.</Rev>{' '}
        <Rev minor>That selection maps to an initial assessment by the emergency physician</Rev> (Figure 5).
      </p>

      <Figure caption={<><Rev minor>An illustrative fragment of a master specification and master process for clinical care</Rev>, drawn as in Figure 1<Rev>, hatched steps having executed</Rev>.</>}>
        <PatientMasterFigure stage={0} />
      </Figure>

      <p>
        Examining the patient, the <Rev minor>physician</Rev> localises the pain to the <Rev minor>biliary tract and selects it. That selection</Rev> necessitates a further step, an ultrasound to image the <Rev minor>tract</Rev>, and the <Rev minor>physician&rsquo;s
        assessment</Rev> extends to match (Figure 6).
      </p>

      <Figure caption={<>The <Rev minor>physician&rsquo;s</Rev> assessment selects the biliary node, which necessitates the ultrasound.</>}>
        <PatientMasterFigure stage={1} />
      </Figure>

      <p>
        The ultrasound identifies gallstones, selecting the issue beneath the biliary <Rev minor>tract, which extends
        the process to the surgeon and the anaesthetist</Rev> (Figure 7). <Rev minor>Each finding deepens the selection and necessitates the next steps, so the process
        grows with the work rather than from a plan, its order inherited and the steps already done standing.</Rev> <Rev>For brevity the finding necessitates surgery directly, where
        an intervention node beneath it would hold alternatives such as watchful waiting. A negative scan would
        instead lead the physician to select a further candidate, the pancreas, say, so the number of
        investigations grows with the findings.</Rev>
      </p>

      <Figure caption={<>Imaging selects the gallstone node, which necessitates the surgeon&rsquo;s and anaesthetist&rsquo;s steps<Rev>; the two jobs interleave, the anaesthetised patient passing back to the surgeon</Rev>.</>}>
        <PatientMasterFigure stage={2} />
      </Figure>

      <p>
        <Rev>Each step is marked by the documentation filed at it (the triage and assessment notes, the imaging report, the anaesthetic record), from
        which its timing and findings are read, and the drugs it consumes by the medication administration
        record.</Rev> <Rev minor>The induction</Rev> consumes a material, the anaesthetic
        drug, whose dose is recorded like any material quantity. Its outcome is measured not by time but by the
        largest fall in blood pressure after the drug is given. Eligibility gates the anaesthetist&rsquo;s job, and
        because cases vary widely <Rev minor>(by weight, ASA grade and the like)</Rev>, exposure counted over comparable cases matters
        more here than raw case count.
      </p>

      <p>
        Executing the step, the anaesthetist draws on that history to set the dose. For this patient&rsquo;s
        descriptors, the prior cases that match relate the dose given, <Rev>which joins the descriptors in the fit,</Rev> to the pressure drop that followed, showing
        which doses held blood pressure and which let it fall too far. The anaesthetist settles on a dose whose
        forecast drop, read at the tolerated risk, stays within a safe range (Figure 8). The fit is observational. The doses in the trace were chosen by clinicians for the patients in front of them,
        frailer patients receiving less, so the relation it shows is confounded by indication and cannot be read as
        the effect of a dose. Conditioning on age, weight and <Rev>the ASA grade the anaesthetist assigns in preparing</Rev> narrows this without removing it, so the
        forecast informs the anaesthetist&rsquo;s choice rather than setting it.
      </p>

      <Figure caption={<>The anaesthetist&rsquo;s induction forecast, drawn as in Figure 3, with the dose given against the fall in blood pressure for prior cases with matching descriptors. The dotted line is the safe limit<Rev minor>, which the forecast at <M>{"r"}</M> stays beneath</Rev>.</>}>
        <AnaesthesiaForecastFigure />
      </Figure>

      <p>
        <Rev minor>Opening the field, the
        surgeon finds a stone in the common bile duct that the ultrasound missed, selecting a duct-clearance node.</Rev> <Rev>The node necessitates an exploration step for
        the surgeon and a further maintenance step for the anaesthetist, mid-procedure. The maintenance step joins a
        job already taken, so the contract is re-issued with it and the anaesthetist&rsquo;s exposure is checked
        there, the job being offered again to those eligible were the anaesthetist to fall short. Had the master
        instead mapped duct clearance to an ERCP before the operation, that step would come too late, feeding one
        already under way, the case Section 6 takes up.</Rev> The
        update is not only structural: the newly selected node <Rev minor>carries</Rev> a descriptor, <Rev minor>biliary obstruction found
        intraoperatively</Rev><Rev>, which bears on the maintenance step</Rev>. <Rev minor>Reading it, the</Rev>{' '}
        anaesthetist selects cisatracurium, which clears independently of the liver, in place of the default, a
        choice of material made at execution rather than fixed by the mapping. <Rev minor>Nothing returns to the
        emergency physician.</Rev>
      </p>
    </>
  );
}
