import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Guesstimation Analysis - Voice AI Assistant",
  description:
    "Voice-powered guesstimation analysis system for breaking down complex estimation problems and generating structured reports with visual flow diagrams",
  icons: {
    icon: "/openai_logo.svg",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="antialiased h-full">
        {children}
      </body>
    </html>
  );
}
