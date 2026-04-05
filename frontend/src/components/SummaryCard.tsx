type SummaryCardProps = {
  label: string;
  value: string | number;
  tone?: "default" | "danger" | "warning";
  helper?: string;
};

function SummaryCard({ label, value, tone = "default", helper }: SummaryCardProps) {
  return (
    <article className={`summary-card tone-${tone}`}>
      <span className="summary-label">{label}</span>
      <strong className="summary-value">{value}</strong>
      {helper ? <span className="summary-helper">{helper}</span> : null}
    </article>
  );
}

export default SummaryCard;
