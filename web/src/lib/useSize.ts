"use client";

import { useEffect, useState, type RefObject } from "react";

/** The size of an element in pixels, so a drawn line keeps its thickness and its length at any width. */
export function useSize(ref: RefObject<HTMLElement | null>): { w: number; h: number } {
  const [size, setSize] = useState({ w: 0, h: 0 });
  useEffect(() => {
    if (!ref.current) return;
    const watch = new ResizeObserver(([entry]) => {
      const { width, height } = entry.contentRect;
      setSize({ w: Math.round(width), h: Math.round(height) });
    });
    watch.observe(ref.current);
    return () => watch.disconnect();
  }, [ref]);
  return size;
}

/** Stretch a path of absolute x,y pairs. */
export function stretch(path: string, sx: number, sy: number): string {
  let i = 0;
  return path.replace(/-?\d+(\.\d+)?/g, (n) => String(Math.round(Number(n) * (i++ % 2 ? sy : sx) * 10) / 10));
}
