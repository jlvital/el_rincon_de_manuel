// src/hooks/useModal.js
import { useState, useCallback } from "react";

/**
 * Hook genérico para manejar el estado de un modal
 * 
 * Devuelve:
 * - isOpen: boolean, indica si el modal está abierto
 * - open: función para abrir el modal
 * - close: función para cerrar el modal
 * - toggle: función para alternar el estado
 */
export const useModal = (initialState = false) => {
  const [isOpen, setIsOpen] = useState(initialState);

  const open = useCallback(() => setIsOpen(true), []);
  const close = useCallback(() => setIsOpen(false), []);
  const toggle = useCallback(() => setIsOpen(prev => !prev), []);

  return { isOpen, open, close, toggle };
};
