import { create } from "zustand";

export type CalcState = {
  widthCm: number;
  heightCm: number;
  bodyPartId: number | null;
  styleId: number | null;
  priceLow: number | null;
  priceHigh: number | null;
  setDimensions: (w: number, h: number) => void;
  setBodyPart: (id: number | null) => void;
  setStyleId: (id: number | null) => void;
  setRange: (low: number, high: number) => void;
};

export const useCalcStore = create<CalcState>((set) => ({
  widthCm: 15,
  heightCm: 10,
  bodyPartId: null,
  styleId: null,
  priceLow: null,
  priceHigh: null,
  setDimensions: (w, h) => set({ widthCm: w, heightCm: h }),
  setBodyPart: (id) => set({ bodyPartId: id }),
  setStyleId: (id) => set({ styleId: id }),
  setRange: (low, high) => set({ priceLow: low, priceHigh: high }),
}));
