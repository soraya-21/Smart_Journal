interface SproutBadgeProps {
  size?: number
}

export function SproutBadge({ size = 22 }: SproutBadgeProps) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
    >
      <path d="M12 21V11" stroke="var(--accent)" strokeWidth="2" strokeLinecap="round" />
      <path
        d="M12 12C12 12 5 12 5 5C12 5 12 12 12 12Z"
        fill="var(--accent-soft)"
        stroke="var(--accent)"
        strokeWidth="1.5"
      />
      <path
        d="M12 9C12 9 19 9 19 3C13 3 12 9 12 9Z"
        fill="var(--secondary)"
        opacity="0.6"
        stroke="var(--secondary-hover)"
        strokeWidth="1.5"
      />
    </svg>
  )
}
