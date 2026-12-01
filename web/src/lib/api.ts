// Set at build time from the repo variable API_URL (see .github/workflows/ci.yml).
// Unset means no logging and no privacy note: the page never claims to store what it doesn't.
export const API_URL: string | undefined = import.meta.env.VITE_API_URL || undefined;
