import type { ApiErrorBody } from '@/client/types';

type Props = {
  error: ApiErrorBody | string | null;
  onDismiss?: () => void;
};

export function ErrorBanner({ error, onDismiss }: Props) {
  if (!error) return null;
  const message = typeof error === 'string' ? error : error.message;
  const code = typeof error === 'string' ? undefined : error.errorCode;

  return (
    <div
      className="rounded border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800 flex items-center justify-between gap-4"
      role="alert"
    >
      <span>
        {code && <strong className="font-medium">{code}: </strong>}
        {message}
      </span>
      {onDismiss && (
        <button
          type="button"
          onClick={onDismiss}
          className="text-red-600 hover:text-red-800 font-medium"
        >
          Dismiss
        </button>
      )}
    </div>
  );
}
