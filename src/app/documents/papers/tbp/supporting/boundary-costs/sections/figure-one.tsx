import { Figure } from '@/components/paper';

export function FigureOne() {
  return (
    <>
      <h2>Figure 1</h2>
      <p>
        The band between client and organisation is trade and FIRE, less owner-occupied housing: 12.2% plus 22.4%,
        less 7.2%, or 27.4% of gross domestic product in 2025. Subtracting owner-occupied housing lowered the band
        from 34.7%. The remainder, 72.6%, is the organisation, divided in proportion to pay by occupation in May 2025
        in the sectors outside the first band.
      </p>
      <p>
        Pay shares taken over all sectors would count the staff of trade and FIRE twice, once in the first band and
        again in the occupational bands. Most sales occupations, retail salespeople and cashiers among them, work in
        trade, and many office, business and financial occupations work in finance and insurance. Over all sectors,
        sales is 6.8% of pay and the work itself 53.1%; outside the first band, sales is 2.3% and the work itself
        59.5%. Sales is too small a share to draw apart and is shown with services.
      </p>
      <p>
        Governance, on the narrow definition, is 2.8% of gross domestic product. Its own staff are already counted in
        the occupational bands, so its addition is taken from the organisation before the bands are divided, and it
        adds 1.6 points (Table 1). Figure 1 does not draw it.
      </p>
      <Figure table caption={<>Bands of a unit of cost paid by the client, United States, 2025, %. The first column is the paper&rsquo;s Figure 1.</>}>
        <table>
          <thead>
            <tr><th>Band</th><th>Figure 1</th><th>With governance</th></tr>
          </thead>
          <tbody>
            <tr><td>Trade, finance, insurance and real estate</td><td>27.4</td><td>27.4</td></tr>
            <tr><td>Governance</td><td>&ndash;</td><td>2.8</td></tr>
            <tr><td>Services</td><td>17.5</td><td>16.9</td></tr>
            <tr><td>Sales</td><td>1.7</td><td>1.6</td></tr>
            <tr><td>Management</td><td>10.2</td><td>9.8</td></tr>
            <tr><td>The work itself</td><td>43.2</td><td>41.6</td></tr>
            <tr><td>Between client and production</td><td>56.8</td><td>58.4</td></tr>
          </tbody>
        </table>
      </Figure>
    </>
  );
}
