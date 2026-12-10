import { M, Rev } from '@/components/paper';

// Notation used in Section 3, grouped as the definitions run. Kept in step with the model-symbols sticknote.
const groups: [string, [string, string][]][] = [
  ['Structure', [
    ['s,\\ N_s', 'a step, the steps'],
    ['F(s)', 'the tool functions a step requires'],
    ['G = (N_s, A_{sp})', 'the master process: its steps and step products'],
    ['e,\\ \\mathrm{src}(e),\\ \\mathrm{tgt}(e)', 'a product, its source and target'],
    ['\\star', 'the terminal, outside the process at either end'],
    ['m,\\ y', 'a metric, its value'],
    ['j,\\ N_j,\\ J', 'a job, the jobs, the grouping of steps into jobs'],
    ['T = (N, A)', 'the master specification: its nodes and parent-child relations'],
    ['x,\\ \\hat{x}', 'a node, an instance of it'],
    ['d,\\ D_x', 'a descriptor, a node\u2019s descriptors'],
    ['\\hat{T},\\ \\hat{T}\'', 'the selection, an extended selection'],
    ['\\mu', 'the mapping from nodes to steps'],
    ['N_{\\hat{T}},\\ A_{\\hat{T}},\\ G_{\\hat{T}}', 'the project\u2019s steps, products and process'],
    ['u \\rightsquigarrow v', 'a path from u to v through steps outside the project in v\u2019s job'],
    ['w,\\ g,\\ a', 'a material, a tool, an agent'],
    ['\\mathrm{Qual}', 'qualifications: an agent\u2019s jobs, a tool\u2019s functions'],
  ]],
  ['Records and forecasts', [
    ['\\tau,\\ i', 'the trace, a project'],
    ['\\bot', 'unrecorded'],
    ['c,\\ \\varnothing', 'a context, the empty context'],
    ['n_c(s),\\ n_c^{\\tau}(s),\\ \\tilde{n}_c(s)', 'exposure, its extent in the trace, exposure credited by hand'],
    ['n_a(s),\\ n_{c,d}(s)', 'an agent\u2019s experience, exposure measured in a descriptor'],
    ['P_c(s)', 'the projects whose records at a step name a context'],
    ['\\lambda_{x,d}', 'a floor set on a node\u2019s descriptor'],
    ['\\mathrm{Elig}(j)', 'the agents eligible for a job'],
    ['y_m(s),\\ y_m(s, i)', 'a step\u2019s value, its value recorded in project i'],
    ['y_m(e),\\ \\psi_{m,e}', 'a product\u2019s value, the function giving it'],
    ['D(s, i),\\ D(e, i)', 'the values of the descriptors bearing on a step, on a product'],
    ['\\theta,\\ \\mathcal{F}_m', 'the descriptors\u2019 effect, the distribution of a metric\u2019s value'],
    ['I_c(s, m),\\ R', 'the projects a step\u2019s forecast draws on, the points they give'],
    ['\\mathrm{fit}(R)', 'a fit over the points'],
    ['r,\\ Q_r', 'the quantile level, the r-percentile'],
    ['\\mathrm{forecast}(s, m, r, c)', 'a step\u2019s forecast, read at r in context c'],
  ]],
  ['Accumulation and contracts', [
    ['X_m(S, E)', 'a total over steps and products'],
    ['X_m^S(v),\\ X_m^S(e),\\ X_m(\\star)', 'accumulated through a step, at a product, the project\u2019s'],
    ['\\otimes_m,\\ \\oplus_m', 'extending along a path, merging where paths converge'],
    ['\\mathrm{ord}(v)', 'the steps ordered before v in its job'],
    ['S_j,\\ \\mathrm{in}(j),\\ \\mathrm{out}(j),\\ F(j)', 'a job\u2019s steps, inputs, outputs and tool functions'],
    ['C(j),\\ \\varphi(j)', 'a contract, its forecasts'],
  ]],
  ['Execution and project', [
    ['t,\\ \\hat{T}_t,\\ K_t', 'a time, the selection at t, the steps complete by t'],
    ['y_m^{t}(s),\\ X_m^{t}', 'a step\u2019s value at t, accumulated at t'],
    ['\\mathrm{Project}_i', 'a project\u2019s selection, contracts with the agents they bind, and records'],
    ['a_j', 'the agent a contract binds, unrecorded until taken'],
  ]],
];

export function Appendix() {
  return (
    <Rev block>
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
    </Rev>
  );
}
