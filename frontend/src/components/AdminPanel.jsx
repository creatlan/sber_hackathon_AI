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
  const [modalOpen, setModalOpen] = useState(false);
  const [modalTaskId, setModalTaskId] = useState(null);
  const [modalStatus, setModalStatus] = useState(null);
  const [modalProgress, setModalProgress] = useState(0);
  const [modalResult, setModalResult] = useState(null);
  const modalPollRef = useRef(null);
  const [modalSelections, setModalSelections] = useState({});
  const [modalSaving, setModalSaving] = useState(false);

  useEffect(() => {
    return () => {
      if (modalPollRef.current) {
        clearInterval(modalPollRef.current);
        modalPollRef.current = null;
      }
    };
  }, []);

  // prevent background scrolling while modal open
  useEffect(() => {
    if (modalOpen) {
      document.body.style.overflow = "hidden";
    } else {
      document.body.style.overflow = "";
    }
    return () => {
      document.body.style.overflow = "";
    };
  }, [modalOpen]);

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
  const handleFileUpload = async (taskOrData) => {
    // FileUpload now returns a task_id (string) for polling
    if (!taskOrData) return;

    // if it's an object with task_id
    const taskId = typeof taskOrData === "string" ? taskOrData : taskOrData.task_id || null;
    if (!taskId) {
      // fallback: if received products array directly, merge
      if (Array.isArray(taskOrData) && taskOrData.length > 0) {
        setProducts((prev) => [...taskOrData, ...prev]);
      }
      return;
    }

    // open modal and start polling status
    setModalOpen(true);
    setModalTaskId(taskId);
    setModalStatus("queued");
    setModalProgress(0);
    setModalResult(null);

    // clear any existing poll
    if (modalPollRef.current) {
      clearInterval(modalPollRef.current);
    }

    modalPollRef.current = setInterval(async () => {
      try {
        const res = await fetch(`http://localhost:7777/frontend/xlsx_status/${taskId}`);
        if (!res.ok) {
          const txt = await res.text();
          console.error("status fetch failed", txt);
          return;
        }
        const data = await res.json();
        setModalStatus(data.status);
        setModalProgress(data.progress || 0);
        // normalize result.new_categories to an array of category objects
        let result = data.result || null;
        if (result && result.new_categories && !Array.isArray(result.new_categories)) {
          try {
            const obj = result.new_categories;
            // convert mapping { fieldName: type } into single category with fields array
            const fields = Object.entries(obj).map(([k, v]) => ({ name: k, type: v }));
            result = { ...result, new_categories: [ { category_id: data.task_id || modalTaskId || 'detected-1', category_name: 'Новая категория', fields } ] };
          } catch (e) {
            // leave as-is on error
          }
        }
        setModalResult(result || null);

        if (data.status === "completed") {
          // ingest completed; close poll after short delay
          clearInterval(modalPollRef.current);
          modalPollRef.current = null;
          setTimeout(() => setModalOpen(false), 1200);
          // if returned ingested rows, optionally merge
          if (data.result && data.result.ingested_count) {
            // no automatic merging for now
          }
        } else if (data.status === "needs_review") {
          // stop polling and show result for admin review
          clearInterval(modalPollRef.current);
          modalPollRef.current = null;
          // initialize selections with sensible defaults
          try {
            const nc = (result || data.result)?.new_categories || [];
            const sel = {};
            nc.forEach((cat) => {
              sel[cat.category_id] = {};
              (cat.fields || []).forEach((f) => {
                if (isNumericType(f.type)) sel[cat.category_id][f.name] = "equal";
                else sel[cat.category_id][f.name] = "important";
              });
            });
            setModalSelections(sel);
          } catch (e) {
            setModalSelections({});
          }
        } else if (data.status === "failed") {
          clearInterval(modalPollRef.current);
          modalPollRef.current = null;
        }
      } catch (e) {
        console.error("poll error", e);
      }
    }, 2000);
  };

  const handleDeleteProduct = (article) => {
    if (!confirm("Вы уверены, что хотите удалить этот товар?")) return;
    setProducts((prev) => prev.filter((p) => p.article !== article));
  };

  const toggleRow = (article) => {
    setOpenRows((prev) => ({ ...prev, [article]: !prev[article] }));
  };

  const handleSelectionChange = (categoryId, fieldName, value) => {
    setModalSelections((prev) => {
      const next = { ...prev };
      if (!next[categoryId]) next[categoryId] = {};
      next[categoryId][fieldName] = value;
      return next;
    });
  };

  const handleSaveSelections = async () => {
    if (!modalTaskId || !modalResult) return;
    setModalSaving(true);
    try {
      const accepted_categories = (modalResult.new_categories || []).map((cat) => {
        const fields = (cat.fields || []).map((f) => ({
          name: f.name,
          type: f.type,
          rule: (modalSelections[cat.category_id] || {})[f.name] || (isNumericType(f.type) ? "equal" : "important"),
        }));
        return {
          category_id: cat.category_id,
          category_name: cat.category_name,
          fields,
        };
      });

      const body = { task_id: modalTaskId, accepted_categories };

      const res = await fetch(`http://localhost:7777/frontend/xlsx_status/update_properties/${encodeURIComponent(modalTaskId)}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });

      if (!res.ok) {
        const txt = await res.text();
        throw new Error(txt || `Status ${res.status}`);
      }

      const data = await res.json();
      // assume { ok: true } on success
      if (data && data.ok) {
        // show success and close
        setModalSaving(false);
        setModalOpen(false);
        setModalResult(null);
        setModalSelections({});
      } else {
        setModalSaving(false);
        alert("Сервер вернул неожиданное значение: " + JSON.stringify(data));
      }
    } catch (e) {
      console.error("save error", e);
      setModalSaving(false);
      alert("Ошибка при сохранении: " + (e.message || e));
    }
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

  // treat these types as numeric for rule selection (backend may return 'int' or 'float')
  const numericTypes = ["numeric", "int", "float", "number"];
  const isNumericType = (t) => numericTypes.includes(String(t || "").toLowerCase());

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
                {/* Modal for upload status and new-category review */}
                {modalOpen && (
                  <div className="modal-overlay">
                    <div className="modal-card">
                      <h3>Статус загрузки</h3>
                      <p>Task ID: {modalTaskId}</p>
                      <p>Статус: {modalStatus}</p>
                      <p>Прогресс: {modalProgress}%</p>

                      {modalStatus === "processing" && <p>Обработка...</p>}

                      {modalStatus === "completed" && (
                        <div>
                          <p>Загрузка завершена. Ничего нового не найдено.</p>
                          <button onClick={() => setModalOpen(false)}>Закрыть</button>
                        </div>
                      )}

                      {modalStatus === "failed" && (
                        <div>
                          <p>Ошибка обработки</p>
                          <pre style={{ whiteSpace: "pre-wrap" }}>{JSON.stringify(modalResult)}</pre>
                          <button onClick={() => setModalOpen(false)}>Закрыть</button>
                        </div>
                      )}

                      {modalStatus === "needs_review" && modalResult && (
                        <div>
                          <h4>Найдены новые категории (требуется проверка)</h4>

                          {(modalResult.new_categories || []).length > 0 ? (
                            (modalResult.new_categories || []).map((cat) => (
                              <div key={cat.category_id} className="detected-category">
                                <h5 style={{ margin: "0.25rem 0" }}>{cat.category_name}</h5>

                                <div style={{ overflow: "auto" }}>
                                  <table style={{ width: "100%", borderCollapse: "collapse" }}>
                                    <thead>
                                      <tr>
                                        <th style={{ textAlign: "left", padding: "0.25rem", borderBottom: "1px solid var(--border)" }}>Поле</th>
                                        <th style={{ textAlign: "left", padding: "0.25rem", borderBottom: "1px solid var(--border)" }}>Тип</th>
                                        <th style={{ textAlign: "left", padding: "0.25rem", borderBottom: "1px solid var(--border)" }}>Правило</th>
                                      </tr>
                                    </thead>
                                    <tbody>
                                      {(cat.fields || []).map((f) => (
                                        <tr key={f.name}>
                                          <td style={{ padding: "0.25rem", borderBottom: "1px solid var(--border)" }}>{f.name}</td>
                                          <td style={{ padding: "0.25rem", borderBottom: "1px solid var(--border)" }}>{f.type}</td>
                                          <td style={{ padding: "0.25rem", borderBottom: "1px solid var(--border)" }}>
                                            {isNumericType(f.type) ? (
                                              <select value={(modalSelections[cat.category_id] || {})[f.name] || "equal"} onChange={(e) => handleSelectionChange(cat.category_id, f.name, e.target.value)}>
                                                <option value="greater">Больше</option>
                                                <option value="greater_or_equal">Больше или равно</option>
                                                <option value="equal">Равно</option>
                                                <option value="less_or_equal">Меньше или равно</option>
                                                <option value="less">Меньше</option>
                                                <option value="ignore">Не важно</option>
                                              </select>
                                            ) : (
                                              <select value={(modalSelections[cat.category_id] || {})[f.name] || "important"} onChange={(e) => handleSelectionChange(cat.category_id, f.name, e.target.value)}>
                                                <option value="important">Важно</option>
                                                <option value="ignore">Не важно</option>
                                              </select>
                                            )}
                                          </td>
                                        </tr>
                                      ))}
                                    </tbody>
                                  </table>
                                </div>

                              </div>
                            ))
                          ) : (
                            <p>Нет новых категорий для проверки.</p>
                          )}

                          <div style={{ marginTop: "1.25rem", display: "flex", gap: "0.75rem" }}>
                            <button className="save-button" onClick={handleSaveSelections} disabled={modalSaving}>{modalSaving ? "Сохранение..." : "Сохранить"}</button>
                          </div>
                        </div>
                      )}
                    </div>
                  </div>
                )}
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
                                        justifyContent: "flex-end",
                                        alignItems: "center",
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

                                      {/* Placeholder delete button — local-only for now */}
                                      <button
                                        type="button"
                                        onClick={() => handleDeleteProduct(idKey)}
                                        style={{
                                          background: "transparent",
                                          color: "var(--destructive)",
                                          border: "1px solid rgba(212,24,61,0.12)",
                                          padding: "0.35rem 0.6rem",
                                          borderRadius: "0.35rem",
                                          cursor: "pointer",
                                        }}
                                      >
                                        Удалить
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
