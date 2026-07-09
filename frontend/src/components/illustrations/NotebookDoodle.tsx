interface NotebookDoodleProps {
  size?: number
}

export function NotebookDoodle({ size = 96 }: NotebookDoodleProps) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 120 120"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
    >
      <rect x="18" y="14" width="70" height="92" rx="10" fill="var(--accent-soft)" />
      <rect
        x="18"
        y="14"
        width="70"
        height="92"
        rx="10"
        stroke="var(--accent)"
        strokeWidth="3"
        fill="none"
      />
      <line x1="32" y1="38" x2="74" y2="38" stroke="var(--accent)" strokeWidth="4" strokeLinecap="round" />
      <line x1="32" y1="54" x2="66" y2="54" stroke="var(--accent)" strokeWidth="4" strokeLinecap="round" />
      <line x1="32" y1="70" x2="70" y2="70" stroke="var(--accent)" strokeWidth="4" strokeLinecap="round" />
      <g transform="rotate(35 90 30)">
        <rect x="84" y="10" width="12" height="60" rx="5" fill="var(--coral)" />
        <path d="M84 10 L90 -2 L96 10 Z" fill="var(--coral-hover)" />
      </g>
    </svg>
  )
}
