import type { Config } from "tailwindcss";

export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#172026",
        mist: "#f4f7f8",
        line: "#d9e2e5",
        teal: "#0f766e",
        coral: "#c2410c"
      }
    }
  },
  plugins: []
} satisfies Config;
