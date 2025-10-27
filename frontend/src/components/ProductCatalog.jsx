import { useState, useEffect, useRef } from "react";
import { Search } from "lucide-react";
import "../styles/ProductCatalog.css";

export function ProductCatalog() {
  const [searchQuery, setSearchQuery] = useState("");
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const debounceRef = useRef(null);
  const abortRef = useRef(null);

  // Когда ввод пустой, ничего не показываем
  useEffect(() => {
    // clear previous debounce
    if (debounceRef.current) {
      clearTimeout(debounceRef.current);
    }

    // if empty, clear results and don't call backend
    if (!searchQuery || searchQuery.trim() === "") {
      // abort any inflight fetch
      if (abortRef.current) {
        abortRef.current.abort();
      }
      setResults([]);
      setLoading(false);
      setError(null);
      return;
    }

    // debounce network calls
    debounceRef.current = setTimeout(() => {
      // abort previous
      if (abortRef.current) {
        abortRef.current.abort();
      }

      const controller = new AbortController();
      abortRef.current = controller;

      async function doFetch() {
        setLoading(true);
        setError(null);
        try {
          // The backend expects QueryModel with fields: name, manufacturer, article
          const body = { name: searchQuery, manufacturer: "", article: "" };

          const res = await fetch("http://localhost:7777/predict", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(body),
            signal: controller.signal,
          });

          if (!res.ok) {
            throw new Error(`Server returned ${res.status}`);
          }

          const data = await res.json();

          // Expecting an array of objects
          if (Array.isArray(data)) {
            setResults(data.slice(0, 50)); // limit to avoid huge renders
          } else if (data.analogs && Array.isArray(data.analogs)) {
            // fallback if response wrapped
            setResults(data.analogs);
          } else {
            setResults([]);
          }
        } catch (e) {
          if (e.name !== "AbortError") {
            console.error(e);
            setError(e.message || "Fetch error");
            setResults([]);
          }
        } finally {
          setLoading(false);
        }
      }

      doFetch();
    }, 300);

    return () => {
      if (debounceRef.current) clearTimeout(debounceRef.current);
    };
  }, [searchQuery]);

  return (
    <div className="catalog-container">
      <header className="catalog-header">
        <div className="catalog-header-content">
          <h1 className="catalog-title">Каталог</h1>
          <div className="catalog-search-wrapper">
            <div className="catalog-search">
              <Search className="search-icon" />
              <input
                type="text"
                placeholder="Поиск по товарам"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="search-input"
              />
            </div>
          </div>
        </div>
      </header>
      <main className="catalog-main">
        {/* When search is empty, show nothing */}
        {!searchQuery || searchQuery.trim() === "" ? (
          <div className="catalog-empty">
            <h3 className="empty-title">Введите запрос для поиска</h3>
          </div>
        ) : loading ? (
          <div className="catalog-empty">
            <h3 className="empty-title">Загрузка...</h3>
          </div>
        ) : error ? (
          <div className="catalog-empty">
            <h3 className="empty-title">Ошибка: {error}</h3>
          </div>
        ) : results.length === 0 ? (
          <div className="catalog-empty">
            <h3 className="empty-title">Результаты не найдены</h3>
          </div>
        ) : (
          <div className="catalog-list">
            {results.map((product, idx) => (
              <div className="product-card-item" key={product["Артикул"] || idx}>
                <img
                  src="/image.png"
                  alt={product["Наименование"] || "product"}
                  className="product-card-item-image"
                />
                <div className="product-card-item-info">
                  {Object.entries(product).map(([k, v]) => (
                    <div key={k}>
                      <b>{k}:</b> {v === null || v === "null" ? "-" : String(v)}
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}
