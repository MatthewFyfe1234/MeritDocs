import { Cite } from '@/components/paper';

export function Comparison() {
  return (
    <>
      <h2>Other countries</h2>
      <p>
        Wallis and North&rsquo;s method has been applied elsewhere, each study combining transaction industries with
        transaction occupations in other industries <Cite id="wang2003" />.{' '}
        <span className="paper-unchecked">The transaction sector of Australia rose from 32% of gross domestic product in
        1911 to 60% in 1991 <Cite id="dollery1998" />, that of Argentina from 25% in 1930 to 35% in 1980 and 1990,
        and that of Bulgaria from about 37% in 1997 to over 52% in 2003 <Cite id="chobanov2007" />.</span> In each
        the share grew. Their definitions are wider than Figure 1&rsquo;s, so their levels are not directly comparable
        with the 60% found here.
      </p>
      <p>
        The trade and FIRE band alone can be compared across countries from national accounts, which every country
        publishes by the same classification. Pay by occupation is rarely published on a comparable basis, so the
        organisation&rsquo;s bands cannot be compared directly.
      </p>
    </>
  );
}
