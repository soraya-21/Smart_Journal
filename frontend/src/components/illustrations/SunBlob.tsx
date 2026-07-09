interface SunBlobProps {
  size?: number
}

export function SunBlob({ size = 180 }: SunBlobProps) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 200 200"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
    >
      <g stroke="var(--secondary)" strokeWidth="6" strokeLinecap="round">
        <line x1="100" y1="8" x2="100" y2="28" />
        <line x1="100" y1="172" x2="100" y2="192" />
        <line x1="8" y1="100" x2="28" y2="100" />
        <line x1="172" y1="100" x2="192" y2="100" />
        <line x1="34" y1="34" x2="48" y2="48" />
        <line x1="152" y1="152" x2="166" y2="166" />
        <line x1="34" y1="166" x2="48" y2="152" />
        <line x1="152" y1="48" x2="166" y2="34" />
      </g>
      <circle cx="100" cy="100" r="58" fill="var(--accent)" />
      <path
        d="M78 92c2-8 10-14 18-12s12 10 20 8"
        stroke="var(--bg-elevated)"
        strokeWidth="5"
        strokeLinecap="round"
        fill="none"
      />
      <circle cx="82" cy="88" r="5" fill="var(--bg-elevated)" />
      <circle cx="120" cy="88" r="5" fill="var(--bg-elevated)" />
      <path
        d="M80 118c8 10 32 10 40 0"
        stroke="var(--bg-elevated)"
        strokeWidth="5"
        strokeLinecap="round"
        fill="none"
      />
    </svg>
  )
}
