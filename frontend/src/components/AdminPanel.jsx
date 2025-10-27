import { useState, useEffect, Fragment } from "react";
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
  const [searchQuery, setSearchQuery] = useState("");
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

    if (searchQuery) {
      const query = searchQuery.toLowerCase();
      filtered = filtered.filter((product) => {
        return (
          (product.article || "").toLowerCase().includes(query) ||
          (product.name || "").toLowerCase().includes(query)
        );
      });
    }

    setFilteredProducts(filtered);
  };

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
                    • Файл должен содержать колонки: name (название),
                    description (описание), price (цена), category (категория)
                  </li>
                  <li>
                    • Дополнительные колонки будут добавлены как характеристики
                    товара
                  </li>
                  <li>
                    • После загрузки товары появятся в списке всех товаров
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

            {loading ? (
              <div className="products-loading">
                <div className="loading-spinner"></div>
                <p className="loading-text">Загрузка...</p>
              </div>
            ) : filteredProducts.length === 0 ? (
              <div className="products-empty">
                <Package className="empty-icon" />
                <p className="empty-text">Товары не найдены</p>
              </div>
            ) : (
              <div className="products-table-wrapper">
                <table className="products-table">
                  <thead>
                    <tr>
                      <th>Артикул</th>
                      <th>Наименование</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filteredProducts.map((product) => (
                      <Fragment key={product.article}>
                        <tr>
                          <td>{product.article}</td>
                          <td>{product.name}</td>
                          <td>
                            <div
                              style={{
                                display: "flex",
                                gap: "0.5rem",
                                justifyContent: "space-between",
                              }}
                            >
                              <button
                                onClick={() => toggleRow(product.article)}
                                className="admin-char"
                                aria-expanded={!!openRows[product.article]}
                              >
                                {openRows[product.article] ? (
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
                              <button
                                onClick={() =>
                                  handleDeleteProduct(product.article)
                                }
                                className="delete-button"
                              >
                                <XCircle className="delete-icon" />
                                Удалить
                              </button>
                            </div>
                          </td>
                        </tr>

                        <tr className="characteristics-row">
                          <td
                            colSpan={3}
                            style={{ padding: 0, borderTop: "none" }}
                          >
                            <div
                              className={`collapsible ${
                                openRows[product.article] ? "open" : ""
                              }`}
                            >
                              <div className="collapsible-inner">
                                <div style={{ padding: "1rem" }}>
                                  {charOrder.map((k) => {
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
                                          borderBottom:
                                            "1px solid var(--border)",
                                        }}
                                      >
                                        <div
                                          style={{
                                            color: "var(--muted-foreground)",
                                          }}
                                        >
                                          {label}
                                        </div>
                                        <div
                                          style={{ color: "var(--foreground)" }}
                                        >
                                          {value !== null && value !== undefined
                                            ? String(value)
                                            : "-"}
                                        </div>
                                      </div>
                                    );
                                  })}
                                </div>
                              </div>
                            </div>
                          </td>
                        </tr>
                      </Fragment>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
