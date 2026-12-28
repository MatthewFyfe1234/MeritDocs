export function Introduction() {
  return (
    <>
      <h2>Introduction</h2>
      <p>
        Running production involves estimating the work, then planning and assigning it. Improving it involves
        finding where it falls short, trying something better and spreading what works. Sustaining it involves
        keeping those who do the work aligned, and their practice open to change, as the organisation grows and ages.
        Each is given its own people, systems and records, while drawing on similar information about how the work is
        done, how well it is done by each measure and the range across those who do it.
      </p>
      <p className="paper-todo">
        Optimisation, innovation and diffusion each depend on measuring process against chosen metrics. Those
        measurements first guide where there is potential to improve a system, second inform if a change made had the
        desired effect and third inform if those changes are being adopted throughout a workforce. The same measurements show where production worsens: where what is learned is
        lost, where work fragments with complexity, and where organisations stiffen with scale and age. Within a single
        party, those measurements are confounded: scale, staff, methods and markets change together, so the effect of
        any one change is hard to separate.
      </p>
      <p className="paper-todo">
        Optimisation problems such as drawing out workers&rsquo; best effort or reducing waste are settled by judgement
        rather than measured contribution. Innovation is counted by its inputs and announcements, rather than directed
        to where it is needed and judged by what it achieves. New methods are hard to prove and slow to spread. Each
        lacks a shared record of what work contributes.
      </p>
      <p className="paper-todo">
        A product is intrinsically linked to the process that delivers it. Through executing that process, lessons are
        learned and experience is gained.
      </p>
      <p>
        In Stigmergic Neural Networks (SNN), the running of production and its improvement both emerge from the same
        data, structured around a process network that learns from the records of the work. Estimation, planning, forecasting and
        control are outputs of the network, in response to a <em>need</em> as its input. Delivery is stigmergic, as
        agents select their own work from the network. Improvement is stigmergic in the same way. The network is open
        to those who deliver the work, and shows them where the frontier challenges lie as priorities shift, for them
        to respond to. A form of artificial immune system keeps the process from deteriorating as it evolves.
      </p>
      <p>
        The architecture of a neural network is usually settled by trial and error. Here it represents a real process,
        so its units are steps, linked by the products passed between them. The need is defined within a template of what can be
        delivered, and activates only the steps it calls for. Values such as time and cost pass forward along the
        links, combined where products meet and extended by each step. Because the records follow those links, they
        show how one step affects another, which separate records cannot. The architecture grows as innovations add new
        options, each bringing steps of its own.
      </p>
      <p>
        Training from execution tunes the relationships between <em>descriptors</em> of the need and the metrics of its
        delivery. These are first formed by hand, then adjusted from each step&rsquo;s own records with a human in the
        loop. Improvement changes the network itself, or the resources that deliver its steps, such as skills, tools
        and equipment.
      </p>
      <p>
        The process, with the data recorded against it, is the network&rsquo;s output and also a reference for those who
        do the work. It serves as a guide to how work is done, a benchmark of what good performance looks like and a
        directory of who does each step best, and with which tools and materials. What counts as best depends on the{' '}
        <em>priorities</em> each need carries, such as time, cost or carbon. Forecasts of the materials each need will
        use also inform the stock to hold.
      </p>
      <p>
        The conceptual contribution is that a domain&rsquo;s functions, running production, improving it and
        sustaining it, can be brought into one model, with its process represented as a neural network at the core.
        The technical contributions follow from this.
      </p>
      <div className="paper-todo">
        <ol>
          <li>
            <strong>Architecture that grows with its input and its methods.</strong> Networks that grow usually add
            units for capacity or for a new task. Here a new option extends the option space, with the steps that
            deliver it, and an innovation adds a variant beside the steps already there, so what other steps have
            learned is untouched.
          </li>
          <li>
            <strong>Local training.</strong> Each step learns from its own records, as its metrics are recorded
            against it, so no error is passed back through the network.
          </li>
          <li>
            <strong>Forecasts carried through the network.</strong> Each step&rsquo;s forecast is a distribution, and
            accumulation carries it forward for each metric, each combined its own way, so the whole is forecast from
            its steps.
          </li>
          <li>
            <strong>Process chosen by priorities.</strong> Each query carries its own priorities, so one network
            returns a different process for the same product under each.
          </li>
          <li>
            <strong>Improvement as a by-product.</strong> The evidence for optimisation and innovation is recorded in
            the normal running of the work, each execution with its context, so each party can read where
            optimisation is possible and whether a new method holds in others&rsquo; work.
          </li>
          <li>
            <strong>White box by construction.</strong> Every unit and weight has a meaning before training, so nothing
            has to be recovered afterwards.
          </li>
        </ol>
      </div>
      <p className="paper-todo">
        How SNN builds on SPD and takes the crediting of innovation from TBP.
      </p>
      <p>
        Section 2 positions SNN against prior work. Section 3 gives the model, including how it learns, and Section 4
        works <span className="paper-todo">two examples</span>. Section 5 evaluates the model, Section 6 discusses its implications and limitations, and
        Section 7 concludes.
      </p>
    </>
  );
}
