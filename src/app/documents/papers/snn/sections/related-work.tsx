import { Cite } from '@/components/paper';

export function RelatedWork() {
  return (
    <>
      <h2>Related work</h2>
      <p className="paper-todo">
        Still to cover: conditional computation; mixture of experts; neuroevolution; evolutionary economics (Nelson
        and Winter); complex adaptive systems; learning with several objectives. End with the position the network
        occupies: each property has precedent, and what is new is that input space and architecture extend together,
        the combination, and its application to production.
      </p>
      <p>
        <strong>Algebraic path problems</strong> generalise shortest paths to any semiring, so that one algorithm
        computes totals, longest paths or reliabilities on a weighted directed acyclic graph{' '}
        <Cite id={['mohri2002', 'baras2010']} />. The critical path method is its (max,+) instance for project
        duration <Cite id="kelley1959" />. Accumulation in the model is this computation, applied per metric.
      </p>
      <p>
        <strong>Algorithms as network layers.</strong> Dynamic programming has been made differentiable by smoothing
        the maximum <Cite id="mensch2018" />, (max,+) operations have been used as attention{' '}
        <Cite id="hashemi2025" />, belief propagation has been generalised to a learned operator{' '}
        <Cite id="kuck2020" />, and layers have been defined by optimisation problems, under the name deep declarative
        networks <Cite id="gould2022" />. These embed an algorithm in a network trained end to end by
        backpropagation. In the model the structure is declared by people and each unit learns only from its own
        records.
      </p>
      <p>
        <strong>Declared structure.</strong> Knowledge-based networks map a domain theory into a network&rsquo;s
        topology and initial weights, then refine it with data <Cite id="towell1994" />. Bayesian networks combine a
        structure given by experts with parameters learned from data. Under complete data each node&rsquo;s
        parameters can be updated independently, and sequentially as cases arrive <Cite id="heckerman1999" />.
        Influence diagrams add decisions and value, and their specification may be divided among people{' '}
        <Cite id="howard2005" />. The model shares this combination of declared structure with local, sequential
        learning. It differs in that the structure is selected afresh by each input from an open specification.
      </p>
      <p>
        <strong>Process mining</strong> learns from the event logs of business processes. Predictive monitoring
        forecasts a case&rsquo;s outcome from historical traces <Cite id="teinemaa2019" />, prescriptive monitoring
        recommends interventions against one or more performance indicators <Cite id="kubrak2022" />, and resource
        allocation assigns work to resources <Cite id="pufahl2025" />. Its records are one organisation&rsquo;s logs
        of a discovered or modelled process. In the model the trace is shared across organisations, the process is
        selected from a specification, and innovation changes the process itself.
      </p>
      <p>
        <strong>Stigmergy in neural networks</strong> has been used to add time to a neuron&rsquo;s dynamics, with
        connections strengthened as they are stimulated <Cite id="galatolo2018" />, and as the memory of a recurrent
        network, where deposits and removals reinforce or weaken each other <Cite id="galatolo2019" />. Here stigmergy is coordination
        among agents through the trace their work leaves.
      </p>
      <p className="paper-todo">
        <strong>Continual and online learning</strong>: continual (lifelong) learning and its central problem, catastrophic forgetting, where new training overwrites
        old in shared weights (McCloskey and Cohen 1989; Kirkpatrick et al. 2017, elastic weight consolidation; Parisi
        et al. 2019, review). Online learning, from each example as it arrives, and concept drift (Gama et al. 2014,
        survey). The network is trained throughout its use, from a declared,
        hand-seeded start, and avoids forgetting by construction: fits are separate per step and the trace keeps every
        record, so memory is the trace, not the weights; drift is handled by weighting recent records step by step.
        Networks that grow: cascade-correlation adds units one at a time and freezes each unit&rsquo;s input weights,
        with no error propagated back through the network (Fahlman and Lebiere 1990); progressive networks add a
        column per new task and freeze earlier ones, so are immune to forgetting (Rusu et al. 2016). Both grow when
        the network needs capacity or meets a new task. Here the architecture extends with the specification: a new
        option brings its own steps and existing fits are untouched, so input space and architecture extend together.
        All sources checked; entries in references.json.
      </p>
      <p>
        <strong>Stigmergic Project Delivery</strong> (SPD) is closely related. It derives a project&rsquo;s process from a
        specification and forecasts from an attributed trace. Many implementation choices at the project level, such
        as contracts, eligibility and control during execution, are best deferred to it.{' '}
        <span className="paper-todo">[Cite SPD: no reference entry yet.]</span>
      </p>
    </>
  );
}
