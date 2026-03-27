export function SkeletonChart({ className = "" }: { className?: string }) {
  return <div className={`skeleton skeleton-chart ${className}`} aria-hidden />;
}
