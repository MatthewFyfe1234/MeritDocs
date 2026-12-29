import { M } from '@/components/paper';

// Notation used in Section 3, grouped as the definitions run. Kept in step with the model-symbols sticknote.
const groups: [string, [string, string][]][] = [
  ['Domain', [
    ['s,\\ N_s', 'a step, the steps'],
    ['\\mathrm{Qual}_c(s)', 'the qualifications a step requires of a context'],
    ['G = (N_s, A_p)', 'the master process: its steps and products'],
    ['e,\\ \\mathrm{src}(e),\\ \\mathrm{tgt}(e)', 'a product, its source and target'],
    ['P(s)', 'the metrics of the products a step draws on'],
    ['\\star', 'the terminal, outside the process at either end'],
    ['m,\\ y,\\ N_m', 'a metric, its value, the metrics'],
    ['j,\\ N_j,\\ J', 'a job, the jobs, the grouping of steps into jobs'],
    ['T = (N, A)', 'the master specification: its nodes and parent-child relations'],
    ['x,\\ \\hat{x}', 'a node, an instance of it'],
    ['d,\\ D_x', 'a descriptor, a node\u2019s descriptors'],
    ['\\mu', 'the mapping from nodes to steps'],
    ['a,\\ g,\\ w', 'an agent, a tool, a material'],
  ]],
  ['Selection and derivation', [
    ['\\hat{T}', 'the selection'],
    ['r', 'the risk level'],
    ['N_{\\hat{T}},\\ A_{\\hat{T}},\\ G_{\\hat{T}}', 'the project\u2019s steps, products and process'],
    ['u \\rightsquigarrow v', 'a path from u to v through steps outside the project in v\u2019s job'],
    ['\\hat{T}\'', 'an extended selection'],
  ]],
  ['Records', [
    ['\\tau,\\ i', 'the trace, a project'],
    ['\\ell', 'a place'],
    ['\\bot', 'unrecorded'],
    ['c,\\ c_0', 'a context, the empty context'],
    ['n_c(s),\\ n_c^{\\tau}(s),\\ \\tilde{n}_c(s)', 'exposure, its extent in the trace, exposure credited by hand'],
    ['n_a(s),\\ n_{c,d}(s)', 'an agent\u2019s experience, exposure measured in a descriptor'],
    ['I_c(s)', 'the projects whose records at a step name a context'],
  ]],
  ['Learning and forecasting', [
    ['I_c(s, m),\\ R', 'the projects a step\u2019s fit is refined on, the points they give'],
    ['\\mathrm{fit}(R)', 'a fit over the points'],
    ['\\theta,\\ \\mathcal{F}_m', 'the weights, the distribution of a metric\u2019s value'],
    ['y_m(s),\\ y_m(s, i)', 'a step\u2019s value, its value recorded in project i'],
    ['y_m(e)', 'a product\u2019s value'],
    ['D(s, i),\\ P(s, i)', 'the values at a step of the descriptors bearing on a metric, of the metrics drawn on'],
    ['Q_r', 'the r-percentile'],
    ['\\mathrm{forecast}(s, m, r, c)', 'a step\u2019s forecast, read at r in context c'],
    ['X_m(S, E)', 'a total over steps and products'],
    ['X_m^S(v),\\ X_m^S(e),\\ X_m(\\star)', 'accumulated through a step, at a product, the project\u2019s'],
    ['\\otimes_m,\\ \\oplus_m', 'extending along a path, merging where paths converge'],
    ['\\mathrm{ord}(v)', 'the steps ordered before v in its job'],
  ]],
  ['Delivery', [
    ['\\lambda_{x,d}', 'a floor set on a node\u2019s descriptor'],
    ['\\mathrm{Elig}(j)', 'the agents eligible for a job'],
    ['S_j,\\ \\mathrm{in}(j),\\ \\mathrm{out}(j),\\ \\mathrm{Qual}(j)', 'a job\u2019s steps, inputs, outputs and qualifications'],
    ['C(j),\\ \\varphi(j)', 'a contract, its forecasts'],
    ['t,\\ \\hat{T}_t,\\ K_t', 'a time, the selection at t, the steps complete by t'],
    ['y_m^{t}(s),\\ X_m^{t}', 'a step\u2019s value at t, accumulated at t'],
    ['\\mathrm{Project}_i', 'a project\u2019s selection, contracts with the agents they bind, and records'],
    ['a_j', 'the agent a contract binds, unrecorded until taken'],
  ]],
];

export function Appendix() {
  return (
    <section className="paper-bibliography">
      <h2>Appendix A. Notation</h2>
      {/* Allowed to split across pages, so it starts beneath what precedes it rather than on a fresh page */}
      <table style={{ breakInside: 'auto' }}>
        <thead>
          <tr><th>Symbol</th><th>Meaning</th></tr>
        </thead>
        <tbody>
          {groups.map(([group, rows]) => [
            <tr key={group}><td colSpan={2}><strong>{group}</strong></td></tr>,
            ...rows.map(([sym, meaning]) => (
              <tr key={sym}><td><M>{sym}</M></td><td>{meaning}</td></tr>
            )),
          ])}
        </tbody>
      </table>
    </section>
  );
}
