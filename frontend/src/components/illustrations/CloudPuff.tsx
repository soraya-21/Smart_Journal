interface CloudPuffProps {
  size?: number
}

export function CloudPuff({ size = 140 }: CloudPuffProps) {
  return (
    <svg
      width={size}
      height={size * 0.6}
      viewBox="0 0 200 120"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
    >
      <ellipse cx="70" cy="70" rx="50" ry="34" fill="var(--accent-soft)" />
      <ellipse cx="120" cy="55" rx="42" ry="30" fill="var(--accent-soft)" />
      <ellipse cx="150" cy="75" rx="38" ry="26" fill="var(--secondary)" opacity="0.5" />
    </svg>
  )
}
