import { titleCase } from "../lib/format";

type StatusBadgeProps = {
  value: string;
  variant?: "status" | "risk" | "severity";
};

function StatusBadge({ value, variant = "status" }: StatusBadgeProps) {
  const className = `badge badge-${variant} badge-${value.replace(/_/g, "-")}`;
  return <span className={className}>{titleCase(value)}</span>;
}

export default StatusBadge;
