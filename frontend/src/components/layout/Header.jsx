// src/components/layout/Header.jsx
import React, { useState, useEffect } from "react";
import { Sun, Moon } from "lucide-react";
import { useNavigate, useLocation } from "react-router-dom";

export default function Header() {
  const [darkMode, setDarkMode] = useState(
    localStorage.getItem("theme") === "dark"
  );
  const navigate = useNavigate();
  const location = useLocation();

  useEffect(() => {
    if (darkMode) {
      document.documentElement.classList.add("dark");
      localStorage.setItem("theme", "dark");
    } else {
      document.documentElement.classList.remove("dark");
      localStorage.setItem("theme", "light");
    }
  }, [darkMode]);

  const categories = [
    { name: "Ropa", path: "/ropa" },
    { name: "Accesorios", path: "/accesorios" },
    { name: "Equipamiento", path: "/equipamiento" },
  ];

  return (
    <header className="w-full bg-white dark:bg-gray-800 shadow-md">
      <div className="max-w-6xl mx-auto px-4 py-3 flex items-center justify-between">
        <h1 className="font-bold text-xl cursor-pointer" onClick={() => navigate("/")}>
          Mi Armario
        </h1>

        {/* Navegación */}
        <nav className="flex gap-4">
          {categories.map((cat) => (
            <button
              key={cat.name}
              onClick={() => navigate(cat.path)}
              className={`px-3 py-1 rounded-md font-medium ${
                location.pathname.includes(cat.path)
                  ? "bg-primary text-primary-foreground"
                  : "hover:bg-secondary hover:text-secondary-foreground"
              }`}
            >
              {cat.name}
            </button>
          ))}
        </nav>

        {/* Toggle Dark/Light */}
        <button
          onClick={() => setDarkMode(!darkMode)}
          className="p-2 rounded-md hover:bg-gray-200 dark:hover:bg-gray-700"
        >
          {darkMode ? <Sun className="w-5 h-5" /> : <Moon className="w-5 h-5" />}
        </button>
      </div>
    </header>
  );
}
