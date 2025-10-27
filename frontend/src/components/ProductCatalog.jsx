import { useState } from "react";
import { electricalProducts } from "../utils/electricalData";
import { Search } from "lucide-react";
import "../styles/ProductCatalog.css";

export function ProductCatalog() {
  const [searchQuery, setSearchQuery] = useState("");

  // Фильтрация по поиску
  const filteredProducts = electricalProducts
    .filter((product) => {
      const query = searchQuery.toLowerCase();
      return (
        product.name.toLowerCase().includes(query) ||
        product.article.toLowerCase().includes(query) ||
        product.manufacturer.toLowerCase().includes(query) ||
        (product.line && product.line.toLowerCase().includes(query))
      );
    })
    .slice(0, 6);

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
        {filteredProducts.length === 0 ? (
          <div className="catalog-empty">
            <h3 className="empty-title">Товары не найдены</h3>
            <p className="empty-text">Попробуйте изменить параметры поиска.</p>
          </div>
        ) : (
          <div className="catalog-list">
            {filteredProducts.map((product, idx) => (
              <div className="product-card-item" key={product.article || idx}>
                <img
                  src="/image.png"
                  alt={product.name}
                  className="product-card-item-image"
                />
                <div className="product-card-item-info">
                  <div>
                    <b>Артикул:</b> {product.article}
                  </div>
                  <div>
                    <b>Наименование:</b> {product.name}
                  </div>
                  <div>
                    <b>Производитель:</b> {product.manufacturer}
                  </div>
                  <div>
                    <b>Линейка:</b> {product.line}
                  </div>
                  <div>
                    <b>Количество полюсов:</b> {product.poles}
                  </div>
                  <div>
                    <b>Номинальный ток (А):</b> {product.nominalCurrent}
                  </div>
                  <div>
                    <b>Отключающая способность (кА):</b>{" "}
                    {product.breakingCapacity !== null
                      ? product.breakingCapacity
                      : "-"}
                  </div>
                  <div>
                    <b>Тип кривой:</b> {product.curveType || "-"}
                  </div>
                  <div>
                    <b>Количество модулей (9мм):</b> {product.modules}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}
