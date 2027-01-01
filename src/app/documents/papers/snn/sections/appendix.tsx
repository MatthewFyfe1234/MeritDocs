import { Figure } from '@/components/paper';
import { LayersFigure, WeightsFigure } from '../figures';

export function Appendix() {
  return (
    <>
      <h2>Appendix A. Correspondence</h2>
      <Figure caption={<span className="paper-todo">The master process of Figure 1 drawn in layers, as a neural network. Each step stands one layer after the furthest of the steps it follows, with the need&rsquo;s nodes as the inputs and the cake as the output. An arc spanning layers, as from Whip to Spread, passes those between, as a skip connection does. Filled parts are chosen and faded ones not called for, as in Figure 1. Spread, outlined in bold, is the step whose weights the next figure shows.</span>}>
        <LayersFigure />
      </Figure>
      <p className="paper-todo">Table: each SPD term and its network counterpart.</p>
      <Figure caption="A step&rsquo;s weights. The network lies on the floor: Spread, the sponge&rsquo;s diameter from the need, and the sponge it draws on from Cool. Height is Spread&rsquo;s time. Each input&rsquo;s ribbon rises to its share of the time, its weight times its value, and the shares stack with the fit&rsquo;s constant into the forecast. Numbers are illustrative.">
        <WeightsFigure />
      </Figure>
    </>
  );
}
