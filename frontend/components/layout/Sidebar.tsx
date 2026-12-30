"use client";

import { BrainCircuit } from "lucide-react";

import type {
  ChatSessionSummary,
  UploadedDocumentSummary,
} from "@/types";

interface SidebarProps {
  collapsed: boolean;
  mobileOpen: boolean;
  activeChatId: string | null;
  chats: ChatSessionSummary[];
  documents: UploadedDocumentSummary[];
  onNewChat: () => void;
  onSelectChat: (chatId: string) => void;
  onToggleCollapsed: () => void;
  onCloseMobile: () => void;
}

export default function Sidebar({
  collapsed,
  mobileOpen,
  activeChatId,
  chats,
  documents,
  onNewChat,
  onSelectChat,
  onToggleCollapsed,
  onCloseMobile,
}: SidebarProps) {
  const sidebarClassName = [
    "dashboard-sidebar",
    collapsed ? "dashboard-sidebar--collapsed" : "",
    mobileOpen ? "dashboard-sidebar--mobile-open" : "",
  ]
    .filter(Boolean)
    .join(" ");

  return (
    <aside
      id="main-navigation"
      className={sidebarClassName}
      aria-label="Main navigation"
    >
      <div className="sidebar-brand">
        <div className="brand-lockup">
          <span className="brand-mark" aria-hidden="true">
            <BrainCircuit size={21} strokeWidth={1.7} />
          </span>
          <span className="brand-copy">
            <span className="brand-name">Askora</span>
            <span className="brand-product">AI Knowledge Assistant</span>
          </span>
        </div>
        <button
          className="icon-button sidebar-collapse-button"
          type="button"
          onClick={onToggleCollapsed}
          aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
          aria-expanded={!collapsed}
          title={collapsed ? "Expand sidebar" : "Collapse sidebar"}
        >
          <svg viewBox="0 0 20 20" aria-hidden="true">
            {collapsed ? (
              <path d="m7.5 4.5 5 5-5 5" />
            ) : (
              <path d="m12.5 4.5-5 5 5 5" />
            )}
          </svg>
        </button>
        <button
          className="icon-button sidebar-mobile-close"
          type="button"
          onClick={onCloseMobile}
          aria-label="Close navigation"
        >
          <svg viewBox="0 0 20 20" aria-hidden="true">
            <path d="m5 5 10 10M15 5 5 15" />
          </svg>
        </button>
      </div>

      <div className="sidebar-primary">
        <button
          className="new-chat-button"
          type="button"
          onClick={onNewChat}
          aria-label="New chat"
        >
          <svg viewBox="0 0 20 20" aria-hidden="true">
            <path d="M10 4v12M4 10h12" />
          </svg>
          <span>New chat</span>
        </button>
      </div>

      <div className="sidebar-scroll">
        <section className="sidebar-section" aria-labelledby="history-heading">
          <h2 className="sidebar-section-heading" id="history-heading">
            Recent chats
          </h2>
          {chats.length > 0 ? (
            <ul className="sidebar-list">
              {chats.map((chat) => (
                <li key={chat.id}>
                  <button
                    className={`sidebar-list-item${activeChatId === chat.id ? " is-active" : ""}`}
                    type="button"
                    onClick={() => onSelectChat(chat.id)}
                    aria-current={activeChatId === chat.id ? "page" : undefined}
                    aria-label={chat.title}
                    title={collapsed ? chat.title : undefined}
                  >
                    <svg viewBox="0 0 20 20" aria-hidden="true">
                      <path d="M4 5.5A1.5 1.5 0 0 1 5.5 4h9A1.5 1.5 0 0 1 16 5.5v7a1.5 1.5 0 0 1-1.5 1.5H9l-4 3v-3.15A1.5 1.5 0 0 1 4 12.5z" />
                    </svg>
                    <span>{chat.title}</span>
                  </button>
                </li>
              ))}
            </ul>
          ) : (
            <p className="sidebar-empty">
              Chats you start in this session will appear here.
            </p>
          )}
        </section>

        <section
          className="sidebar-section knowledge-section"
          aria-labelledby="knowledge-heading"
        >
          <h2 className="sidebar-section-heading" id="knowledge-heading">
            Knowledge base
          </h2>
          <div className="knowledge-label">
            <svg viewBox="0 0 20 20" aria-hidden="true">
              <path d="M4.5 3.5h7l4 4v9h-11z" />
              <path d="M11.5 3.5v4h4M7.5 11h5M7.5 14h5" />
            </svg>
            <span>Documents</span>
          </div>
          {documents.length > 0 ? (
            <ul className="document-list">
              {documents.map((document) => (
                <li
                  className="document-list-item"
                  key={document.id}
                  aria-label={document.filename}
                  title={collapsed ? document.filename : undefined}
                >
                  <span className="document-dot" aria-hidden="true" />
                  <span className="document-name" title={document.filename}>
                    {document.filename}
                  </span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="sidebar-empty document-empty">
              Uploaded documents are listed here for this session only.
            </p>
          )}
        </section>
      </div>

      <div className="sidebar-footer">
        <span className="sidebar-footer-mark" aria-hidden="true">
          <BrainCircuit size={17} strokeWidth={1.8} />
        </span>
        <span className="sidebar-footer-copy">
          <span>Workspace</span>
          <span>Session data only</span>
        </span>
      </div>
    </aside>
  );
}
