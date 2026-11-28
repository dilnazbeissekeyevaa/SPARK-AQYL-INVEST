const base = { width: 18, height: 18, viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", strokeWidth: 1.6, strokeLinecap: "round", strokeLinejoin: "round" };

export const LogoMark = () => (
  <svg width="28" height="30" viewBox="0 0 28 30" fill="none" aria-hidden="true">
    <path d="M14 1.5 26 8.25v13.5L14 28.5 2 21.75V8.25L14 1.5Z" stroke="#6f9be0" strokeWidth="1.8" />
    <path d="M7.5 19.5 12 13l2.6 3.4L17 14l3.5 5.5" stroke="#9bbcf0" strokeWidth="1.8" strokeLinejoin="round" />
  </svg>
);
export const Search = () => (<svg {...base}><circle cx="11" cy="11" r="6.5" /><path d="m20 20-4.2-4.2" /></svg>);
export const Shield = () => (<svg {...base}><path d="M12 3 5 6v5.5c0 4.3 3 7.7 7 9.5 4-1.8 7-5.2 7-9.5V6l-7-3Z" /><path d="m9 12 2 2 4-4" /></svg>);
export const Trend = () => (<svg {...base}><path d="M4 18 10 12l3 3 7-7" /><path d="M15 8h5v5" /></svg>);
export const Bars = () => (<svg {...base}><path d="M5 19V11M10 19V7M15 19v-5M20 19H3" /></svg>);
export const Book = () => (<svg {...base}><path d="M4 5.5C6.5 4 9.5 4 12 5.5 14.5 4 17.5 4 20 5.5V19c-2.5-1.5-5.5-1.5-8 0-2.5-1.5-5.5-1.5-8 0V5.5Z" /><path d="M12 5.5V19" /></svg>);
export const Chat = () => (<svg {...base}><path d="M5 5h14v10H9l-4 4V5Z" /></svg>);
export const Spark = () => (<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round"><path d="M12 3v18M3 12h18M5.6 5.6l12.8 12.8M18.4 5.6 5.6 18.4" /></svg>);
