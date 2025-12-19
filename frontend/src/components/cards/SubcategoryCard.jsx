// src/components/cards/SubcategoryCard.jsx
import React, { useState } from "react";
import { Eye } from "lucide-react";
import { useNavigate } from "react-router-dom";

export default function SubcategoryCard({
  subcategory,
  count,
  seasonStats = { primavera: 0, verano: 0, otono: 0, invierno: 0 },
  onAddItem,
  onViewAll,
}) {
  const [flipped, setFlipped] = useState(false);
  const navigate = useNavigate();

  const handleViewSeason = (season) => {
    navigate(`/subcategory/${subcategory.id}?season=${season}`);
  };

  return (
    <div
      className="relative w-full h-48 cursor-pointer group [perspective:1000px]"
      onClick={() => setFlipped(!flipped)}
    >
      {/* Contenedor animado */}
      <div
        className={`absolute inset-0 transition-transform duration-700 [transform-style:preserve-3d] ${
          flipped ? "[transform:rotateY(180deg)]" : ""
        }`}
      >
        {/* CARA FRONTAL */}
        <div className="absolute inset-0 flex flex-col items-center justify-center 
                        bg-white dark:bg-gray-800 rounded-xl shadow-lg border 
                        [backface-visibility:hidden] p-4 select-none">

          <span className="text-4xl mb-2">{subcategory.icon || "📦"}</span>
          <h2 className="font-semibold text-center text-lg">{subcategory.nombre}</h2>
          <p className="mt-1 text-sm text-gray-600 dark:text-gray-300">{count} artículos</p>

          <div className="flex gap-2 mt-3">
            <button
              onClick={(e) => {
                e.stopPropagation();
                onAddItem(subcategory);
              }}
              className="px-3 py-1 bg-green-500 text-white text-sm rounded-md hover:bg-green-600"
            >
              Añadir
            </button>

            <button
              onClick={(e) => {
                e.stopPropagation();
                onViewAll(subcategory);
              }}
              className="px-3 py-1 bg-blue-500 text-white text-sm rounded-md hover:bg-blue-600"
            >
              Ver todos
            </button>
          </div>
        </div>

        {/* CARA TRASERA */}
        <div className="absolute inset-0 flex flex-col items-center justify-start gap-2
                        bg-gray-100 dark:bg-gray-700 rounded-xl shadow-lg border 
                        [transform:rotateY(180deg)] [backface-visibility:hidden] p-4 select-none">

          <h3 className="font-semibold text-lg mb-1 text-gray-800 dark:text-white">
            Temporadas
          </h3>

          <div className="w-full flex flex-col gap-2">
            <SeasonRow label="Primavera" count={seasonStats.primavera} onClick={() => handleViewSeason("Primavera")} />
            <SeasonRow label="Verano" count={seasonStats.verano} onClick={() => handleViewSeason("Verano")} />
            <SeasonRow label="Otoño" count={seasonStats.otono} onClick={() => handleViewSeason("Otoño")} />
            <SeasonRow label="Invierno" count={seasonStats.invierno} onClick={() => handleViewSeason("Invierno")} />
          </div>

          <div className="mt-4 flex flex-col w-full gap-2">
            <button
              onClick={(e) => {
                e.stopPropagation();
                onViewAll(subcategory);
              }}
              className="w-full px-4 py-2 bg-blue-500 text-white rounded-md hover:bg-blue-600"
            >
              Ver todos
            </button>

            <button
              onClick={(e) => {
                e.stopPropagation();
                onAddItem(subcategory);
              }}
              className="w-full px-4 py-2 bg-green-500 text-white rounded-md hover:bg-green-600"
            >
              Añadir
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

function SeasonRow({ label, count, onClick }) {
  return (
    <div className="flex justify-between items-center bg-white dark:bg-gray-800 
                    px-3 py-2 rounded-md shadow">
      <span className="font-medium">{label}: {count}</span>
      <Eye
        className="w-5 h-5 text-gray-700 dark:text-gray-200 cursor-pointer hover:text-blue-600"
        onClick={(e) => {
          e.stopPropagation();
          onClick();
        }}
      />
    </div>
  );
}