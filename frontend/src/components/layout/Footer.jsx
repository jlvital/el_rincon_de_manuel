// src/components/layout/Footer.jsx
import React from "react";

export default function Footer() {
  return (
    <footer className="w-full bg-white dark:bg-gray-800 shadow-inner mt-8">
      <div className="max-w-6xl mx-auto px-4 py-4 text-center text-sm text-gray-500 dark:text-gray-400">
        © {new Date().getFullYear()} Mi Armario. Todos los derechos reservados.
      </div>
    </footer>
  );
}
