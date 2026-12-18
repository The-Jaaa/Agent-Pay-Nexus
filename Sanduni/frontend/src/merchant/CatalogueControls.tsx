import { useState } from "react";
import type { FormEvent } from "react";
import { Search } from "lucide-react";
import { api } from "../api";
import type { Category, MerchantProduct } from "./model";

const PAGE_SIZE = 24;

export function useCatalogueView(products: MerchantProduct[], onError: (message: string) => void) {
  const [query, setQuery] = useState("");
  const [result, setResult] = useState<{ query: string; products: MerchantProduct[] }>();
  const [category, setCategory] = useState<string>();
  const [page, setPage] = useState(0);
  const [busy, setBusy] = useState(false);

  function clear() {
    setQuery("");
    setResult(undefined);
    setPage(0);
  }

  async function search(event: FormEvent) {
    event.preventDefault();
    onError("");
    const term = query.trim();
    if (!term) {
      clear();
      return;
    }
    setBusy(true);
    try {
      const matches = await api<MerchantProduct[]>(`/merchant/products?q=${encodeURIComponent(term)}`);
      setResult({ query: term, products: matches });
      setPage(0);
    } catch (cause) {
      onError((cause as Error).message);
    } finally {
      setBusy(false);
    }
  }

  function selectCategory(slug?: string) {
    setCategory(slug);
    setPage(0);
  }

  const rows = (result?.products ?? products).filter(product => !category || product.category === category);
  return { query, setQuery, result, category, selectCategory, page, setPage, clear, search, rows, busy };
}

export function CatalogueSearch({ view }: { view: ReturnType<typeof useCatalogueView> }) {
  return <form className="merchant-search" role="search" onSubmit={view.search}>
    <input aria-label="Search catalogue" placeholder="Search catalogue" value={view.query}
      onChange={event => view.setQuery(event.target.value)} />
    <button className="merchant-secondary icon-button" disabled={view.busy}><Search size={16} aria-hidden="true" />Search</button>
    {view.result && <button type="button" className="merchant-link" disabled={view.busy}
      onClick={view.clear}>Clear</button>}
  </form>;
}

export function CategoryChips({ categories, total, selected, onSelect }: {
  categories: Category[]; total: number; selected?: string; onSelect: (slug?: string) => void;
}) {
  return <div className="merchant-categories" role="group" aria-label="Filter by category">
    <button type="button" aria-pressed={!selected} onClick={() => onSelect()}>All categories ({total})</button>
    {categories.map(category => <button key={category.slug} type="button"
      aria-pressed={selected === category.slug} onClick={() => onSelect(category.slug)}>
      {category.label} ({category.count})
    </button>)}
  </div>;
}

export function currentPage<T>(rows: T[], requested: number) {
  const page = Math.min(requested, Math.max(0, Math.ceil(rows.length / PAGE_SIZE) - 1));
  return { page, items: rows.slice(page * PAGE_SIZE, (page + 1) * PAGE_SIZE) };
}

export function CataloguePaging({ total, page, onChange }: { total: number; page: number; onChange: (page: number) => void }) {
  const start = total ? page * PAGE_SIZE + 1 : 0;
  const end = Math.min(total, (page + 1) * PAGE_SIZE);
  return <div className="merchant-paging" role="group" aria-label="Catalogue pages">
    <button type="button" className="merchant-secondary" disabled={page === 0}
      onClick={() => onChange(page - 1)}>Previous</button>
    <span className="helper" aria-live="polite">Showing {start}–{end} of {total}</span>
    <button type="button" className="merchant-secondary" disabled={end >= total}
      onClick={() => onChange(page + 1)}>Next</button>
  </div>;
}
