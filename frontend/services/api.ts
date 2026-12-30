import type {
  BackendHealth,
  CitationReference,
  QueryRequest,
  QueryResponse,
  SourceReference,
  UploadResponse,
} from "@/types";

function getApiBaseUrl(): string {
  const configuredUrl =
    process.env.NEXT_PUBLIC_API_BASE_URL || process.env.NEXT_PUBLIC_API_URL;
  return (configuredUrl || "http://127.0.0.1:8000").replace(/\/+$/, "");
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null;
}

function isCitationReference(value: unknown): value is CitationReference {
  if (!isRecord(value)) {
    return false;
  }

  const isOptionalString = (field: unknown) =>
    field === undefined || field === null || typeof field === "string";
  const isOptionalScalar = (field: unknown) =>
    field === undefined ||
    field === null ||
    typeof field === "string" ||
    (typeof field === "number" && Number.isFinite(field));

  return (
    isOptionalString(value.source) &&
    isOptionalString(value.section) &&
    isOptionalScalar(value.page) &&
    isOptionalScalar(value.chunk_index)
  );
}

function isSourceReference(value: unknown): value is SourceReference {
  if (
    !isRecord(value) ||
    typeof value.id !== "string" ||
    typeof value.text !== "string"
  ) {
    return false;
  }

  const optionalMetadataIsValid =
    (value.metadata === undefined || isCitationReference(value.metadata)) &&
    (value.citation === undefined || isCitationReference(value.citation));
  const optionalScoresAreValid = ["distance", "similarity"].every((key) => {
    const score = value[key];
    return (
      score === undefined ||
      score === null ||
      (typeof score === "number" && Number.isFinite(score))
    );
  });

  return optionalMetadataIsValid && optionalScoresAreValid;
}

function isQueryResponse(value: unknown): value is QueryResponse {
  return (
    isRecord(value) &&
    typeof value.answer === "string" &&
    value.answer.trim().length > 0 &&
    Array.isArray(value.citations) &&
    value.citations.every(isCitationReference) &&
    Array.isArray(value.sources) &&
    value.sources.every(isSourceReference) &&
    (typeof value.provider === "string" || value.provider === null) &&
    typeof value.is_mock === "boolean"
  );
}

function isUploadResponse(value: unknown): value is UploadResponse {
  return (
    isRecord(value) &&
    value.status === "processed" &&
    typeof value.filename === "string" &&
    value.filename.trim().length > 0 &&
    typeof value.processed_chunks === "number" &&
    Number.isInteger(value.processed_chunks) &&
    value.processed_chunks >= 0
  );
}

export async function checkBackendHealth(): Promise<BackendHealth> {
  let response: Response;
  try {
    response = await fetch(`${getApiBaseUrl()}/health`, {
      cache: "no-store",
    });
  } catch {
    throw new Error("Backend connection failed.");
  }

  if (!response.ok) {
    throw new Error("Backend health check returned an error.");
  }

  let payload: unknown;
  try {
    payload = await response.json();
  } catch {
    throw new Error("Backend health response was invalid.");
  }

  if (
    typeof payload !== "object" ||
    payload === null ||
    !("status" in payload) ||
    !("message" in payload) ||
    typeof payload.status !== "string" ||
    typeof payload.message !== "string"
  ) {
    throw new Error("Backend health response was invalid.");
  }

  return { status: payload.status, message: payload.message };
}

export async function queryAssistant(query: string): Promise<QueryResponse> {
  const normalizedQuery = query.trim();
  if (!normalizedQuery) {
    throw new Error("Enter a question before sending.");
  }

  const request: QueryRequest = { query: normalizedQuery };
  let response: Response;
  try {
    response = await fetch(`${getApiBaseUrl()}/api/query`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(request),
    });
  } catch {
    throw new Error(
      "Unable to connect to Askora. Check your connection and try again.",
    );
  }

  if (!response.ok) {
    if (response.status === 422) {
      throw new Error("Please check your question and try again.");
    }
    if (response.status === 503) {
      throw new Error(
        "Askora is temporarily unavailable. Please try again shortly.",
      );
    }
    throw new Error("Your question could not be processed. Please try again.");
  }

  let payload: unknown;
  try {
    payload = await response.json();
  } catch {
    throw new Error("Askora returned an unreadable response. Please retry.");
  }

  if (!isQueryResponse(payload)) {
    throw new Error(
      "Askora returned an unexpected response. Please try again.",
    );
  }

  return payload;
}

export async function uploadDocument(file: File): Promise<UploadResponse> {
  const formData = new FormData();
  formData.append("file", file, file.name);

  let response: Response;
  try {
    response = await fetch(`${getApiBaseUrl()}/api/upload`, {
      method: "POST",
      body: formData,
    });
  } catch {
    throw new Error(
      "Unable to connect to Askora. Check your connection and try again.",
    );
  }

  if (!response.ok) {
    if (response.status === 400) {
      throw new Error("The selected file is empty.");
    }
    if (response.status === 413) {
      throw new Error("The file exceeds the backend upload size limit.");
    }
    if (response.status === 415) {
      throw new Error("This file type is not supported.");
    }
    if (response.status === 422) {
      throw new Error(
        "The backend could not validate this document. Check that it is a valid PDF, DOCX, Markdown, or CSV file.",
      );
    }
    if (response.status === 500) {
      throw new Error("Document processing failed. Please try again.");
    }
    throw new Error("Upload failed. Please try again.");
  }

  let payload: unknown;
  try {
    payload = await response.json();
  } catch {
    throw new Error("Askora returned an unreadable upload response.");
  }

  if (!isUploadResponse(payload)) {
    throw new Error("Askora returned an unexpected upload response.");
  }

  return payload;
}
