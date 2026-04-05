type StatePanelProps = {
  title: string;
  message: string;
  tone?: "info" | "error";
};

function StatePanel({ title, message, tone = "info" }: StatePanelProps) {
  return (
    <div className={`state-panel ${tone}`}>
      <strong>{title}</strong>
      <p>{message}</p>
    </div>
  );
}

export default StatePanel;
