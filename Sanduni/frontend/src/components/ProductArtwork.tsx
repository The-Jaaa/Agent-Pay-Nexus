import { Headphones, Keyboard, Package } from "lucide-react";

export function ProductArtwork({ name, category }: { name: string; category?: string | null }) {
  const type = `${category ?? ""} ${name}`.toLowerCase();
  const Icon = /headphone|sony wh|jbl tune/.test(type) ? Headphones : /keyboard|keychron/.test(type) ? Keyboard : Package;
  return <span className="category-art" aria-hidden="true">
    <Icon strokeWidth={1.5} />
    <span className="art-fallback">{name.slice(0, 2).toUpperCase()}</span>
  </span>;
}
