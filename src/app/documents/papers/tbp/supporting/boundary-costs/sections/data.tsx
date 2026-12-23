import { Cite } from '@/components/paper';

export function Data() {
  return (
    <>
      <h2>Data and definitions</h2>
      <p>
        <strong>Value added by industry.</strong> The Bureau of Economic Analysis publishes each industry&rsquo;s value
        added as a share of gross domestic product, annually from 1997 <Cite id="bea2026" />, and restates 1947 to
        1997 on the same industry classification <Cite id="bea2011history" />. Trade is wholesale and retail trade.
        FIRE is finance, insurance, real estate, rental and leasing.
      </p>
      <p>
        <strong>Owner-occupied housing.</strong> Real estate includes the rent that owner-occupiers are imputed to
        pay themselves, which involves no transaction. Its gross value added (owner-occupied nonfarm housing) is
        published in the national accounts <Cite id="bea2026housing" /> and subtracted from FIRE throughout.
      </p>
      <p>
        <strong>Freight.</strong> The value added of the transport industries that move or hold goods (rail, water,
        truck and pipeline transport, warehousing and storage, and other transport and support activities, mainly
        couriers and freight support) <Cite id="bea2026" />. Air and transit are left out as mainly passenger travel.
      </p>
      <p>
        <strong>Governance.</strong> Government current expenditure by function <Cite id="bea2026government" />, from
        1959. The narrow definition used here takes the functions that set, check and enforce the terms of dealing:
        executive and legislative, tax collection and financial management, police, law courts, prisons, and general
        economic and labour affairs. Defence, interest, education, health and income security are left out.
      </p>
      <p>
        <strong>Pay by occupation.</strong> Occupational Employment and Wage Statistics by industry sector{' '}
        <Cite id={['bls2026', 'blsoews']} />, from 2004. Pay for a major group in a sector is its employment times
        its mean annual wage. The organisation&rsquo;s shares are taken over the sectors outside trade, FIRE and
        transport, whose staff are already counted in the bands between client and organisation. Transport is left
        out whole, passenger travel included, since pay by sector does not separate it. The groups are services (business and financial operations, computer and mathematical, legal, and office
        and administrative support), sales, management, and the work itself (all others).
      </p>
    </>
  );
}
