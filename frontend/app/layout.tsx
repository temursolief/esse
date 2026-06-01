import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Essay Checker",
  description: "IELTS writing feedback platform"
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
