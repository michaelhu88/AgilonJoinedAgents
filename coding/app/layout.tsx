import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Core Agent Flow",
  description: "Build your app idea with AI assistance",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="antialiased">
        {children}
      </body>
    </html>
  );
}
