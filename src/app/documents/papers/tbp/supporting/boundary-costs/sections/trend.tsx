import { Cite, Figure } from '@/components/paper';

const INDUSTRY: [number, number, number, number, number][] = [
  // year, trade, FIRE less owner-occupied housing, owner-occupied housing, trade and FIRE less housing
  [1947, 15.8, 7.9, 2.6, 23.8],
  [1957, 14.1, 8.7, 4.5, 22.8],
  [1967, 14.3, 9.2, 5.1, 23.5],
  [1977, 14.4, 10.1, 4.9, 24.6],
  [1987, 13.3, 12.2, 5.7, 25.5],
  [1997, 13.0, 12.4, 6.4, 25.4],
  [2007, 11.9, 12.9, 6.9, 24.8],
  [2017, 12.0, 13.9, 6.7, 25.9],
  [2025, 12.2, 15.2, 7.2, 27.4],
];

const PAY: [number, number, number, number, number][] = [
  // year, services, sales, management, the work itself; sectors outside trade, FIRE and transport
  [2004, 23.3, 2.9, 10.9, 62.9],
  [2009, 23.8, 2.7, 10.9, 62.6],
  [2014, 24.5, 2.7, 11.7, 61.0],
  [2019, 24.0, 2.6, 12.3, 61.0],
  [2025, 24.3, 2.4, 14.4, 58.9],
];

const TOTAL: [number, number, number, number, number, number][] = [
  // year, governance, trade and FIRE less housing, freight, the organisation before the work, between client and
  // production
  [2004, 3.0, 25.0, 2.2, 25.9, 56.1],
  [2009, 3.5, 23.9, 2.1, 26.4, 55.9],
  [2014, 2.9, 25.5, 2.2, 27.0, 57.7],
  [2019, 2.9, 25.9, 2.4, 26.8, 58.0],
  [2025, 2.8, 27.4, 2.4, 27.7, 60.2],
];

const f = (x: number) => x.toFixed(1);

export function Trend() {
  return (
    <>
      <h2>Trend</h2>
      <p>
        <strong>Trade and FIRE.</strong> Trade and FIRE together rose from 26% of gross domestic
        product in 1947 to 35% in 2025, but more than half of the rise is owner-occupied housing. Less housing, the
        band rose from 24% to 27%, most of it since 2007 (Table 2). Its make-up changed more than its size: finance,
        insurance and business real estate nearly doubled, while trade fell by a quarter as selling grew cheaper.
      </p>
      <Figure table caption={<>Value added of trade and FIRE, United States, % of gross domestic product.</>}>
        <table>
          <thead>
            <tr><th>Year</th><th>Trade</th><th>FIRE less housing</th><th>Owner-occupied housing</th><th>Band</th></tr>
          </thead>
          <tbody>
            {INDUSTRY.map(([y, ...v]) => <tr key={y}><td>{y}</td>{v.map((x, i) => <td key={i}>{f(x)}</td>)}</tr>)}
          </tbody>
        </table>
      </Figure>
      <p>
        <strong>The organisation.</strong> Outside trade, FIRE and transport, the work itself fell from 63% of pay in
        2004 to 59% in 2025 (Table 3). Management rose from 11% to 14%, while services held near 24% and sales fell
        slightly.
      </p>
      <Figure table caption={<>Shares of pay by occupation in the sectors outside trade, FIRE and transport, United States, %. Employment times mean annual wage.</>}>
        <table>
          <thead>
            <tr><th>Year</th><th>Services</th><th>Sales</th><th>Management</th><th>The work itself</th></tr>
          </thead>
          <tbody>
            {PAY.map(([y, ...v]) => <tr key={y}><td>{y}</td>{v.map((x, i) => <td key={i}>{f(x)}</td>)}</tr>)}
          </tbody>
        </table>
      </Figure>
      <p>
        <strong>The whole.</strong> Combined, the share between client and production rose from 56% in 2004 to 60%
        in 2025 (Table 4). The rise came after 2009, mostly in trade and FIRE and in management. Governance rose from 1.9% of gross domestic product in 1959 to 3.0% in 2007, and was 2.8% in 2025.
      </p>
      <Figure table caption={<>Share of cost between client and production, United States, %.</>}>
        <table>
          <thead>
            <tr><th>Year</th><th>Governance</th><th>Trade and FIRE less housing</th><th>Freight</th><th>Services, sales and management</th><th>Between client and production</th></tr>
          </thead>
          <tbody>
            {TOTAL.map(([y, ...v]) => <tr key={y}><td>{y}</td>{v.map((x, i) => <td key={i}>{f(x)}</td>)}</tr>)}
          </tbody>
        </table>
      </Figure>
      <p>
        <strong>The longer run.</strong> Measured by industry and by occupation together, the transaction sector of
        the United States rose from about a quarter of gross national product in 1870 to 47% in 1970{' '}
        <Cite id="wallis1986" />. Its definition is wider than Figure 1&rsquo;s, taking in the transaction occupations
        of every industry.{' '}
        <span className="paper-unchecked">From 1860 to 2015, administration, business, financial and legal
        occupations rose from about 1% of employment to 16%, and office work from under 1% to 12%</span>{' '}
        <Cite id="clevelandfed2019" />. Most of the growth in the cost of dealing came before 2000 and took place inside
        firms, in occupations, rather than in trade and FIRE.
      </p>
    </>
  );
}
