/** Render the AgentPay shield at the requested size as a decorative SVG. */
export function Logo({ size = 36 }: { size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 40 40" fill="none" aria-hidden="true" focusable="false">
      <title>AgentPay Nexus</title>
      <path
        d="M20 3.5 34 9v10.7c0 7.7-5.2 13.6-14 17-8.8-3.4-14-9.3-14-17V9L20 3.5Z"
        stroke="currentColor"
        strokeWidth="2.7"
        strokeLinejoin="round"
      />
      <path
        d="m12 20 5.2 5.3L28 14.5M22 14.5h6v6"
        stroke="var(--orange)"
        strokeWidth="2.8"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}
