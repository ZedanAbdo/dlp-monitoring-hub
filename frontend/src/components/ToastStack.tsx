type Toast = {
  id: number;
  tone: "success" | "error";
  title: string;
  message: string;
};

type ToastStackProps = {
  toasts: Toast[];
  onDismiss: (id: number) => void;
};

function ToastStack({ toasts, onDismiss }: ToastStackProps) {
  return (
    <div className="toast-stack" aria-live="polite" aria-atomic="true">
      {toasts.map((toast) => (
        <div key={toast.id} className={`toast toast-${toast.tone}`}>
          <div>
            <strong>{toast.title}</strong>
            <p>{toast.message}</p>
          </div>
          <button type="button" className="secondary-button" onClick={() => onDismiss(toast.id)}>
            Dismiss
          </button>
        </div>
      ))}
    </div>
  );
}

export type { Toast };
export default ToastStack;
