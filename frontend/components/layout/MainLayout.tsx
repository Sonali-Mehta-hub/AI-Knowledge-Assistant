"use client";

import { useEffect, useRef, useState } from "react";

import ChatWindow from "@/components/chat/ChatWindow";
import FileUpload from "@/components/documents/FileUpload";
import { checkBackendHealth, queryAssistant } from "@/services/api";
import type {
  BackendConnectionState,
  ChatMessage,
  ChatSessionSummary,
  UploadResponse,
  UploadedDocumentSummary,
} from "@/types";
import Sidebar from "./Sidebar";

export default function MainLayout() {
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [mobileSidebarOpen, setMobileSidebarOpen] = useState(false);
  const mobileMenuButtonRef = useRef<HTMLButtonElement>(null);
  const [chats, setChats] = useState<ChatSessionSummary[]>([]);
  const [documents, setDocuments] = useState<UploadedDocumentSummary[]>([]);
  const [uploadDialogOpen, setUploadDialogOpen] = useState(false);
  const [messagesByChatId, setMessagesByChatId] = useState<
    Record<string, ChatMessage[]>
  >({});
  const [loadingChatIds, setLoadingChatIds] = useState<Set<string>>(
    () => new Set(),
  );
  const [errorsByChatId, setErrorsByChatId] = useState<
    Record<string, string>
  >({});
  const [activeChatId, setActiveChatId] = useState<string | null>(null);
  const [connectionState, setConnectionState] =
    useState<BackendConnectionState>("unchecked");
  const [connectionMessage, setConnectionMessage] = useState("");

  const activeMessages = activeChatId
    ? (messagesByChatId[activeChatId] ?? [])
    : [];

  function closeMobileSidebar() {
    setMobileSidebarOpen(false);
    if (window.matchMedia("(max-width: 760px)").matches) {
      mobileMenuButtonRef.current?.focus();
    }
  }

  useEffect(() => {
    if (!mobileSidebarOpen) {
      return;
    }

    function handleEscape(event: KeyboardEvent) {
      if (event.key === "Escape") {
        setMobileSidebarOpen(false);
        mobileMenuButtonRef.current?.focus();
      }
    }

    window.addEventListener("keydown", handleEscape);
    return () => window.removeEventListener("keydown", handleEscape);
  }, [mobileSidebarOpen]);

  function startNewChat() {
    const newChat: ChatSessionSummary = {
      id: crypto.randomUUID(),
      title: "New chat",
    };
    setChats((currentChats) => [newChat, ...currentChats]);
    setMessagesByChatId((currentMessages) => ({
      ...currentMessages,
      [newChat.id]: [],
    }));
    setActiveChatId(newChat.id);
    closeMobileSidebar();
  }

  function addUserMessage(content: string) {
    const chatId = activeChatId ?? crypto.randomUUID();
    if (loadingChatIds.has(chatId)) {
      return;
    }

    const currentChatMessages = messagesByChatId[chatId] ?? [];
    const title = content.replace(/\s+/g, " ").slice(0, 40);
    const message: ChatMessage = {
      id: crypto.randomUUID(),
      role: "user",
      content,
    };

    setChats((currentChats) => {
      const currentChat = currentChats.find((chat) => chat.id === chatId);
      if (!currentChat) {
        return [{ id: chatId, title }, ...currentChats];
      }

      if (currentChat.title === "New chat" && currentChatMessages.length === 0) {
        return currentChats.map((chat) =>
          chat.id === chatId ? { ...chat, title } : chat,
        );
      }
      return currentChats;
    });
    setMessagesByChatId((currentMessages) => ({
      ...currentMessages,
      [chatId]: [...(currentMessages[chatId] ?? []), message],
    }));
    setErrorsByChatId((currentErrors) => {
      const nextErrors = { ...currentErrors };
      delete nextErrors[chatId];
      return nextErrors;
    });
    setActiveChatId(chatId);
    setLoadingChatIds((currentIds) => new Set(currentIds).add(chatId));
    void requestAssistantAnswer(chatId, content);
  }

  async function requestAssistantAnswer(chatId: string, query: string) {
    try {
      const response = await queryAssistant(query);
      const assistantMessage: ChatMessage = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: response.answer,
        citations: response.citations,
        sources: response.sources,
        isMock: response.is_mock,
      };
      setMessagesByChatId((currentMessages) => ({
        ...currentMessages,
        [chatId]: [...(currentMessages[chatId] ?? []), assistantMessage],
      }));
    } catch (error) {
      setErrorsByChatId((currentErrors) => ({
        ...currentErrors,
        [chatId]:
          error instanceof Error
            ? error.message
            : "Your question could not be processed. Please try again.",
      }));
    } finally {
      setLoadingChatIds((currentIds) => {
        const remainingIds = new Set(currentIds);
        remainingIds.delete(chatId);
        return remainingIds;
      });
    }
  }

  async function checkConnection() {
    if (connectionState === "checking") {
      return;
    }

    setConnectionState("checking");
    setConnectionMessage("");
    try {
      const health = await checkBackendHealth();
      setConnectionState("connected");
      setConnectionMessage(health.message);
    } catch {
      setConnectionState("offline");
      setConnectionMessage(
        "Could not reach the backend. Check that it is running, then try again.",
      );
    }
  }

  function addUploadedDocument(upload: UploadResponse) {
    setDocuments((currentDocuments) => [
      {
        id: crypto.randomUUID(),
        filename: upload.filename,
        processedChunks: upload.processed_chunks,
      },
      ...currentDocuments,
    ]);
  }

  const statusLabel = {
    unchecked: "Not checked",
    checking: "Checking connection",
    connected: "Connected",
    offline: "Unavailable",
  }[connectionState];

  return (
    <div className="dashboard-shell">
      {mobileSidebarOpen && (
        <button
          className="sidebar-backdrop"
          type="button"
          aria-label="Close navigation"
          onClick={closeMobileSidebar}
        />
      )}
      <Sidebar
        collapsed={sidebarCollapsed}
        mobileOpen={mobileSidebarOpen}
        activeChatId={activeChatId}
        chats={chats}
        documents={documents}
        onNewChat={startNewChat}
        onSelectChat={(chatId) => {
          setActiveChatId(chatId);
          closeMobileSidebar();
        }}
        onToggleCollapsed={() => setSidebarCollapsed((collapsed) => !collapsed)}
        onCloseMobile={closeMobileSidebar}
      />

      <main className="dashboard-main">
        <header className="dashboard-topbar">
          <button
            ref={mobileMenuButtonRef}
            className="icon-button mobile-menu-button"
            type="button"
            onClick={() => setMobileSidebarOpen(true)}
            aria-label="Open navigation"
            aria-controls="main-navigation"
            aria-expanded={mobileSidebarOpen}
          >
            <svg viewBox="0 0 20 20" aria-hidden="true">
              <path d="M3.5 5.5h13M3.5 10h13M3.5 14.5h13" />
            </svg>
          </button>
          <div className="topbar-title">
            <span className="topbar-eyebrow">ASKORA WORKSPACE</span>
            <span className="topbar-heading">Knowledge workspace</span>
          </div>
          <div className="connection-area">
            <span
              className={`connection-indicator connection-indicator--${connectionState}`}
              aria-hidden="true"
            />
            <span className="connection-label">{statusLabel}</span>
            <button
              className="connection-button"
              type="button"
              onClick={checkConnection}
              disabled={connectionState === "checking"}
            >
              {connectionState === "checking"
                ? "Checking..."
                : connectionState === "connected"
                  ? "Recheck"
                  : "Check backend"}
            </button>
          </div>
        </header>

        <section className="workspace-content">
          {connectionMessage && (
            <p
              className={`connection-message connection-message--${connectionState}`}
              role={connectionState === "offline" ? "alert" : "status"}
            >
              {connectionMessage}
            </p>
          )}
          <ChatWindow
            messages={activeMessages}
            onSend={addUserMessage}
            isLoading={activeChatId !== null && loadingChatIds.has(activeChatId)}
            error={activeChatId ? errorsByChatId[activeChatId] : null}
            onUploadClick={() => setUploadDialogOpen(true)}
          />
        </section>
        {uploadDialogOpen && (
          <FileUpload
            onClose={() => setUploadDialogOpen(false)}
            onUploaded={addUploadedDocument}
          />
        )}
      </main>
    </div>
  );
}
