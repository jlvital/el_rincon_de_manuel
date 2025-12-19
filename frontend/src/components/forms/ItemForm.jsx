import React, { useEffect, useState } from "react";
import { Label } from "@/components/ui/label";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Select, SelectTrigger, SelectValue, SelectContent, SelectItem } from "@/components/ui/select";
import { Button } from "@/components/ui/button";
import NewSubcategoryModal from "./NewSubcategoryModal";
import { toast } from "@/components/notifications/SonnerToaster.jsx";
import { useCategories } from "@/api/queries/categories/useCategories";
import { useSubcategories } from "@/api/queries/subcategories/useSubcategories";
import { useItemMutations } from "@/api/queries/items/useItemMutations";
import { useModal } from "@/hooks/useModal";
import { ToggleGroup, ToggleGroupItem } from "@/components/ui/toggle-group";

// Constantes
const SIZES = [
  "Primera puesta (0-1 mes)", "1-3 meses", "3-6 meses", "6-9 meses",
  "9-12 meses", "12-18 meses", "18-24 meses", "Más de 2 años"
];

const SEASONS = [
  { value: "invierno", label: "❄️ Invierno", colorClass: "bg-blue-500" },
  { value: "primavera", label: "🌸 Primavera", colorClass: "bg-green-500" },
  { value: "verano", label: "☀️ Verano", colorClass: "bg-yellow-400" },
  { value: "otoño", label: "🍂 Otoño", colorClass: "bg-orange-500" },
];

