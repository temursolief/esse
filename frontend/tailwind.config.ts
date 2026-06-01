import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./lib/**/*.{js,ts,jsx,tsx,mdx}"
  ],
  theme: {
    extend: {
      colors: {
        ink: "#17211d",
        moss: "#476255",
        mint: "#d8eee4",
        coral: "#ef7d64",
        gold: "#e4b451",
        cloud: "#f6f7f4"
      },
      boxShadow: {
        panel: "0 18px 60px rgba(23, 33, 29, 0.12)"
      }
    }
  },
  plugins: []
};

export default config;
