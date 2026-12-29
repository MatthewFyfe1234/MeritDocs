import { Figure } from '@/components/paper';
import { WeightsFigure } from '../figures';

export function Appendix() {
  return (
    <>
      <h2>Appendix A. Correspondence</h2>
      <p className="paper-todo">Table: each SPD term and its network counterpart.</p>
      <Figure caption="A step&rsquo;s weights. The network lies on the floor: Spread, the sponge&rsquo;s diameter from the need, and the sponge it draws on from Cool. Height is Spread&rsquo;s time. Each input&rsquo;s ribbon rises to its share of the time, its weight times its value, and the shares stack with the fit&rsquo;s constant into the forecast. Numbers are illustrative.">
        <WeightsFigure />
      </Figure>
    </>
  );
}
