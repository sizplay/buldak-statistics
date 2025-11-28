import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "불닭 TikTok 통계 검색",
  description: "AI로 불닭 TikTok 콘텐츠 통계를 검색하세요",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="ko">
      <body className="antialiased">
        {children}
      </body>
    </html>
  );
}
