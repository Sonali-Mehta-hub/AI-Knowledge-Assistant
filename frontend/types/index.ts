export interface BackendHealth {
  status: string;
  message: string;
}

export type BackendConnectionState =
  | "unchecked"
  | "checking"
  | "connected"
  | "offline";

export interface ChatSessionSummary {
  id: string;
  title: string;
}

export interface UploadedDocumentSummary {
  id: string;
  filename: string;
  processedChunks: number;
}

export interface CitationReference {
  source?: string | null;
  section?: string | null;
  page?: string | number | null;
  chunk_index?: string | number | null;
}

export interface SourceReference {
  id: string;
  text: string;
  metadata?: CitationReference;
  citation?: CitationReference;
  distance?: number | null;
  similarity?: number | null;
}

export interface QueryRequest {
  query: string;
}

export interface QueryResponse {
  answer: string;
  citations: CitationReference[];
  sources: SourceReference[];
  provider: string | null;
  is_mock: boolean;
}

export interface UploadResponse {
  status: "processed";
  filename: string;
  processed_chunks: number;
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  citations?: CitationReference[];
  sources?: SourceReference[];
  isMock?: boolean;
}
