import { themes, useTheme, type Theme } from "./theme";

export function ThemePicker() {
  const [theme, setTheme] = useTheme();

  return (
    <label className="theme-picker">
      Theme
      <select
        value={theme}
        onChange={(event) => setTheme(event.target.value as Theme)}
      >
        {themes.map((option) => (
          <option key={option} value={option}>
            {option[0].toUpperCase() + option.slice(1)}
          </option>
        ))}
      </select>
    </label>
  );
}
