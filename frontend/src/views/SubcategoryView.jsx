// src/views/SubcategoriesView.jsx
import { useState } from "react";
import { useCategories } from "@/api/queries/categories/useCategories";
import { useSubcategories } from "@/api/queries/subcategories/useSubcategories";
import { Pencil, Trash2, Plus } from "lucide-react";
import SubcategoryFormModal from "@/components/forms/SubcategoryFormModal";
import ConfirmDialog from "@/components/ui/confirm-dialog";

export default function SubcategoriesView() {
  const { categoriesWithSubcategories } = useCategories();
  const { deleteSubcategory } = useSubcategories();

  const [editingSubcategory, setEditingSubcategory] = useState(null);
  const [creatingForCategory, setCreatingForCategory] = useState(null);
  const [deletingSub, setDeletingSub] = useState(null);

  if (!categoriesWithSubcategories) return <p>Cargando subcategorías…</p>;

  return (
    <div className="p-4 max-w-5xl mx-auto">
      <h1 className="text-2xl font-semibold mb-6">Gestión de Subcategorías</h1>

      <div className="space-y-6">
        {["ropa", "accesorios", "equipamiento"].map((categoryKey) => {
          const category = categoriesWithSubcategories[categoryKey];
          if (!category) return null;

          return (
            <div key={categoryKey} className="bg-white dark:bg-gray-800 p-4 rounded-xl shadow">
              {/* Header de categoría */}
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-xl font-semibold">{category.nombre}</h2>

                <button
                  onClick={() => setCreatingForCategory(category)}
                  className="flex items-center gap-2 px-3 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
                >
                  <Plus className="w-4 h-4" /> Nueva subcategoría
                </button>
              </div>

              {/* Lista de subcategorías */}
              <div className="space-y-3">
                {category.subcategories.length === 0 ? (
                  <p className="text-gray-500 text-sm">No hay subcategorías.</p>
                ) : (
                  category.subcategories.map((sub) => (
                    <div
                      key={sub.id}
                      className="flex items-center justify-between px-3 py-2 bg-gray-100 dark:bg-gray-700 rounded-lg"
                    >
                      <div className="flex items-center gap-3">
                        <span className="text-2xl">{sub.icon || "📦"}</span>
                        <div>
                          <p className="font-medium">{sub.nombre}</p>
                          <p className="text-sm text-gray-500">{sub.count} ítems</p>
                        </div>
                      </div>

                      <div className="flex items-center gap-2">
                        {/* Editar */}
                        <button
                          onClick={() => setEditingSubcategory(sub)}
                          className="p-2 rounded-lg bg-yellow-500 text-white hover:bg-yellow-600"
                        >
                          <Pencil className="w-4 h-4" />
                        </button>

                        {/* Eliminar solo si count = 0 */}
                        {sub.count === 0 && (
                          <button
                            onClick={() => setDeletingSub(sub)}
                            className="p-2 rounded-lg bg-red-600 text-white hover:bg-red-700"
                          >
                            <Trash2 className="w-4 h-4" />
                          </button>
                        )}
                      </div>
                    </div>
                  ))
                )}
              </div>
            </div>
          );
        })}
      </div>

      {/* Modal: Editar subcategoría */}
      <SubcategoryFormModal
        mode="edit"
        subcategory={editingSubcategory}
        open={!!editingSubcategory}
        onOpenChange={(open) => { if (!open) setEditingSubcategory(null); }}
      />

      {/* Modal: Crear subcategoría */}
      <SubcategoryFormModal
        mode="create"
        category={creatingForCategory}
        open={!!creatingForCategory}
        onOpenChange={(open) => { if (!open) setCreatingForCategory(null); }}
      />

      {/* Confirmar borrado */}
      <ConfirmDialog
        open={!!deletingSub}
        onOpenChange={(open) => { if (!open) setDeletingSub(null); }}
        title="Eliminar subcategoría"
        message={`¿Seguro que deseas eliminar "${deletingSub?.nombre}"? Esta acción no se puede deshacer.`}
        confirmLabel="Eliminar"
        onCancel={() => setDeletingSub(null)}
        onConfirm={async () => {
          if (deletingSub) await deleteSubcategory(deletingSub.id);
          setDeletingSub(null);
        }}
      />
    </div>
  );
}