export default function ItemForm({ activeCategory = "Ropa", itemToEdit = null, onSuccess = null, onCancel = null }) {
  const { categories } = useCategories();
  const [formData, setFormData] = useState({
    category_id: null,
    subcategory_id: null,
    size: "",
    seasons: [],
    color: "",
    brand: "",
    quantity: 1,
    item_type: "",
    lent_by: "",
    image_url: "",
    notes: ""
  });

  const { isOpen: openNewSubcat, openModal, closeModal } = useModal();
  const categoryObj = categories.find(c => c.name === activeCategory);
  const subcategoriesQuery = useSubcategories(formData.category_id);
  const { createItem, updateItem } = useItemMutations({ category: activeCategory });

  // Inicializar categoría y subcategoría
  useEffect(() => {
    setFormData(prev => ({
      ...prev,
      category_id: categoryObj?.id || null,
      subcategory_id: null
    }));
  }, [activeCategory, categories]);

  // Cargar valores si estamos editando
  useEffect(() => {
    if (!itemToEdit) return;
    setFormData({
      category_id: itemToEdit.category_id,
      subcategory_id: itemToEdit.subcategory_id,
      size: itemToEdit.size || "",
      seasons: itemToEdit.seasons || [],
      color: itemToEdit.color || "",
      brand: itemToEdit.brand || "",
      quantity: itemToEdit.quantity || 1,
      item_type: itemToEdit.item_type || "",
      lent_by: itemToEdit.lent_by || "",
      image_url: itemToEdit.image_url || "",
      notes: itemToEdit.notes || ""
    });
  }, [itemToEdit]);

  const resetForm = () => {
    setFormData({
      category_id: categoryObj?.id || null,
      subcategory_id: null,
      size: "",
      seasons: [],
      color: "",
      brand: "",
      quantity: 1,
      item_type: "",
      lent_by: "",
      image_url: "",
      notes: ""
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    // Validaciones
    if (!formData.category_id) return toast.error("Selecciona una categoría válida");
    if (!formData.subcategory_id) return toast.error("Selecciona una subcategoría válida");
    if (!formData.item_type) return toast.error("Selecciona un tipo de artículo");
    if (formData.item_type === "prestado" && !formData.lent_by) return toast.error("Indica quién prestó el artículo");
    if (formData.category_id === categories.find(c => c.name === "Ropa")?.id) {
      if (!formData.size) return toast.error("Selecciona una talla");
      if (formData.seasons.length === 0) return toast.error("Selecciona al menos una temporada");
    }

    try {
      if (itemToEdit?.id) await updateItem.mutateAsync({ id: itemToEdit.id, data: formData });
      else await createItem.mutateAsync(formData);

      toast.success(itemToEdit ? "Artículo actualizado correctamente" : "Artículo creado correctamente");
      if (onSuccess) await onSuccess();
      resetForm();
    } catch (err) {
      console.error(err);
      toast.error("Error al guardar el artículo");
    }
  };

  const handleCategoryChange = (catId) => setFormData(prev => ({ ...prev, category_id: catId, subcategory_id: null }));
  const handleSubcategoryChange = (subId) => subId === "__new__" ? openModal() : setFormData(prev => ({ ...prev, subcategory_id: subId }));

  const handleNewSubcategory = async (name, newSubcatId) => {
    await subcategoriesQuery.refetch();
    setFormData(prev => ({ ...prev, subcategory_id: newSubcatId }));
    closeModal();
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      {/* Categoría */}
      <div>
        <Label htmlFor="category">Categoría *</Label>
        <Select value={formData.category_id || ""} onValueChange={handleCategoryChange}>
          <SelectTrigger id="category"><SelectValue placeholder="Selecciona categoría" /></SelectTrigger>
          <SelectContent>
            {categories.map(cat => <SelectItem key={cat.id} value={cat.id}>{cat.name}</SelectItem>)}
          </SelectContent>
        </Select>
      </div>

      {/* Subcategoría */}
      <div>
        <Label htmlFor="subcategory">Subcategoría *</Label>
        <Select value={formData.subcategory_id || ""} onValueChange={handleSubcategoryChange}>
          <SelectTrigger id="subcategory">
            <SelectValue placeholder={subcategoriesQuery.isLoading ? "Cargando..." : "Selecciona subcategoría"} />
          </SelectTrigger>
          <SelectContent>
            <SelectItem key="__new__" value="__new__">Añadir nueva</SelectItem>
            {subcategoriesQuery.data?.map(sub => <SelectItem key={sub.id} value={sub.id}>{sub.name}</SelectItem>)}
          </SelectContent>
        </Select>
      </div>

      {/* Talla y Temporadas solo ropa */}
      {formData.category_id === categories.find(c => c.name === "Ropa")?.id && (
        <>
          <div>
            <Label htmlFor="size">Talla</Label>
            <Select value={formData.size} onValueChange={val => setFormData(prev => ({ ...prev, size: val }))}>
              <SelectTrigger id="size"><SelectValue placeholder="Selecciona talla" /></SelectTrigger>
              <SelectContent>{SIZES.map(size => <SelectItem key={size} value={size}>{size}</SelectItem>)}</SelectContent>
            </Select>
          </div>

          <div className="col-span-2 mt-2">
            <Label className="block mb-1">Temporadas</Label>
            <ToggleGroup
              type="multiple"
              value={formData.seasons}
              onValueChange={vals => setFormData(prev => ({ ...prev, seasons: vals }))}
              className="flex flex-wrap gap-2 mt-2"
            >
              {SEASONS.map(s => (
                <ToggleGroupItem
                  key={s.value}
                  value={s.value}
                  className={`px-2 py-1 sm:px-3 sm:py-1.5 rounded-full border bg-gray-100 text-sm sm:text-base data-[state=on]:${s.colorClass} data-[state=on]:text-white`}
                >{s.label}</ToggleGroupItem>
              ))}
            </ToggleGroup>
          </div>
        </>
      )}

      {/* Otros campos */}
      <div>
        <Label htmlFor="color">Color</Label>
        <Input id="color" value={formData.color} onChange={e => setFormData(prev => ({ ...prev, color: e.target.value }))} placeholder="Ej: Azul, Rojo..." />
      </div>

      <div>
        <Label htmlFor="brand">Marca</Label>
        <Input id="brand" value={formData.brand} onChange={e => setFormData(prev => ({ ...prev, brand: e.target.value }))} placeholder="Nombre de la marca" />
      </div>

      {formData.category_id !== categories.find(c => c.name === "Ropa")?.id && (
        <div>
          <Label htmlFor="quantity">Cantidad</Label>
          <Input id="quantity" type="number" min="1" value={formData.quantity} onChange={e => setFormData(prev => ({ ...prev, quantity: parseInt(e.target.value || "1", 10) }))} />
        </div>
      )}

      <div>
        <Label htmlFor="item_type">Tipo *</Label>
        <Select value={formData.item_type} onValueChange={val => setFormData(prev => ({ ...prev, item_type: val }))}>
          <SelectTrigger id="item_type"><SelectValue placeholder="Selecciona tipo" /></SelectTrigger>
          <SelectContent>
            <SelectItem value="comprado">Comprado</SelectItem>
            <SelectItem value="prestado">Prestado</SelectItem>
            <SelectItem value="regalado">Regalado</SelectItem>
          </SelectContent>
        </Select>
      </div>

      {formData.item_type === "prestado" && (
        <div>
          <Label htmlFor="lent_by">Prestado por</Label>
          <Input id="lent_by" value={formData.lent_by} onChange={e => setFormData(prev => ({ ...prev, lent_by: e.target.value }))} placeholder="Nombre de quien lo prestó" />
        </div>
      )}

      <div>
        <Label htmlFor="image_url">URL de Imagen</Label>
        <Input id="image_url" value={formData.image_url} onChange={e => setFormData(prev => ({ ...prev, image_url: e.target.value }))} placeholder="https://ejemplo.com/imagen.jpg" />
      </div>

      <div>
        <Label htmlFor="notes">Notas</Label>
        <Textarea id="notes" value={formData.notes} onChange={e => setFormData(prev => ({ ...prev, notes: e.target.value }))} placeholder="Información adicional..." rows={3} />
      </div>

      <div className="flex justify-end gap-3">
        <Button type="button" variant="outline" onClick={() => { resetForm(); if (onCancel) onCancel(); }}>Cancelar</Button>
        <Button type="submit">{itemToEdit ? "Actualizar" : "Crear"}</Button>
      </div>

      {/* Modal nueva subcategoría */}
      <NewSubcategoryModal
        open={openNewSubcat}
        onClose={closeModal}
        onCreate={handleNewSubcategory}
        category_id={formData.category_id}
      />
    </form>
  );
}