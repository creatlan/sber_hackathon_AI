import { useState } from 'react';
import { ChevronDown, ChevronUp } from 'lucide-react';
import { ImageWithFallback } from './figma/ImageWithFallback';
import '../styles/ProductCard.css';

export function ProductCard({ product }) {
  const [isExpanded, setIsExpanded] = useState(false);

  const mainCharacteristics = [
    'Производитель',
    'Линейка',
    'Количество полюсов',
    'Ном. ток (А)',
    'Откл. способность (кА)',
    'Тип кривой',
    'Количество модулей',
    'Артикул',
  ];

  return (
    <div className="product-card">
      {/* Image */}
      <div className="product-image-wrapper">
        <ImageWithFallback
          src={product.imageUrl}
          alt={product.name}
          className="product-image"
        />
      </div>

      {/* Content */}
      <div className="product-content">
        {/* Category */}
        <div className="product-category">
          {product.category}
        </div>

        {/* Name */}
        <h3 className="product-name">
          {product.name}
        </h3>

        {/* Short Description */}
        <p className="product-description">
          {product.shortDescription || product.description}
        </p>

        {/* Main Characteristics */}
        <div className="product-characteristics">
          {mainCharacteristics.map((key) => {
            const value = product.characteristics[key];
            if (!value || value === '-') return null;
            
            return (
              <div key={key} className="characteristic-row">
                <span className="characteristic-label">{key}:</span>
                <span className="characteristic-value">{value}</span>
              </div>
            );
          })}
        </div>

        {/* Price */}
        <div className="product-price">
          {product.price.toLocaleString('ru-RU')} ₽
        </div>

        {/* Expand Button */}
        <button
          onClick={() => setIsExpanded(!isExpanded)}
          className="product-expand-button"
        >
          {isExpanded ? (
            <>
              Свернуть
              <ChevronUp className="expand-icon" />
            </>
          ) : (
            <>
              Подробнее
              <ChevronDown className="expand-icon" />
            </>
          )}
        </button>

        {/* Expanded Content */}
        {isExpanded && (
          <div className="product-expanded">
            {/* Full Description */}
            <div className="expanded-section">
              <h4 className="expanded-title">Описание</h4>
              <p className="expanded-text">
                {product.description}
              </p>
            </div>

            {/* All Characteristics */}
            {Object.keys(product.characteristics).length > 0 && (
              <div className="expanded-section">
                <h4 className="expanded-title">Технические характеристики</h4>
                <div className="characteristics-table">
                  {Object.entries(product.characteristics).map(([key, value]) => (
                    <div key={key} className="characteristics-row">
                      <span className="characteristics-key">{key}:</span>
                      <span className="characteristics-value">{value}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Analogs */}
            {product.analogs && product.analogs.length > 0 && (
              <div className="expanded-section">
                <h4 className="expanded-title">Аналоги</h4>
                <div className="analogs-list">
                  {product.analogs.map((analog, index) => (
                    <span key={index} className="analog-tag">
                      {analog}
                    </span>
                  ))}
                </div>
              </div>
            )}

            {/* Reviews */}
            {product.reviews && product.reviews.length > 0 && (
              <div className="expanded-section">
                <h4 className="expanded-title">Отзывы</h4>
                <div className="reviews-list">
                  {product.reviews.map((review, index) => (
                    <div key={index} className="review-item">
                      <div className="review-header">
                        <span className="review-stars">★★★★★</span>
                        <span className="review-author">{review.author}</span>
                      </div>
                      <p className="review-text">{review.text}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
