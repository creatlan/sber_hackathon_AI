import { useState, useEffect } from 'react';
import { FileUpload } from './FileUpload';
import { Package, Upload, XCircle, Search } from 'lucide-react';
import { projectId, publicAnonKey } from '../utils/supabase/info';
import '../styles/AdminPanel.css';

export function AdminPanel() {
  const [products, setProducts] = useState([]);
  const [filteredProducts, setFilteredProducts] = useState([]);
  const [loading, setLoading] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');

  useEffect(() => {
    fetchProducts();
  }, []);

  useEffect(() => {
    filterProducts();
  }, [products, searchQuery]);

  const fetchProducts = async () => {
    setLoading(true);
    try {
      const response = await fetch(
        `https://${projectId}.supabase.co/functions/v1/make-server-d3405108/products`,
        {
          headers: {
            'Authorization': `Bearer ${publicAnonKey}`,
          },
        }
      );

      if (!response.ok) {
        throw new Error('Failed to fetch products');
      }

      const data = await response.json();
      setProducts(data.products || []);
    } catch (error) {
      console.error('Error fetching products:', error);
      alert('Ошибка загрузки товаров');
    } finally {
      setLoading(false);
    }
  };

  const filterProducts = () => {
    let filtered = [...products];

    if (searchQuery) {
      const query = searchQuery.toLowerCase();
      filtered = filtered.filter((product) => {
        const articleNumber = product.characteristics?.['Артикул'] || '';
        return articleNumber.toLowerCase().includes(query);
      });
    }

    setFilteredProducts(filtered);
  };

  const handleFileUpload = async (uploadedProducts) => {
    await fetchProducts();
  };

  const handleDeleteProduct = async (productId) => {
    if (!confirm('Вы уверены, что хотите удалить этот товар?')) {
      return;
    }

    try {
      const response = await fetch(
        `https://${projectId}.supabase.co/functions/v1/make-server-d3405108/products/${productId}`,
        {
          method: 'DELETE',
          headers: {
            'Authorization': `Bearer ${publicAnonKey}`,
          },
        }
      );

      if (!response.ok) {
        throw new Error('Failed to delete product');
      }

      await fetchProducts();
      alert('Товар успешно удален');
    } catch (error) {
      console.error('Error deleting product:', error);
      alert('Ошибка удаления товара');
    }
  };

  return (
    <div className="admin-container">
      {/* Header */}
      <header className="admin-header">
        <div className="admin-header-content">
          <h1 className="admin-title">Панель администратора</h1>
          
          {/* Tabs */}
          <div className="admin-tabs">
            <button className="admin-tab active">
              <Upload className="tab-icon" />
              Загрузка файлов
            </button>
            <button className="admin-tab">
              <Package className="tab-icon" />
              Все товары ({products.length})
            </button>
          </div>
        </div>
      </header>

      <div className="admin-content">
        {/* Upload Section */}
        <div className="upload-section">
          <div className="upload-wrapper">
            <FileUpload onUploadComplete={handleFileUpload} />
            
            <div className="upload-info">
              <h3 className="upload-info-title">Инструкция по загрузке файлов</h3>
              <ul className="upload-info-list">
                <li>• Поддерживается формат: XLSX</li>
                <li>• Файл должен содержать колонки: name (название), description (описание), price (цена), category (категория)</li>
                <li>• Дополнительные колонки будут добавлены как характеристики товара</li>
                <li>• После загрузки товары появятся в списке всех товаров</li>
              </ul>
            </div>
          </div>
        </div>

        {/* Products Section */}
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
                    <th>Название</th>
                    <th>Категория</th>
                    <th>Цена</th>
                    <th>Статус</th>
                    <th>Действия</th>
                  </tr>
                </thead>
                <tbody>
                  {filteredProducts.map((product) => (
                    <tr key={product.id}>
                      <td>{product.name}</td>
                      <td>{product.category}</td>
                      <td className="price-cell">{product.price.toLocaleString('ru-RU')} ₽</td>
                      <td>
                        <span className={`status-badge ${product.status}`}>
                          {product.status === 'approved' ? 'Утверждено' : 'На утверждении'}
                        </span>
                      </td>
                      <td>
                        <button
                          onClick={() => handleDeleteProduct(product.id)}
                          className="delete-button"
                        >
                          <XCircle className="delete-icon" />
                          Удалить
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
