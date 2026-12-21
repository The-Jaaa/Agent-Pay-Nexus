/** Search, filter, and paginate the catalogue used by both Merchant views. */
import { useState } from "react";
import type { FormEvent } from "react";
import { Search } from "lucide-react";
import { api } from "../api";
import { CATALOGUE_PAGE_SIZE, MAX_CATALOGUE_QUERY_LENGTH } from "./constants";
import { requestErrorMessage } from "./model";
import type { Category, MerchantProduct } from "./model";

/** Manage catalogue search results and reset paging when filters change. */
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

  async function search(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    onError("");
    const term = query.trim();
    if (!term) {
      clear();
      return;
    }
    if ([...term].length > MAX_CATALOGUE_QUERY_LENGTH) {
      onError(`Search catalogue using ${MAX_CATALOGUE_QUERY_LENGTH} characters or fewer.`);
      return;
    }
    setBusy(true);
    try {
      const matches = await api<MerchantProduct[]>(`/merchant/products?q=${encodeURIComponent(term)}`);
      setResult({ query: term, products: matches });
      setPage(0);
    } catch (cause) {
      onError(requestErrorMessage(cause, "Could not search the catalogue. Please try again."));
    } finally {
      setBusy(false);
    }
  }

  function selectCategory(slug?: string) {
    setCategory(slug);
    setPage(0);
  }

  const rows = (result?.products ?? products).filter((product) => !category || product.category === category);
  return { query, setQuery, result, category, selectCategory, page, setPage, clear, search, rows, busy };
}

/** Render the Merchant search form and its clear action. */
export function CatalogueSearch({ view }: { view: ReturnType<typeof useCatalogueView> }) {
  return (
    <form className="merchant-search" role="search" onSubmit={view.search}>
      <input
        aria-label="Search catalogue"
        placeholder="Search catalogue"
        value={view.query}
        onChange={(event) => view.setQuery(event.target.value)}
      />
      <button className="merchant-secondary icon-button" disabled={view.busy}>
        <Search size={16} aria-hidden="true" />
        Search
      </button>
      {view.result && (
        <button type="button" className="merchant-link" disabled={view.busy} onClick={view.clear}>
          Clear
        </button>
      )}
    </form>
  );
}

/** Render catalogue categories with their product counts and selection state. */
export function CategoryChips({
  categories,
  total,
  selected,
  onSelect,
}: {
  categories: Category[];
  total: number;
  selected?: string;
  onSelect: (slug?: string) => void;
}) {
  return (
    <div className="merchant-categories" role="group" aria-label="Filter by category">
      <button type="button" aria-pressed={!selected} onClick={() => onSelect()}>
        All categories ({total})
      </button>
      {categories.map((category) => (
        <button
          key={category.slug}
          type="button"
          aria-pressed={selected === category.slug}
          onClick={() => onSelect(category.slug)}
        >
          {category.label} ({category.count})
        </button>
      ))}
    </div>
  );
}

/** Clamp the requested catalogue page and return its visible rows. */
export function currentPage<T>(rows: T[], requestedPage: number) {
  const page = Math.min(requestedPage, Math.max(0, Math.ceil(rows.length / CATALOGUE_PAGE_SIZE) - 1));
  return { page, items: rows.slice(page * CATALOGUE_PAGE_SIZE, (page + 1) * CATALOGUE_PAGE_SIZE) };
}

/** Display the current range and page controls for a catalogue result. */
export function CataloguePaging({
  total,
  page,
  onChange,
}: {
  total: number;
  page: number;
  onChange: (page: number) => void;
}) {
  const start = total ? page * CATALOGUE_PAGE_SIZE + 1 : 0;
  const end = Math.min(total, (page + 1) * CATALOGUE_PAGE_SIZE);
  return (
    <div className="merchant-paging" role="group" aria-label="Catalogue pages">
      <button
        type="button"
        className="merchant-secondary"
        disabled={page === 0}
        onClick={() => onChange(page - 1)}
      >
        Previous
      </button>
      <span className="helper" aria-live="polite">
        Showing {start}–{end} of {total}
      </span>
      <button
        type="button"
        className="merchant-secondary"
        disabled={end >= total}
        onClick={() => onChange(page + 1)}
      >
        Next
      </button>
    </div>
  );
}
