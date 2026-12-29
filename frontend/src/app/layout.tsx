import type { Metadata, Viewport } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "이슈줍줍",
  description: "흩어진 뉴스를 모아 오늘의 이슈로 묶어 보여줍니다.",
};

export const viewport: Viewport = { themeColor: "#121315" };

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="ko">
      <body>{children}</body>
    </html>
  );
}
