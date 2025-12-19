// src/components/cards/ItemCard.jsx
import React from "react";
import { Edit, Trash2 } from "lucide-react";

export default function ItemCard({
  item,
  onEdit,
  onDelete,
}) {
  const {
    id,
    name,
    color,
    size,
    season,
    origin,
    image_url,
    description,
    subcategory,
    category,
  } = item;

  return (
    <div className="flex flex-col bg-white dark:bg-gray-800 rounded-2xl shadow-lg p-4 border border-gray-200 dark:border-gray-700 transition hover:shadow-xl">
      {/* Imagen del item */}
      <div className="w-full h-48 rounded-xl overflow-hidden bg-gray-100 dark:bg-gray-700 flex items-center justify-center">
        {image_url ? (
          <img
            src={image_url}
            alt={name}
            className="object-cover w-full h-full"
          />
        ) : (
          <span className="text-gray-400 text-sm">Sin imagen</span>
        )}
      </div>

      {/* Nombre */}
      <h3 className="mt-3 font-semibold text-lg text-gray-900 dark:text-white">
        {name}
      </h3>

      {/* Subcategoría y categoría */}
      <p className="text-xs text-gray-500 dark:text-gray-400">
        {category} → {subcategory}
      </p>

      {/* Información principal */}
      <div className="mt-3 grid grid-cols-2 gap-2 text-sm">
        <div className="flex flex-col bg-gray-50 dark:bg-gray-700 p-2 rounded-lg">
          <span className="text-gray-500 dark:text-gray-300">Color</span>
          <span className="font-medium">{color || "—"}</span>
        </div>

        <div className="flex flex-col bg-gray-50 dark:bg-gray-700 p-2 rounded-lg">
          <span className="text-gray-500 dark:text-gray-300">Temporada</span>
          <span className="font-medium">{season}</span>
        </div>

        {/* Solo mostrar talla en categoría Ropa */}
        {category.toLowerCase() === "ropa" && (
          <div className="flex flex-col bg-gray-50 dark:bg-gray-700 p-2 rounded-lg">
            <span className="text-gray-500 dark:text-gray-300">Talla</span>
            <span className="font-medium">{size}</span>
          </div>
        )}

        <div className="flex flex-col bg-gray-50 dark:bg-gray-700 p-2 rounded-lg">
          <span className="text-gray-500 dark:text-gray-300">Origen</span>
          <span className="font-medium">{origin}</span>
        </div>
      </div>

      {/* Descripción */}
      {description && (
        <p className="mt-3 text-sm text-gray-600 dark:text-gray-300 line-clamp-3">
          {description}
        </p>
      )}

      {/* Botones */}
      <div className="mt-4 flex justify-between">
        <button
          onClick={() => onEdit(item)}
          className="flex items-center gap-1 px-3 py-1.5 bg-blue-500 text-white text-sm rounded-lg hover:bg-blue-600"
        >
          <Edit className="w-4 h-4" />
          Editar
        </button>

        <button
          onClick={() => onDelete(id)}
          className="flex items-center gap-1 px-3 py-1.5 bg-red-500 text-white text-sm rounded-lg hover:bg-red-600"
        >
          <Trash2 className="w-4 h-4" />
          Eliminar
        </button>
      </div>
    </div>
  );
}
