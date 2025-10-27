import { useState, useEffect, Fragment, useRef } from "react";
import { FileUpload } from "./FileUpload";
import {
  Package,
  Upload,
  XCircle,
  Search,
  ChevronDown,
  ChevronUp,
} from "lucide-react";
import { electricalProducts } from "../utils/electricalData";
import "../styles/AdminPanel.css";

export function AdminPanel() {
  const [products, setProducts] = useState([]);
  const [filteredProducts, setFilteredProducts] = useState([]);
  const [loading, setLoading] = useState(false);
  const [searchLoading, setSearchLoading] = useState(false);
  const [searchError, setSearchError] = useState(null);
  const [searchResults, setSearchResults] = useState(null);
  const [searchQuery, setSearchQuery] = useState("");
  const searchDebounceRef = useRef(null);
  const searchAbortRef = useRef(null);
  const [activeTab, setActiveTab] = useState("products");
  const [openRows, setOpenRows] = useState({});

  useEffect(() => {
    // use local test data for admin view
    setProducts(electricalProducts || []);
    setLoading(false);
  }, []);

  useEffect(() => {
    filterProducts();
  }, [products, searchQuery]);

  const filterProducts = () => {
    let filtered = [...products];

    // If there's an active searchQuery, we won't filter locally here —
    // the search will be performed against the backend endpoint.
    if (searchQuery && searchQuery.trim() !== "") {
      filtered = filtered; // keep full list, UI will show backend results instead
    } else {
      // local filter by name/article when no backend search is active
      if (searchQuery) {
        const query = searchQuery.toLowerCase();
        filtered = filtered.filter((product) => {
          return (
            (product.article || "").toLowerCase().includes(query) ||
            (product.name || "").toLowerCase().includes(query)
          );
        });
      }
    }

    setFilteredProducts(filtered);
  };

  // Backend search by article with 1s debounce
  useEffect(() => {
    // clear previous debounce
    if (searchDebounceRef.current) clearTimeout(searchDebounceRef.current);

    // if query empty - clear search results and abort any inflight request
    if (!searchQuery || searchQuery.trim() === "") {
      if (searchAbortRef.current) searchAbortRef.current.abort();
      setSearchResults(null);
      setSearchLoading(false);
      setSearchError(null);
      return;
    }

    // start debounce (1 second)
    searchDebounceRef.current = setTimeout(() => {
      // abort previous
      if (searchAbortRef.current) searchAbortRef.current.abort();

      const controller = new AbortController();
      searchAbortRef.current = controller;

      const doSearch = async () => {
        setSearchLoading(true);
        setSearchError(null);
        try {
          const article = encodeURIComponent(searchQuery.trim());
          const res = await fetch(`http://localhost:7777/frontend/search/${article}`, {
            method: "GET",
            signal: controller.signal,
          });

          if (res.status === 404) {
            // no match
            setSearchResults([]);
            return;
          }

          if (!res.ok) throw new Error(`Server returned ${res.status}`);

          const data = await res.json();

          // route returns single object (or maybe {analogs: [...]}) — normalize to array
          if (data === null) {
            setSearchResults([]);
          } else if (Array.isArray(data)) {
            setSearchResults(data);
          } else if (data.analogs && Array.isArray(data.analogs)) {
            setSearchResults(data.analogs);
          } else {
            // single object
            setSearchResults([data]);
          }
        } catch (e) {
          if (e.name !== "AbortError") {
            console.error(e);
            setSearchError(e.message || "Search error");
            setSearchResults([]);
          }
        } finally {
          setSearchLoading(false);
        }
      };

      doSearch();
    }, 1000);

    return () => {
      if (searchDebounceRef.current) clearTimeout(searchDebounceRef.current);
    };
  }, [searchQuery]);
  const handleFileUpload = async (uploadedProducts) => {
    // merge uploaded (if any) into local products list
    if (Array.isArray(uploadedProducts) && uploadedProducts.length > 0) {
      setProducts((prev) => [...uploadedProducts, ...prev]);
    }
  };

  const handleDeleteProduct = (article) => {
    if (!confirm("Вы уверены, что хотите удалить этот товар?")) return;
    setProducts((prev) => prev.filter((p) => p.article !== article));
  };

  const toggleRow = (article) => {
    setOpenRows((prev) => ({ ...prev, [article]: !prev[article] }));
  };

  // map product object keys to Russian labels (same as in catalog)
  const characteristicLabels = {
    manufacturer: "Производитель",
    line: "Линейка",
    poles: "Количество полюсов",
    nominalCurrent: "Номинальный ток (А)",
    breakingCapacity: "Отключающая способность (кА)",
    curveType: "Тип кривой",
    modules: "Количество модулей (9мм)",
  };
  const charOrder = [
    "manufacturer",
    "line",
    "poles",
    "nominalCurrent",
    "breakingCapacity",
    "curveType",
    "modules",
  ];

  return (
    <div className="admin-container">
      {/* Header */}
      <header className="admin-header">
        <div className="admin-header-content">
          <h1 className="admin-title">Панель администратора</h1>

          {/* Tabs */}
          <div className="admin-tabs">
            <button
              className={`admin-tab${
                activeTab === "products" ? " active" : ""
              }`}
              onClick={() => setActiveTab("products")}
            >
              <Package className="tab-icon" />
              Все товары ({products.length})
            </button>
            <button
              className={`admin-tab${activeTab === "upload" ? " active" : ""}`}
              onClick={() => setActiveTab("upload")}
            >
              <Upload className="tab-icon" />
              Загрузка файлов
            </button>
          </div>
        </div>
      </header>

      <div className="admin-content">
        {/* Upload Section */}
        {activeTab === "upload" && (
          <div className="upload-section">
            <div className="upload-wrapper">
              <FileUpload onUploadComplete={handleFileUpload} />
              <div className="upload-info">
                <h3 className="upload-info-title">
                  Инструкция по загрузке файлов
                </h3>
                <ul className="upload-info-list">
                  <li>• Поддерживается формат: XLSX</li>
                  <li>
                    • После загрузки товары появятся в списке всех товаров
                  </li>
                  <li>
                    • При нахождении новой категории товаров необходимо отметить критические поля для корректного поиска аналогов
                  </li>
                </ul>
              </div>
            </div>
          </div>
        )}

        {/* Products Section */}
        {activeTab === "products" && (
          <div className="products-section">
            {/* Search */}
            <div className="products-search-wrapper">
              <div className="products-search">
                <Search className="search-icon" />
                <input
                  type="text"
                  placeholder="Поиск по артикулу..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="search-input"
                />
              </div>
            </div>

            {
              // Determine whether we are doing a backend search or showing local products
              (() => {
                const usingSearch = searchQuery && searchQuery.trim() !== "";
                if (usingSearch) {
                  if (searchLoading) {
                    return (
                      <div className="products-loading">
                        <div className="loading-spinner"></div>
                        <p className="loading-text">Поиск...</p>
                      </div>
                    );
                  }

                  if (searchError) {
                    return (
                      <div className="products-empty">
                        <p className="empty-text">Ошибка: {searchError}</p>
                      </div>
                    );
                  }

                  if (!searchResults || searchResults.length === 0) {
                    return (
                      <div className="products-empty">
                        <Package className="empty-icon" />
                        <p className="empty-text">Результатов не найдено</p>
                      </div>
                    );
                  }

                  return (
                    <div className="products-table-wrapper">
                      <table className="products-table">
                        <thead>
                          <tr>
                            <th>Артикул</th>
                            <th>Наименование</th>
                          </tr>
                        </thead>
                        <tbody>
                          {searchResults.map((product, idx) => {
                            const idKey = product.article || product["Артикул"] || `${idx}`;
                            const articleVal = product.article || product["Артикул"] || "-";
                            const nameVal = product.name || product["Наименование"] || "-";
                            return (
                              <Fragment key={idKey}>
                                <tr>
                                  <td>{articleVal}</td>
                                  <td>{nameVal}</td>
                                  <td>
                                    <div
                                      style={{
                                        display: "flex",
                                        gap: "0.5rem",
                                        justifyContent: "space-between",
                                      }}
                                    >
                                      <button
                                        onClick={() => toggleRow(idKey)}
                                        className="admin-char"
                                        aria-expanded={!!openRows[idKey]}
                                      >
                                        {openRows[idKey] ? (
                                          <>
                                            Характеристики
                                            <ChevronUp className="tab-icon" />
                                          </>
                                        ) : (
                                          <>
                                            Характеристики
                                            <ChevronDown className="tab-icon" />
                                          </>
                                        )}
                                      </button>
                                    </div>
                                  </td>
                                </tr>

                                <tr className="characteristics-row">
                                  <td colSpan={3} style={{ padding: 0, borderTop: "none" }}>
                                    <div className={`collapsible ${openRows[idKey] ? "open" : ""}`}>
                                      <div className="collapsible-inner">
                                        <div style={{ padding: "1rem" }}>
                                          {/* If the object uses Russian keys (backend), iterate over entries and show bold keys */}
                                          {product["Артикул"] ? (
                                            Object.entries(product).map(([k, v]) => (
                                              <div
                                                key={k}
                                                style={{
                                                  display: "flex",
                                                  justifyContent: "space-between",
                                                  padding: "0.25rem 0",
                                                  borderBottom: "1px solid var(--border)",
                                                }}
                                              >
                                                <div style={{ color: "var(--muted-foreground)" }}>
                                                  <b>{k}</b>
                                                </div>
                                                <div style={{ color: "var(--foreground)" }}>
                                                  {v !== null && v !== undefined ? String(v) : "-"}
                                                </div>
                                              </div>
                                            ))
                                          ) : (
                                            // local product: keep existing mapped labels/order
                                            charOrder.map((k) => {
                                              if (!(k in product)) return null;
                                              const value = product[k];
                                              const label = characteristicLabels[k] || k;
                                              return (
                                                <div
                                                  key={k}
                                                  style={{
                                                    display: "flex",
                                                    justifyContent: "space-between",
                                                    padding: "0.25rem 0",
                                                    borderBottom: "1px solid var(--border)",
                                                  }}
                                                >
                                                  <div style={{ color: "var(--muted-foreground)" }}>{label}</div>
                                                  <div style={{ color: "var(--foreground)" }}>
                                                    {value !== null && value !== undefined ? String(value) : "-"}
                                                  </div>
                                                </div>
                                              );
                                            })
                                          )}
                                        </div>
                                      </div>
                                    </div>
                                  </td>
                                </tr>
                              </Fragment>
                            );
                          })}
                        </tbody>
                      </table>
                    </div>
                  );
                }

                // When nothing is entered in the search input, show nothing (prompt)
                return (
                  <div className="products-empty">
                    <h3 className="empty-title">Введите артикул для поиска</h3>
                  </div>
                );
              })()
            }
          </div>
        )}
      </div>
    </div>
  );
}
