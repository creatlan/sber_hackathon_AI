import { useState } from "react";
import { ProductCatalog } from "./components/ProductCatalog";
import { AdminPanel } from "./components/AdminPanel";
import { Package, Settings } from "lucide-react";
import logo from "/logo.png";
import "./styles/App.css";

export default function App() {
  const [view, setView] = useState("catalog");

  return (
    <div className="app-container">
      {/* Navigation */}
      <nav className="app-nav">
        <div className="app-nav-content">
          <div className="app-nav-left">
            <img
              src={logo}
              alt="Systeme Electric"
              className="app-logo"
              onClick={() => setView("catalog")}
            />
          </div>

          <div className="app-nav-buttons">
            <button
              onClick={() => setView("catalog")}
              className={`app-nav-button ${view === "catalog" ? "active" : ""}`}
            >
              <Package className="nav-icon" />
              Каталог
            </button>
            <button
              onClick={() => setView("admin")}
              className={`app-nav-button ${view === "admin" ? "active" : ""}`}
            >
              <Settings className="nav-icon" />
              Администрирование
            </button>
          </div>
        </div>
      </nav>

      {/* Content */}
      {view === "catalog" ? <ProductCatalog /> : <AdminPanel />}
    </div>
  );
}
