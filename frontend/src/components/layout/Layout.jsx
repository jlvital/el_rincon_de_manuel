// src/components/layout/Layout.jsx
import Header from "./Header";
import Footer from "./Footer";

export default function Layout({ children }) {
  return (
    <div className="flex flex-col min-h-screen bg-background text-foreground">
      <Header />
      <main className="flex-1 p-4 max-w-6xl mx-auto w-full">{children}</main>
      <Footer />
    </div>
  );
}
