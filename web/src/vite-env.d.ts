/// <reference types="vite/client" />

interface ImportMetaEnv {
  /** Base URL of the logging API; unset disables logging. */
  readonly VITE_API_URL?: string;
}
