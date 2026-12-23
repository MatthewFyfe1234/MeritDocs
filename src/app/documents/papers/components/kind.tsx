/** A definition's kind, beside its symbol: given (the domain's, before any project), recorded (written as projects
    are executed) or derived (computed from these). Small caps in grey, so it reads apart from the maths. */
export const Kind = ({ k }: { k: 'given' | 'recorded' | 'derived' }) => (
  <span style={{ fontVariant: 'small-caps', color: '#888', fontWeight: 400 }}>{k}</span>
);
