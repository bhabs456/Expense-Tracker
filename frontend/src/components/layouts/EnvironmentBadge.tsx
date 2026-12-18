import { environmentBadge } from "./environment";

export function EnvironmentBadge({ environment }: { environment?: string }) {
  const badge = environmentBadge(environment);
  if (!badge) return null;
  return (
    <span
      className="environment-badge"
      data-tone={badge.tone}
      aria-label={`${badge.label}: ${badge.detail}`}
      title={badge.detail}
    >
      {badge.label}
    </span>
  );
}
