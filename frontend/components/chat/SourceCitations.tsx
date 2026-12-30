import { ChevronDown, FileText } from "lucide-react";

import type { CitationReference, SourceReference } from "@/types";

interface SourceCitationsProps {
  citations: CitationReference[];
  sources: SourceReference[];
}

interface SourceCardProps {
  filename: string;
  section?: string | number;
  page?: string | number;
  similarity?: number;
  text?: string;
}

function getDisplayValue(
  value: string | number | null | undefined,
): string | number | undefined {
  if (typeof value === "number") {
    return Number.isFinite(value) ? value : undefined;
  }

  if (typeof value !== "string") {
    return undefined;
  }

  const normalized = value.trim();
  if (
    normalized.length === 0 ||
    normalized.toLowerCase() === "null" ||
    normalized.toLowerCase() === "undefined"
  ) {
    return undefined;
  }

  return normalized;
}

function getSourceValue(
  source: SourceReference,
  citationFallback: CitationReference | undefined,
  field: "source" | "section" | "page",
): string | number | undefined {
  return (
    getDisplayValue(source.citation?.[field]) ??
    getDisplayValue(source.metadata?.[field]) ??
    getDisplayValue(citationFallback?.[field])
  );
}

function SourceCard({
  filename,
  section,
  page,
  similarity,
  text,
}: SourceCardProps) {
  const hasText = typeof text === "string" && text.trim().length > 0;
  const cardContent = (
    <>
      <span className="source-card-icon" aria-hidden="true">
        <FileText size={15} strokeWidth={1.6} />
      </span>
      <span className="source-card-content">
        <span className="source-filename">{filename}</span>
        <span className="source-details">
          {section !== undefined && (
            <span className="source-detail">{section}</span>
          )}
          {page !== undefined && (
            <span className="source-detail">Page {page}</span>
          )}
          {similarity !== undefined && Number.isFinite(similarity) && (
            <span className="source-similarity">
              Similarity {similarity.toFixed(2)}
            </span>
          )}
        </span>
        {hasText && (
          <span className="source-expand-hint">View retrieved text</span>
        )}
      </span>
      {hasText && (
        <ChevronDown
          className="source-expand-indicator"
          size={16}
          aria-hidden="true"
        />
      )}
    </>
  );

  if (!hasText) {
    return <div className="source-card">{cardContent}</div>;
  }

  return (
    <details className="source-card source-card--expandable">
      <summary className="source-card-summary">{cardContent}</summary>
      <div className="source-excerpt">
        <p>{text}</p>
      </div>
    </details>
  );
}

export default function SourceCitations({
  citations,
  sources,
}: SourceCitationsProps) {
  if (sources.length === 0 && citations.length === 0) {
    return null;
  }

  const sourceCards = sources.flatMap((source, index) => {
    const sourceValue = getSourceValue(source, citations[index], "source");
    if (typeof sourceValue !== "string") {
      return [];
    }
    const filename = sourceValue;

    const section = getSourceValue(source, citations[index], "section");
    const page = getSourceValue(source, citations[index], "page");
    const similarity =
      typeof source.similarity === "number" &&
      Number.isFinite(source.similarity)
        ? source.similarity
        : undefined;

    return [
      {
        key: source.id || `${filename}-${index}`,
        filename,
        section,
        page,
        similarity,
        text: source.text,
      },
    ];
  });

  const citationCards = citations.slice(sources.length).flatMap((citation, index) => {
    const filename = getDisplayValue(citation.source);
    if (typeof filename !== "string") {
      return [];
    }

    return [
      {
        key: `citation-${sources.length + index}-${filename}`,
        filename,
        section: getDisplayValue(citation.section),
        page: getDisplayValue(citation.page),
      },
    ];
  });
  const cards = [...sourceCards, ...citationCards];

  return (
    <section
      className="source-citations"
      aria-label="Answer citations and source references"
    >
      <h3 className="source-citations-heading">Sources &amp; citations</h3>
      {cards.length > 0 ? (
        <ul className="source-citations-list">
          {cards.map(({ key, ...card }) => (
            <li key={key}>
              <SourceCard {...card} />
            </li>
          ))}
        </ul>
      ) : (
        <p className="source-details-unavailable">
          Source details were not provided for this response.
        </p>
      )}
    </section>
  );
}
