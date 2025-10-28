import { useState, useRef } from "react";
import {
  Upload,
  FileSpreadsheet,
  AlertCircle,
  CheckCircle,
} from "lucide-react";
import { projectId, publicAnonKey } from "../utils/supabase/info";
import "../styles/FileUpload.css";

export function FileUpload({ onUploadComplete }) {
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(false);
  const fileInputRef = useRef(null);

  const handleFileSelect = async (event) => {
    const file = event.target.files?.[0];
    if (!file) return;

    // Validate file type - only XLSX
    const validTypes = [
      "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
      "application/vnd.ms-excel",
    ];

    if (!validTypes.includes(file.type) && !file.name.endsWith(".xlsx")) {
      setError("Поддерживаются только файлы формата XLSX");
      return;
    }

    setUploading(true);
    setError(null);
    setSuccess(false);
    setProgress(0);

    try {
      // Simulate progress
      const progressInterval = setInterval(() => {
        setProgress((prev) => Math.min(prev + 10, 90));
      }, 200);

      const formData = new FormData();
      formData.append("file", file);

      // POST file to local backend upload endpoint
      const response = await fetch(`http://localhost:7777/frontend/upload_xlsx/`, {
        method: "POST",
        body: formData,
      });

      clearInterval(progressInterval);

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.error || "Failed to upload file");
      }

      const data = await response.json();
      setProgress(100);
      setSuccess(true);

      // Call the callback with the returned task id (for status polling)
      if (data && data.task_id) {
        onUploadComplete(data.task_id);
      } else {
        // fallback: pass full response
        onUploadComplete(data);
      }

      // Reset after 2 seconds
      setTimeout(() => {
        setSuccess(false);
        setProgress(0);
        if (fileInputRef.current) {
          fileInputRef.current.value = "";
        }
      }, 2000);
    } catch (err) {
      console.error("Upload error:", err);
      setError(
        err instanceof Error ? err.message : "Ошибка при загрузке файла"
      );
      setProgress(0);
    } finally {
      setUploading(false);
    }
  };

  const handleDragOver = (event) => {
    event.preventDefault();
  };

  const handleDrop = (event) => {
    event.preventDefault();
    const file = event.dataTransfer.files[0];
    if (file && fileInputRef.current) {
      const dataTransfer = new DataTransfer();
      dataTransfer.items.add(file);
      fileInputRef.current.files = dataTransfer.files;
      handleFileSelect({ target: fileInputRef.current });
    }
  };

  return (
    <div className="file-upload-container">
      <h2 className="file-upload-title">Загрузка товаров</h2>

      <div
        onDragOver={handleDragOver}
        onDrop={handleDrop}
        className="file-upload-dropzone"
      >
        <input
          ref={fileInputRef}
          type="file"
          accept=".xlsx"
          onChange={handleFileSelect}
          className="file-upload-input"
          id="file-upload"
        />

        <label htmlFor="file-upload" className="file-upload-label">
          <div className="file-upload-content">
            {uploading ? (
              <>
                <div className="upload-spinner"></div>
                <p className="upload-status">Обработка файла...</p>
                <div className="upload-progress-bar">
                  <div
                    className="upload-progress-fill"
                    style={{ width: `${progress}%` }}
                  ></div>
                </div>
                <p className="upload-percentage">{progress}%</p>
              </>
            ) : success ? (
              <>
                <CheckCircle className="upload-success-icon" />
                <p className="upload-success-text">Файл успешно загружен!</p>
              </>
            ) : (
              <>
                <FileSpreadsheet className="upload-icon" />
                <p className="upload-text">
                  Перетащите файл сюда или нажмите для выбора
                </p>
                <p className="upload-hint">Поддерживается формат: XLSX</p>
                <button
                  type="button"
                  className="upload-button"
                  onClick={() => fileInputRef.current && fileInputRef.current.click()}
                >
                  <Upload className="upload-button-icon" />
                  Выбрать файл
                </button>
              </>
            )}
          </div>
        </label>
      </div>

      {error && (
        <div className="upload-error">
          <AlertCircle className="upload-error-icon" />
          <div>
            <p className="upload-error-title">Ошибка загрузки</p>
            <p className="upload-error-message">{error}</p>
          </div>
        </div>
      )}
    </div>
  );
}
