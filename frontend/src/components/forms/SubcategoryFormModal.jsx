// src/components/forms/SubcategoryFormModal.jsx
import * as React from "react";
import { useState, useEffect } from "react";
import {
  Dialog, DialogContent, DialogHeader, DialogFooter,
  DialogTitle, DialogDescription, DialogClose
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { toast } from "@/components/notifications/SonnerToaster.jsx";

import { useCategories } from "@/api/queries";
import { useSubcategoryMutations } from "@/api/queries/subcategories/useSubcategoryMutations";

const SubcategoryFormModal = React.forwardRef(
  ({ mode = "create", subcategory, category, open = true, onClose }, ref) => {
    const isEdit = mode === "edit";

    // Categorías desde React Query
    const { categories } = useCategories();

    // Estado local del formulario
    const [nombre, setNombre] = useState(subcategory?.name || "");
    const [icon, setIcon] = useState(subcategory?.icon || "📦");
    const [categoryId, setCategoryId] = useState(subcategory?.category_id || category?.id || "");

    // Mutaciones con React Query
    const { createSubcategory, updateSubcategory } = useSubcategoryMutations(categoryId);

    // Reiniciar formulario cuando se cierra o cambia subcategory/category
    useEffect(() => {
      if (!open) {
        setNombre(subcategory?.name || "");
        setIcon(subcategory?.icon || "📦");
        setCategoryId(subcategory?.category_id || category?.id || "");
      }
    }, [open, subcategory, category]);

    const handleSubmit = async (e) => {
      e.preventDefault();

      if (!categoryId) {
        toast.error("Selecciona una categoría válida");
        return;
      }
      if (!nombre.trim()) {
        toast.error("El nombre de la subcategoría no puede estar vacío");
        return;
      }

      try {
        if (isEdit) {
          await updateSubcategory.mutateAsync({
            id: subcategory.id,
            data: { name: nombre.trim(), icon, category_id: categoryId },
          });
          toast.success("Subcategoría actualizada");
        } else {
          await createSubcategory.mutateAsync({
            name: nombre.trim(),
            icon,
            category_id: categoryId,
          });
          toast.success("Subcategoría creada");
        }
        onClose();
      } catch (err) {
        const status = err?.response?.status;
        if (status === 409) toast.error("Esa subcategoría ya existe");
        else toast.error("No se pudo guardar la subcategoría");
      }
    };

    return (
      <Dialog open={open} onOpenChange={(val) => { if (!val) onClose(); }}>
        <DialogContent ref={ref} className="max-w-md">
          <DialogHeader>
            <DialogTitle>{isEdit ? "Editar Subcategoría" : "Nueva Subcategoría"}</DialogTitle>
            <DialogDescription>
              {isEdit
                ? "Modifica los datos de la subcategoría"
                : "Crea una nueva subcategoría para la categoría seleccionada."}
            </DialogDescription>
          </DialogHeader>

          <form onSubmit={handleSubmit} className="mt-4 space-y-4">
            <div>
              <Label htmlFor="subcategory-name">Nombre</Label>
              <Input
                id="subcategory-name"
                value={nombre}
                onChange={(e) => setNombre(e.target.value)}
                required
                autoFocus
              />
            </div>

            <div>
              <Label htmlFor="subcategory-icon">Icono</Label>
              <Input
                id="subcategory-icon"
                value={icon}
                onChange={(e) => setIcon(e.target.value)}
              />
            </div>

            <div>
              <Label htmlFor="subcategory-category">Categoría</Label>
              <select
                id="subcategory-category"
                value={categoryId}
                onChange={(e) => setCategoryId(e.target.value)}
                className="w-full p-2 rounded-lg bg-gray-100 dark:bg-gray-700"
                required
              >
                <option value="">Seleccionar categoría…</option>
                {categories.map((c) => (
                  <option key={c.id} value={c.id}>{c.name}</option>
                ))}
              </select>
            </div>

            <DialogFooter className="mt-4 flex justify-end gap-3">
              <Button variant="outline" onClick={onClose}>Cancelar</Button>
              <Button type="submit">{isEdit ? "Guardar cambios" : "Crear"}</Button>
            </DialogFooter>
          </form>

          <DialogClose className="absolute top-3 right-3 text-gray-500 hover:text-gray-800 dark:hover:text-white">
            ✕
          </DialogClose>
        </DialogContent>
      </Dialog>
    );
  }
);

SubcategoryFormModal.displayName = "SubcategoryFormModal";

export default SubcategoryFormModal;
