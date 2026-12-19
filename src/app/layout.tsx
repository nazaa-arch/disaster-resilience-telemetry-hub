import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Disaster-Resilience & Regional Startup Telemetry Hub",
  description:
    "Dasbor agregasi sinyal cuaca, banjir, gempa, dan kualitas udara lintas wilayah Indonesia (Kalimantan, GSIH & 3T) terhubung dengan jejaring startup ketangguhan bencana.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="id">
      <body>{children}</body>
    </html>
  );
}
