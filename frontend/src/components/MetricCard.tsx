type MetricCardProps = {
  label: string;
  value: string | number;
  tone?: 'accent' | 'calm' | 'warn';
};

export function MetricCard({ label, value, tone = 'accent' }: MetricCardProps) {
  return (
    <div className={`metric-card tone-${tone}`}>
      <div className="metric-label">{label}</div>
      <div className="metric-value">{value}</div>
    </div>
  );
}

