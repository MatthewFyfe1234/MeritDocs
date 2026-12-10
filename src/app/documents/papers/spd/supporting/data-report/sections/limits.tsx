import { LIMITS } from '../dataset';

export function Limits() {
  return (
    <>
      <h2>Limits</h2>
      <p>
        Some of the data and some of how it was tested, qualify what the findings show. Each
        applies only where a source does what it names, and is coded here for the sources&rsquo; reports to cite.
      </p>
      <ul>
        {(Object.entries(LIMITS) as [string, readonly [string, string]][]).map(([id, [name, text]]) => (
          <li key={id}><strong>{id}, {name}.</strong> {text}</li>
        ))}
      </ul>
    </>
  );
}
