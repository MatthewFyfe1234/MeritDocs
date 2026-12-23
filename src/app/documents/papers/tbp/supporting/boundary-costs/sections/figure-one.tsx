import { Figure } from '@/components/paper';

export function FigureOne() {
  return (
    <>
      <h2>Figure 1</h2>
      <p>
        Three bands lie between client and organisation (Table 1). Governance, on the narrow definition, is 2.8% of
        gross domestic product in 2025. Trade and FIRE, less owner-occupied housing, is 12.2% plus 22.4%, less 7.2%,
        or 27.4%. Freight is 2.4%. The remainder, 67.4%, is the organisation, divided in proportion to pay by
        occupation in May 2025 in the sectors outside trade, FIRE and transport.
      </p>
      <p>
        Pay shares taken over all sectors would count the staff of trade, FIRE and freight twice, once in their own
        bands and again in the occupational bands. Most sales occupations, retail salespeople and cashiers among them,
        work in trade, and many office, business and financial occupations work in finance and insurance. Over all
        sectors, sales is 6.8% of pay and the work itself 53.1%; outside trade, FIRE and transport, sales is 2.4% and
        the work itself 58.9%. Sales is too small a share to draw apart and is shown with services. The staff of
        governance cannot be separated in this way and remain in the pay shares.
      </p>
      <Figure table caption={<>Bands of a unit of cost paid by the client, United States, 2025, %, as drawn in the paper&rsquo;s Figure 1, which combines services and sales.</>}>
        <table>
          <thead>
            <tr><th>Band</th><th>Share</th></tr>
          </thead>
          <tbody>
            <tr><td>Governance</td><td>2.8</td></tr>
            <tr><td>Trade, finance, insurance and real estate</td><td>27.4</td></tr>
            <tr><td>Freight</td><td>2.4</td></tr>
            <tr><td>Services</td><td>16.4</td></tr>
            <tr><td>Sales</td><td>1.6</td></tr>
            <tr><td>Management</td><td>9.7</td></tr>
            <tr><td>The work itself</td><td>39.8</td></tr>
            <tr><td>Between client and production</td><td>60.2</td></tr>
          </tbody>
        </table>
      </Figure>
    </>
  );
}
