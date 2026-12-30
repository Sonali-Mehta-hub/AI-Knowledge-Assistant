"use client";

import {
  useEffect,
  useRef,
  useState,
  type FormEvent,
  type KeyboardEvent,
  type MouseEvent,
  type SyntheticEvent,
} from "react";
import { CheckCircle2, FileText, LoaderCircle, Upload, X } from "lucide-react";

import { uploadDocument } from "@/services/api";
import type { UploadResponse } from "@/types";

const ACCEPTED_EXTENSIONS = [".pdf", ".docx", ".md", ".csv"];
const ACCEPT_ATTRIBUTE = ACCEPTED_EXTENSIONS.join(",");

interface FileUploadProps {
  onClose: () => void;
  onUploaded: (result: UploadResponse) => void;
}

export default function FileUpload({
  onClose,
  onUploaded,
}: FileUploadProps) {
  const dialogRef = useRef<HTMLDialogElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const closeButtonRef = useRef<HTMLButtonElement>(null);
  const uploadLock = useRef(false);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState<UploadResponse | null>(null);

  useEffect(() => {
    const dialog = dialogRef.current;
    if (!dialog) {
      return;
    }

    const previouslyFocusedElement = document.activeElement;
    dialog.showModal();
    closeButtonRef.current?.focus();

    return () => {
      if (dialog.open) {
        dialog.close();
      }
      if (previouslyFocusedElement instanceof HTMLElement) {
        previouslyFocusedElement.focus();
      }
    };
  }, []);

  function chooseFile(file: File | undefined) {
    setError("");
    setResult(null);

    if (!file) {
      setSelectedFile(null);
      return;
    }

    const extension = file.name.slice(file.name.lastIndexOf(".")).toLowerCase();
    if (!ACCEPTED_EXTENSIONS.includes(extension)) {
      setSelectedFile(null);
      setError("Choose a PDF, DOCX, Markdown (.md), or CSV file.");
      if (fileInputRef.current) {
        fileInputRef.current.value = "";
      }
      return;
    }

    if (file.size === 0) {
      setSelectedFile(null);
      setError("The selected file is empty.");
      if (fileInputRef.current) {
        fileInputRef.current.value = "";
      }
      return;
    }

    setSelectedFile(file);
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!selectedFile || uploadLock.current) {
      return;
    }

    uploadLock.current = true;
    setIsUploading(true);
    setError("");
    setResult(null);

    try {
      const uploadResult = await uploadDocument(selectedFile);
      onUploaded(uploadResult);
      setResult(uploadResult);
      setSelectedFile(null);
      if (fileInputRef.current) {
        fileInputRef.current.value = "";
      }
    } catch (uploadError) {
      setError(
        uploadError instanceof Error
          ? uploadError.message
          : "Upload failed. Please try again.",
      );
    } finally {
      uploadLock.current = false;
      setIsUploading(false);
    }
  }

  function handleCancel(event: SyntheticEvent<HTMLDialogElement>) {
    event.preventDefault();
    if (!isUploading) {
      onClose();
    }
  }

  function handleDialogKeyDown(event: KeyboardEvent<HTMLDialogElement>) {
    if (event.key === "Escape") {
      event.preventDefault();
      if (!isUploading) {
        onClose();
      }
    }
  }

  function handleDialogClick(event: MouseEvent<HTMLDialogElement>) {
    if (event.target === event.currentTarget && !isUploading) {
      onClose();
    }
  }

  return (
    <dialog
      ref={dialogRef}
      className="upload-dialog"
      aria-labelledby="upload-dialog-title"
      aria-describedby="upload-dialog-description"
      onCancel={handleCancel}
      onClick={handleDialogClick}
      onKeyDown={handleDialogKeyDown}
    >
      <div className="upload-dialog-header">
        <div className="upload-dialog-heading">
          <span className="upload-dialog-icon" aria-hidden="true">
            <Upload size={19} />
          </span>
          <div>
            <h2 id="upload-dialog-title">Add to your knowledge base</h2>
            <p id="upload-dialog-description">
              Upload a document for this workspace.
            </p>
          </div>
        </div>
        <button
          ref={closeButtonRef}
          className="upload-close-button"
          type="button"
          onClick={onClose}
          disabled={isUploading}
          aria-label="Close upload dialog"
        >
          <X size={18} aria-hidden="true" />
        </button>
      </div>

      <form className="upload-form" onSubmit={handleSubmit}>
        <input
          ref={fileInputRef}
          className="visually-hidden"
          type="file"
          accept={ACCEPT_ATTRIBUTE}
          tabIndex={-1}
          onChange={(event) => chooseFile(event.currentTarget.files?.[0])}
          disabled={isUploading}
          aria-label="Choose a document"
        />
        <div className="upload-file-picker">
          <span className="upload-file-icon" aria-hidden="true">
            <FileText size={22} />
          </span>
          <p className="upload-file-name">
            {selectedFile?.name ?? "Select a document to upload"}
          </p>
          <p className="upload-file-formats">
            PDF, DOCX, Markdown (.md), or CSV
          </p>
          <button
            className="upload-choose-button"
            type="button"
            onClick={() => fileInputRef.current?.click()}
            disabled={isUploading}
          >
            {selectedFile ? "Choose another file" : "Choose file"}
          </button>
        </div>

        {isUploading && (
          <div className="upload-progress" role="status" aria-live="polite">
            <LoaderCircle
              className="upload-progress-spinner"
              size={17}
              aria-hidden="true"
            />
            <span>Uploading and processing document...</span>
          </div>
        )}

        {error && (
          <p className="upload-feedback upload-feedback--error" role="alert">
            {error}
          </p>
        )}

        {result && (
          <div
            className="upload-feedback upload-feedback--success"
            role="status"
            aria-live="polite"
          >
            <CheckCircle2 size={18} aria-hidden="true" />
            <span>
              <strong>{result.filename}</strong> processed successfully
              {" · "}
              {result.processed_chunks}{" "}
              {result.processed_chunks === 1 ? "chunk" : "chunks"} added.
            </span>
          </div>
        )}

        <p className="upload-session-note">
          This list is kept in your current session only.
        </p>

        <div className="upload-dialog-actions">
          <button
            className="upload-cancel-button"
            type="button"
            onClick={onClose}
            disabled={isUploading}
          >
            Close
          </button>
          <button
            className="upload-submit-button"
            type="submit"
            disabled={!selectedFile || isUploading}
          >
            {isUploading ? "Processing..." : "Upload document"}
          </button>
        </div>
      </form>
    </dialog>
  );
}
