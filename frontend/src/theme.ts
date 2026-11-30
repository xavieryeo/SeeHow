import { useLayoutEffect, useState } from "react";

const darkPreference = "(prefers-color-scheme: dark)";

export const themes = ["system", "light", "dark"] as const;
export type Theme = (typeof themes)[number];

export function useTheme() {
  const [theme, setTheme] = useState<Theme>("system");

  useLayoutEffect(() => {
    const root = document.documentElement;
    const preference = window.matchMedia?.(darkPreference);
    function apply() {
      root.dataset.theme =
        theme === "system" ? (preference?.matches ? "dark" : "light") : theme;
    }

    apply();
    if (theme === "system") preference?.addEventListener("change", apply);
    return () => {
      preference?.removeEventListener("change", apply);
      delete root.dataset.theme;
    };
  }, [theme]);

  return [theme, setTheme] as const;
}
