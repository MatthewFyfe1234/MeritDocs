import { Cite, Figure, M, Rev } from '@/components/paper';
import { MasterMapFigure, PatientMasterFigure, AnaesthesiaForecastFigure, FrameDiagram, AssemblyTimeline, minimalNails } from '../figures';

export function WorkedExamples() {
  return (
    <>
      <h2>Worked examples</h2>
      <p>
        We work two examples. A timber-frame panel demonstrates derivation, forecasting from a trace of telemetry and manual records, a
        contract offered to eligible agents, and control as the work proceeds. Patient care demonstrates extension
        during execution, an outcome forecast against a dose, and a trace drawn from clinical documentation, in a
        second industry. Both are illustrative fragments of larger masters, their numbers chosen to exercise the
        arithmetic rather than measured.
      </p>

      <h3>Timber-frame panel</h3>
      <p>
        The master covers a factory-made panel, optionally sheathed, delivered across the designer,
        machinist and fabricator skillsets (Figure 4). The designer receives a specification and produces a cutting list for the machinist and a fabrication
        drawing for the fabricator. The machinist produces framing members and sheathing boards for the
        fabricator, who produces each panel. Projects 1 and 2 below each deliver one panel, their records forming the trace from which
        Project 3, delivering two, is forecast.      </p>

      <Figure caption={<>The selection for Projects 1 and 2, below, drawn on the master specification and master process for timber-frame panels as in Figure 1. Project 3&rsquo;s selection (not shown) instances the panel twice, one of them with the faded elements.</>}>
        <MasterMapFigure />
      </Figure>

      <p>
        The rest of the example follows the fabricator.{' '}
        The designer&rsquo;s and machinist&rsquo;s steps would be traced, forecast and contracted similarly.
      </p>

      <h4>Project 1: a first panel</h4>
      <div style={{ display: 'flex', alignItems: 'center', gap: '1.25rem', margin: '1rem 0' }}>
        <div style={{ flex: '1 1 55%' }}>
          <FrameDiagram widthMm={1200} fill />
        </div>
        <p style={{ flex: '1 1 45%', margin: 0 }}>
          This specification, 1200mm wide with studs at 600mm spacing, resolves to 2 rails (horizontal) and 3 studs (vertical), 5 members, assembled into the panel in four fixed
          steps (Mark Out, Lay Out, Nail Frame and Stack Panel). The stud count is a descriptor derived from
          the width and the spacing (in the spirit of cardinality-based extensions <Cite id="czarnecki2005" />).
        </p>
      </div>
      <table>
        <thead><tr><th>Quantity</th><th>Minimal (from spec)</th><th>Recorded</th></tr></thead>
        <tbody>
          <tr><td>Nails</td><td>{minimalNails(1200)} (4 per stud)</td><td>13 (incl. 1 wasted)</td></tr>
          <tr><td>Time</td><td>&mdash;</td><td>4.9 min</td></tr>
          <tr><td>Energy (Nail Frame)</td><td>&mdash;</td><td>3.0 Wh</td></tr>
        </tbody>
      </table>
      <AssemblyTimeline
        T={294}
        nails={[120, 128, 136, 144, 152, 160, 193, 201, 209, 217, 224, 232, 240]}
        steps={[{ label: 'Mark Out', end: 60, rev: true }, { label: 'Lay Out', end: 120, rev: true }, { label: 'Nail Frame', end: 240, measured: true, rev: true }, { label: 'Stack Panel', end: 294, isNew: true }]}
      />
      <p>
        Only Nail Frame signals directly. In this example, telemetry records all 13 nails fired,
        which bounds that step&rsquo;s duration, and the foreman notes when the job starts and ends.{' '}
        Mark Out and Lay Out emit no signal, so the time from the job&rsquo;s start to the first
        nail is split evenly between them, for want of anything finer, so their separate forecasts
        repeat that split until a signal separates them. Stack Panel runs from the last nail
        to the job&rsquo;s end.
      </p>
      <p>
        The minimal nails are set by the specification, and the extra nail is what the step consumed beyond
        them, recorded by the tool. A pause in the signals suggests the gun jammed and was cleared. Wood is consumed upstream, and its offcut is recorded at the machinist&rsquo;s Cut
        Framing step.
      </p>

      <h4>Project 2: a wider panel</h4>
      <div style={{ display: 'flex', alignItems: 'center', gap: '1.25rem', margin: '1rem 0' }}>
        <div style={{ flex: '1 1 55%' }}>
          <FrameDiagram widthMm={1800} fill />
        </div>
        <p style={{ flex: '1 1 45%', margin: 0 }}>
          Panel width is the descriptor that varies here. At 1800mm the rails are longer and an extra stud is added. The process itself is unchanged.
        </p>
      </div>
      <table>
        <thead><tr><th>Quantity</th><th>Minimal (from spec)</th><th>Recorded</th><th>Project 1 scaled to this panel</th></tr></thead>
        <tbody>
          <tr><td>Nails</td><td>{minimalNails(1800)} (4 per stud)</td><td>18 (incl. 2 wasted)</td><td>17.3</td></tr>
          <tr><td>Time</td><td>&mdash;</td><td>7.3 min</td><td>6.7 min</td></tr>
          <tr><td>Energy (Nail Frame)</td><td>&mdash;</td><td>4.5 Wh</td><td>4.0 Wh</td></tr>
        </tbody>
      </table>
      <AssemblyTimeline
        T={438}
        nails={[180, 190, 200, 211, 219, 230, 241, 248, 261, 270, 280, 292, 302, 311, 325, 338, 351, 366]}
        steps={[{ label: 'Mark Out', end: 90, rev: true }, { label: 'Lay Out', end: 180, rev: true }, { label: 'Nail Frame', end: 366, measured: true, rev: true }, { label: 'Stack Panel', end: 438, isNew: true }]}
      />
      <p>
        The last column scales Project 1&rsquo;s figures to this panel, step by step. Nails scale by
        their minimum. Mark Out, Lay Out and Nail Frame scale by stud count (&times;4/3), the first two from their shared
        times, since their effort tracks the
        number of studs worked rather than their length. Stack Panel scales by width (&times;1.5), since a wider
        panel is heavier to move. The scaled and recorded values differ by chance, by the scaling resting on one project, and by
        factors it leaves out, such as who did the work or the gun&rsquo;s condition. Over more panels, a difference that varies with the panel points to where the scaling needs
        revising, as Lay Out might need a fixed addition where the panel is wider than the bench, a categorical descriptor derived
        from the width.
      </p>

      <h4>Project 3: forecasting the next panels</h4>
      <div style={{ display: 'flex', alignItems: 'center', gap: '1.25rem', margin: '1rem 0' }}>
        <div style={{ flex: '1 1 55%' }}>
          <FrameDiagram widthMm={1500} sheathed fill />
          <FrameDiagram widthMm={1200} fill />
        </div>
        <p style={{ flex: '1 1 45%', margin: 0 }}>
          Project 3 frames two panels, instancing the panel node twice: one 1500mm wide and sheathed, the
          other 1200mm wide and unsheathed. The first panel&rsquo;s sheathing necessitates Fix Sheathing, which serves
          that panel alone; each other step serves both, their descriptor values combining. The trace forecasts the
          waste above the specification&rsquo;s minimal materials, and time and energy outright.
        </p>
      </div>
      <table>
        <thead><tr><th>Quantity</th><th>Minimal (from spec)</th><th>Forecast basis</th><th>Forecast</th></tr></thead>
        <tbody>
          <tr>
            <td>Nails</td>
            <td>{minimalNails(1500)} + {minimalNails(1200)} = {minimalNails(1500) + minimalNails(1200)} (4 per stud)</td>
            <td>pooled waste rate across Projects 1 and 2: (1+2) / (12+16) &asymp; 10.7%</td>
            <td>centred &asymp;31 (incl. 3), read above this at <i>r</i> = 0.8</td>
          </tr>
          <tr>
            <td>Time (excl. Fix Sheathing)</td>
            <td>&mdash;</td>
            <td>Projects 1 and 2, each step scaled to both panels&rsquo; combined descriptors</td>
            <td>&asymp;11.9 min</td>
          </tr>
          <tr>
            <td>Energy (Nail Frame)</td>
            <td>&mdash;</td>
            <td>Projects 1 and 2, scaled to 7 studs</td>
            <td>&asymp;7.4 Wh</td>
          </tr>
          <tr>
            <td>Fix Sheathing (time, energy, nails)</td>
            <td>&mdash;</td>
            <td>no records</td>
            <td>&asymp;4 min, &asymp;60 nails, &asymp;14 Wh (heuristic: 2 min and 30 nails a board, energy at Project 1&rsquo;s rate per nail)</td>
          </tr>
        </tbody>
      </table>
      <p>
        The time and energy forecasts scale each prior panel&rsquo;s steps, as in Project 2, to the two
        panels&rsquo; combined descriptors, 7 studs (4 and 3) and 2700mm of width, their number included: Project
        1&rsquo;s to about 11.4 min and 7.0 Wh, and Project 2&rsquo;s to about 12.5 min and 7.9 Wh, the forecast
        averaging the two.
      </p>
      <p>
        The pooled waste rate carries a spread, so the nail count has a distribution in the sense of Figure 3, centred near{' '}
        31. At <i>r</i> = 0.8, a tolerated risk of 20%, the forecast reads its 80th percentile, somewhat above the centre. Two panels cannot establish the
        spread, so the figure is left unstated. The
        other rows show only the centre, for brevity. The history is kept to two panels so the arithmetic can
        be followed by hand, and is not representative of the history a forecast would draw on in practice.
      </p>

      <h4>Project 3&rsquo;s contract</h4>
      <p>
        The fabricator&rsquo;s job is offered as one contract. Eligibility requires the fabricator qualification and an exposure floor, set on
        the panel node at 200m of panel width and checked at each step the panel necessitates. Fix Sheathing has a floor of its own, set on the
        sheathing node at 40 boards fixed, a board covering 1200mm of panel.
      </p>
      <table>
        <thead><tr><th>Contract</th><th>Fabricator&rsquo;s job</th></tr></thead>
        <tbody>
          <tr><td>Inputs</td><td>framing members, sheathing boards, fabrication drawing</td></tr>
          <tr><td>Outputs</td><td>two panels, one sheathed</td></tr>
          <tr><td>Forecasts</td><td>&asymp;31 nails, &asymp;11.9 min, &asymp;7.4 Wh (centres), excluding Fix Sheathing, which is given heuristically, as Project 3 notes</td></tr>
        </tbody>
      </table>
      <table>
        <thead>
          <tr><th rowSpan={2}>Step</th><th colSpan={2}>Agent 1</th><th colSpan={2}>Agent 2</th><th colSpan={2}>Agent 3</th></tr>
          <tr><th>Recorded</th><th>Credited</th><th>Recorded</th><th>Credited</th><th>Recorded</th><th>Credited</th></tr>
        </thead>
        <tbody>
          <tr><td>Mark Out</td><td>150m</td><td>0 &#10007;</td><td>120m</td><td>100m &#10003;</td><td>240m</td><td>0 &#10003;</td></tr>
          <tr><td>Lay Out</td><td>150m</td><td>0 &#10007;</td><td>120m</td><td>100m &#10003;</td><td>240m</td><td>0 &#10003;</td></tr>
          <tr><td>Nail Frame</td><td>150m</td><td>0 &#10007;</td><td>120m</td><td>100m &#10003;</td><td>240m</td><td>0 &#10003;</td></tr>
          <tr><td>Fix Sheathing</td><td>0</td><td>50 boards &#10003;</td><td>0</td><td>109 boards &#10003;</td><td>0</td><td>60 boards &#10003;</td></tr>
          <tr><td>Stack Panel</td><td>150m</td><td>0 &#10007;</td><td>120m</td><td>100m &#10003;</td><td>240m</td><td>0 &#10003;</td></tr>
          <tr><td><strong>Eligible</strong></td><td colSpan={2}>no</td><td colSpan={2}>yes</td><td colSpan={2}>yes</td></tr>
        </tbody>
      </table>
      <p>
        Agents 2 and 3 are eligible: Agent 1 has sheathed enough but framed too few panels, Agent 2 clears the
        panel floor only with exposure credited from a previous role, and Agent 3 clears it on recorded panels
        alone. All three agents&rsquo; sheathing predates the trace and is credited, so Fix Sheathing has no records
        to forecast from. The contract is offered to Agents 2 and 3, its forecasts read at <M>{"r"}</M>, the panels
        shown standing for their wider records, and Agent 2 claims it first.
      </p>

      
        <h4>Project 3 in progress</h4>
        <p>
          Agent 2 takes the contract. Once Mark Out and Lay Out are recorded, their times stand in for their
          forecasts, and the uncertainty in the job&rsquo;s time is that of the steps still to run. Progress within a
          step is read from the work itself. Three of the second panel&rsquo;s five framing members laid out puts Lay
          Out three-fifths of the way through its inputs, though not necessarily through its effort, and the nail gun
          records each nail it fires against the 31 forecast. Members and nails both tracking their expected use give
          more confidence than either alone. About a share <M>{"1 - r"}</M> of well-forecast steps run over by
          design, so one step&rsquo;s overrun signals little, and the job&rsquo;s forecast at <M>{"t"}</M>, from its
          recorded and remaining steps, shows whether the contract is at risk. Fix Sheathing gains its first records,{' '}
          <Rev minor>which begin to refine the heuristic, the fit relying on them more as further projects add to
          them</Rev>.
        </p>
      

      <h3>Patient care</h3>
      <p>
        The master covers, in principle, the whole of clinical practice, rooted at the patient, of
        which Figures 5 to 7 show a fragment around a single case. When a patient arrives at the emergency department, the triage nurse creates a specification for the
        patient, recording their age and weight. Establishing that the complaint is abdominal, the nurse selects the
        abdominal region beneath the patient and records the site and severity of the pain as its descriptors.{' '}
        That selection maps to an initial assessment by the emergency physician (Figure 5).
      </p>

      <Figure caption={<>An illustrative fragment of a master specification and master process for clinical care, drawn as in Figure 1, hatched steps having executed.</>}>
        <PatientMasterFigure stage={0} />
      </Figure>

      <p>
        Examining the patient, the physician localises the pain to the biliary tract and selects it. That selection necessitates a further step, an ultrasound to image the tract, and the physician&rsquo;s
        assessment extends to match (Figure 6).
      </p>

      <Figure caption={<>The physician&rsquo;s assessment selects the biliary node, which necessitates the ultrasound.</>}>
        <PatientMasterFigure stage={1} />
      </Figure>

      <p>
        The ultrasound identifies gallstones, selecting the issue beneath the biliary tract, which extends
        the process to the surgeon and the anaesthetist (Figure 7). Each finding deepens the selection and necessitates the next steps, so the process
        grows with the work rather than from a plan, its order inherited and the steps already done standing. For brevity the finding necessitates surgery directly, where
        an intervention node beneath it would hold alternatives such as watchful waiting. A negative scan would
        instead lead the physician to select a further candidate, the pancreas, say, so the number of
        investigations grows with the findings.
      </p>

      <Figure caption={<>Imaging selects the gallstone node, which necessitates the surgeon&rsquo;s and anaesthetist&rsquo;s steps; the two jobs interleave, the anaesthetised patient passing back to the surgeon.</>}>
        <PatientMasterFigure stage={2} />
      </Figure>

      <p>
        Each step is marked by the documentation filed at it (the triage and assessment notes, the imaging report, the anaesthetic record), from
        which its timing and findings are read, and the drugs it consumes by the medication administration
        record. The induction consumes a material, the anaesthetic
        drug, whose dose is recorded like any material quantity. Its outcome is measured not by time but by the
        largest fall in blood pressure after the drug is given. Eligibility gates the anaesthetist&rsquo;s job, and
        because cases vary widely (by weight, ASA grade and the like), exposure counted over comparable cases matters
        more here than raw case count.
      </p>

      <p>
        Executing the step, the anaesthetist draws on that history to set the dose. For this patient&rsquo;s
        descriptors, the prior cases that match relate the dose given, <span className="paper-todo">which joins the descriptors in the fit</span>, to the pressure drop that followed, showing
        which doses held blood pressure and which let it fall too far. The anaesthetist settles on a dose whose
        forecast drop, read at the tolerated risk, stays within a safe range (Figure 8). The fit is observational. The doses in the trace were chosen by clinicians for the patients in front of them,
        frailer patients receiving less, so the relation it shows is confounded by indication and cannot be read as
        the effect of a dose. Conditioning on age, weight and the ASA grade the anaesthetist assigns in preparing narrows this without removing it, so the
        forecast informs the anaesthetist&rsquo;s choice rather than setting it.
      </p>

      <Figure caption={<>The anaesthetist&rsquo;s induction forecast, drawn as in Figure 3, with the dose given against the fall in blood pressure for prior cases with matching descriptors. The dotted line is the safe limit, which the forecast at <M>{"r"}</M> stays beneath.</>}>
        <AnaesthesiaForecastFigure />
      </Figure>

      <p>
        Opening the field, the
        surgeon finds a stone in the common bile duct that the ultrasound missed, selecting a duct-clearance node. The node necessitates an exploration step for
        the surgeon and a further maintenance step for the anaesthetist, mid-procedure. The maintenance step joins a
        job already taken, so the contract is re-issued with it and the anaesthetist&rsquo;s exposure is checked
        there, the job being offered again to those eligible were the anaesthetist to fall short. Had the master
        instead mapped duct clearance to an ERCP before the operation, that step would come too late, feeding one
        already under way, the case Section 6 takes up. The
        update is not only structural: the newly selected node carries a descriptor, biliary obstruction found
        intraoperatively, which bears on the maintenance step. Reading it, the{' '}
        anaesthetist selects cisatracurium, which clears independently of the liver, in place of the default, a
        choice of material made at execution rather than fixed by the mapping. Nothing returns to the
        emergency physician.
      </p>
    </>
  );
}
